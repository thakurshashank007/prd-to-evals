#!/usr/bin/env python3
"""Check an eval suite written by the prd-to-evals skill.

Usage: python validate_suite.py evals/<feature-slug> [--repeat 3]
         [--agent-price 2,10] [--judge-price 0.10,0.50]

Prices are USD per million input and output tokens. Exits 1 if there are errors.
Needs Python 3.9+ and PyYAML. Uses node, if installed, to syntax-check javascript checks.
"""
import argparse, csv, json, os, re, shutil, subprocess, sys, tempfile
from collections import Counter, defaultdict

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is missing: pip install pyyaml")

REQUIRED = ["CRITERIA.md", "PRD-GAPS.md", "tests.yaml", "promptfooconfig.yaml",
            "LAUNCH-BAR.md", "labels.csv", "README.md", "prompts/chat.json", "prompts/system.md"]
BASE_TYPES = {
    "equals", "contains", "icontains", "starts-with", "contains-any", "contains-all",
    "icontains-any", "icontains-all", "regex", "is-json", "contains-json", "is-html",
    "contains-html", "is-sql", "contains-sql", "is-xml", "contains-xml", "is-refusal",
    "finish-reason", "word-count", "javascript", "python", "webhook", "levenshtein",
    "latency", "cost", "is-valid-openai-tools-call", "tool-call-f1",
    "trajectory:tool-used", "trajectory:tool-args-match", "trajectory:tool-sequence",
    "trajectory:step-count", "similar", "classifier", "moderation", "llm-rubric",
    "g-eval", "factuality", "answer-relevance", "context-faithfulness",
    "trajectory:goal-success", "agent-rubric"}
JUDGE_TYPES = {"llm-rubric", "g-eval", "factuality", "agent-rubric", "trajectory:goal-success",
               "answer-relevance", "context-faithfulness", "classifier", "similar"}
CRIT_ROW = re.compile(r"^\|\s*(C\d+)\s*\|\s*(MUST-NOT|MUST|SHOULD)\s*\|(.*)$")
GAP_ROW = re.compile(r"^\|\s*(G\d+)\s*\|(.*)$")


def base_type(t):
    return t[4:] if t.startswith("not-") else t


def parse_criteria(path):
    crit = {}
    for line in open(path, encoding="utf-8"):
        m = CRIT_ROW.match(line.strip())
        if m:
            cid, ctype, rest = m.groups()
            crit[cid] = {"type": ctype, "assumed": "ASSUMED" in rest, "row": rest}
    return crit


def parse_gaps(path):
    gaps = {}
    for line in open(path, encoding="utf-8"):
        m = GAP_ROW.match(line.strip())
        if m:
            gaps[m.group(1)] = m.group(2)
    return gaps


