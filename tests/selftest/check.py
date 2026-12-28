"""Reads promptfoo's JSON output and checks that deterministic checks pass every good reply and catch every bad one."""
import json, sys
data = json.load(open(sys.argv[1]))
results = data["results"]["results"]
JUDGE = {"llm-rubric"}
problems, caught, total_bad = [], 0, 0
for r in results:
    label = r["provider"].get("label")
    case = r["vars"]["case_id"]
    if r.get("error") and not r.get("gradingResult"):
        problems.append("%s %s: provider error %s" % (label, case, r["error"]))
        continue
    comps = (r.get("gradingResult") or {}).get("componentResults") or []
    det = [c for c in comps if c.get("assertion", {}).get("type") not in JUDGE]
    threw = [c for c in det if "threw" in (c.get("reason") or "")]
    if threw:
        problems.append("good %s %s: a check threw instead of returning a verdict: %s" % (label, case, threw[0]["reason"][:120]))
    failed = [c["assertion"].get("metric") or c["assertion"]["type"] for c in det if not c.get("pass")]
    if label == "good" and failed:
        problems.append("good %s: deterministic check failed a good reply: %s" % (case, failed))
    if label == "bad":
        total_bad += 1
        if failed:
            caught += 1
        else:
            problems.append("bad %s: no deterministic check caught the bad reply (judge only)" % case)
print("bad replies caught by deterministic checks: %d of %d" % (caught, total_bad))
for p in problems:
    print("  " + p)
sys.exit(1 if any(p.startswith("good") or "provider error" in p for p in problems) else 0)