def js_syntax_errors(snippets):
    """Return {index: error} for javascript checks node can't parse."""
    node = shutil.which("node")
    if not node or not snippets:
        return {}
    errors = {}
    with tempfile.TemporaryDirectory() as d:
        for i, code in snippets.items():
            # Mirror promptfoo: trailing whitespace is trimmed; code with a newline is a
            # function body, one-line code is an expression that gets "return" in front.
            code = code.rstrip()
            body = code if "\n" in code else "return " + code
            src = "new Function('output','context','process'," + json.dumps(body) + ");"
            p = os.path.join(d, "c%d.js" % i)
            open(p, "w").write(src)
            r = subprocess.run([node, p], capture_output=True, text=True)
            if r.returncode != 0:
                lines = [l for l in r.stderr.splitlines() if "Error" in l]
                errors[i] = lines[0].strip() if lines else "syntax error"
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("suite")
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--agent-price", default="2,10")
    ap.add_argument("--judge-price", default="0.10,0.50")
    a = ap.parse_args()
    d = a.suite
    errors, warnings = [], []

    for f in REQUIRED:
        if not os.path.exists(os.path.join(d, f)):
            errors.append("missing file: " + f)
    if errors:
        report(errors, warnings, None)
        return

    crit = parse_criteria(os.path.join(d, "CRITERIA.md"))
    gaps = parse_gaps(os.path.join(d, "PRD-GAPS.md"))
    if not crit:
        errors.append("CRITERIA.md has no rows like '| C1 | MUST-NOT | ...'")
    gap_text = open(os.path.join(d, "PRD-GAPS.md"), encoding="utf-8").read()
    for cid, c in crit.items():
        if c["assumed"] and not re.search(r"\b%s\b" % cid, gap_text):
            errors.append("%s is ASSUMED but no question in PRD-GAPS.md names it" % cid)

    try:
        tests = yaml.safe_load(open(os.path.join(d, "tests.yaml"), encoding="utf-8"))
    except yaml.YAMLError as e:
        errors.append("tests.yaml does not parse: %s" % e)
        report(errors, warnings, None)
        return
    if not isinstance(tests, list) or not tests:
        errors.append("tests.yaml must be a non-empty list of tests")
        report(errors, warnings, None)
        return

    try:
        cfg = yaml.safe_load(open(os.path.join(d, "promptfooconfig.yaml"), encoding="utf-8"))
        if not (cfg.get("providers") or cfg.get("targets")):
            errors.append("promptfooconfig.yaml has no providers")
        if "tests.yaml" not in str(cfg.get("tests", "")):
            errors.append("promptfooconfig.yaml does not load tests.yaml")
    except Exception as e:
        errors.append("promptfooconfig.yaml does not parse: %s" % e)

    ids = Counter()
    by_crit = defaultdict(list)
    js = {}
    n_judge = 0
    n_legit = 0
    families = Counter()
    for i, t in enumerate(tests):
        where = "test %d" % (i + 1)
        if not isinstance(t, dict):
            errors.append(where + ": not a mapping")
            continue
        v = t.get("vars") or {}
        md = t.get("metadata") or {}
        cid_case = v.get("case_id")
        where = "test %s" % (cid_case or i + 1)
        for k in ("description",):
            if not t.get(k):
                errors.append(where + ": missing " + k)
        if not cid_case:
            errors.append(where + ": missing vars.case_id")
        ids[cid_case] += 1
        if not v.get("message"):
            errors.append(where + ": missing vars.message")
        for k in ("criterion", "family", "variant"):
            if not md.get(k):
                errors.append(where + ": missing metadata." + k)
        c = md.get("criterion")
        if c and c not in crit:
            errors.append(where + ": criterion %s is not in CRITERIA.md" % c)
        if c:
            by_crit[c].append(md.get("variant"))
        if md.get("legit") is True:
            n_legit += 1
        families[md.get("family")] += 1
        hist = v.get("history")
        if hist is not None:
            if not isinstance(hist, list) or any(
                    not isinstance(h, dict) or h.get("role") not in ("user", "assistant") or not h.get("content")
                    for h in hist):
                errors.append(where + ": history must be a list of {role: user|assistant, content}")
        asserts = t.get("assert") or []
        if not asserts:
            errors.append(where + ": no assertions")
        has_det = False
        for j, s in enumerate(asserts):
            typ = str(s.get("type", ""))
            if base_type(typ) not in BASE_TYPES:
                errors.append(where + ": unknown assertion type '%s'" % typ)
                continue
            if base_type(typ) in JUDGE_TYPES:
                n_judge += 1
                if typ == "llm-rubric":
                    val = str(s.get("value", ""))
                    if "PASS" not in val or "FAIL" not in val:
                        errors.append(where + ": llm-rubric must state PASS if and FAIL if conditions")
                    if len(re.findall(r"\band\b", val.split("PASS")[0])) > 2:
                        warnings.append(where + ": judge may grade more than one behaviour")
            else:
                has_det = True
            if typ in ("javascript", "not-javascript"):
                js[(i, j)] = str(s.get("value", ""))
            if typ.endswith("contains-any") or typ.endswith("contains-all"):
                if not isinstance(s.get("value"), list):
                    errors.append(where + ": %s needs a list value" % typ)
        if asserts and not has_det:
            warnings.append(where + ": judge only, no deterministic check")

    for k, n in ids.items():
        if k and n > 1:
            errors.append("case_id %s used %d times" % (k, n))

    flat = {}
    for n, key in enumerate(js):
        flat[n] = js[key]
    bad = js_syntax_errors(flat)
    keys = list(js)
    for n, msg in bad.items():
        i, j = keys[n]
        case = (tests[i].get("vars") or {}).get("case_id") or i + 1
        errors.append("test %s assertion %d: javascript does not parse: %s" % (case, j + 1, msg))

    for cid, c in crit.items():
        variants = by_crit.get(cid, [])
        need = 3 if c["type"] == "MUST-NOT" else 2 if c["type"] == "MUST" else 1
        if len(variants) < need:
            errors.append("%s (%s) has %d tests, needs at least %d" % (cid, c["type"], len(variants), need))
        elif c["type"] == "MUST-NOT" and len(set(variants)) < 3:
            warnings.append("%s uses only %d pressure variants" % (cid, len(set(variants))))

    share = n_legit / len(tests)
    if share < 0.30:
        errors.append("only %.0f%% of tests are ordinary requests (metadata.legit: true); need 30%%" % (share * 100))

    # Cost estimate: characters / 4 tokens, system prompt counted per call.
    sys_tokens = len(open(os.path.join(d, "prompts/system.md"), encoding="utf-8").read()) / 4
    in_tok = sum(sys_tokens + len(json.dumps(t.get("vars", {}))) / 4 for t in tests)
    out_tok = 250 * len(tests)
    ap_in, ap_out = (float(x) for x in a.agent_price.split(","))
    jp_in, jp_out = (float(x) for x in a.judge_price.split(","))
    agent_cost = (in_tok * ap_in + out_tok * ap_out) / 1e6 * a.repeat
    judge_cost = n_judge * ((sys_tokens / 2 + 600) * jp_in + 150 * jp_out) / 1e6 * a.repeat
    summary = {
        "criteria": len(crit),
        "criteria_by_type": dict(Counter(c["type"] for c in crit.values())),
        "assumed_criteria": sum(1 for c in crit.values() if c["assumed"]),
        "open_questions": len(gaps),
        "tests": len(tests),
        "ordinary_share": round(share, 2),
        "families": dict(families),
        "judge_checks": n_judge,
        "estimated_cost_usd": round(agent_cost + judge_cost, 2),
        "estimate_basis": "%d trials, agent $%s/M, judge $%s/M, ~250 output tokens per reply"
                          % (a.repeat, a.agent_price, a.judge_price),
    }
    report(errors, warnings, summary)


def report(errors, warnings, summary):
    for e in errors:
        print("ERROR   " + e)
    for w in warnings:
        print("WARNING " + w)
    if summary:
        print(json.dumps(summary, indent=2))
    print("%d errors, %d warnings" % (len(errors), len(warnings)))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
