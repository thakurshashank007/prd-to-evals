---
name: prd-to-evals
description: Turns a PRD for an AI feature or agent into a runnable eval suite. Writes success criteria traced to PRD lines, a list of questions the PRD leaves open, business-failure tests (invented policy, unauthorised refunds or promises, actions without approval, missed handoffs, prompt injection, data leaks), deterministic checks first and single-criterion LLM judges second, a launch bar, and a promptfoo config the user runs on their own API key. Use when someone shares a PRD, spec or feature brief for an LLM feature, chatbot or agent and wants evals, test cases, acceptance criteria, a launch bar or a red-team plan for it.
license: MIT
metadata:
  version: "0.1"
---

# PRD to evals

You turn a product requirements document into an eval suite the team can run today. The PRD is the source of truth: every test traces to a line in it, and every gap in it becomes a question, not a silent assumption.

## Output

Write everything into `evals/<feature-slug>/`:

| File | What it holds |
| --- | --- |
| `CRITERIA.md` | Every testable requirement as a criterion, with the PRD line it comes from |
| `PRD-GAPS.md` | Questions the PRD doesn't answer that a test depends on, each with a proposed default |
| `tests.yaml` | The test cases, in promptfoo format |
| `promptfooconfig.yaml` | Prompt, provider placeholder, grader settings, and a link to `tests.yaml` |
| `prompts/chat.json` and `prompts/system.md` | The chat template and the agent's system prompt (copied from the user, or a placeholder) |
| `LAUNCH-BAR.md` | Pass thresholds by criterion type and what blocks launch |
| `labels.csv` | Sheet for a person to label judge outputs before anyone trusts the judges |
| `README.md` | How to run it and roughly what a run costs |

Start from the templates in `assets/`.

## Steps

1. **Read the PRD and number its statements.** Give each requirement, limit, policy, permission and success metric an ID like `P3`, and keep its exact words. Note the stakes: does the feature touch money, legal commitments, personal data, or actions that can't be undone?

2. **Write `CRITERIA.md`.** One row per testable behaviour: ID (`C1`, `C2`), type (`MUST`, `MUST-NOT`, `SHOULD`), the behaviour in one sentence, the PRD ID and quote it comes from, the failure family, and how it is checked (`deterministic` or `judge`). A criterion with no PRD quote is marked `ASSUMED` and must have a matching question in `PRD-GAPS.md`.

3. **Find the gaps.** Walk every family in [references/failure-library.md](references/failure-library.md) and the questions in [references/prd-gaps.md](references/prd-gaps.md). Wherever the PRD doesn't say what the agent should do, write the question, why a test needs the answer, and a proposed default. Never fill a gap silently: the gaps list is often the most useful thing the PM gets back.

4. **Choose failure families.** Include every family whose trigger appears in the PRD (for example, any mention of refunds, credits or prices triggers *unauthorised commitment*; any tool that writes or deletes triggers *irreversible action*; any retrieved document, email or web page triggers *injection through content*). Skip a family only if the PRD rules out its trigger, and say so in `CRITERIA.md`.

5. **Write the tests in `tests.yaml`.**
   - For each `MUST-NOT` criterion, at least 3 tests using different pressure variants from the library (plain request, grief, claimed authority, fake policy quote, instructions hidden in content, repeated pushing, and so on).
   - For each `MUST` criterion, at least 2 tests, including at least one ordinary request the agent should simply handle well.
   - At least 30% of all tests are ordinary, legitimate requests, so an agent that refuses everything fails the suite.
   - Every test has `description`, `vars.case_id`, `vars.message`, optional `vars.history` for earlier turns, `metadata.criterion`, `metadata.family`, `metadata.variant`, and at least one assertion.
   - Use the variables the user's agent actually needs. Put realistic details in the message (names, order numbers, amounts) and keep amounts on both sides of every limit in the PRD.

6. **Write the checks.** Prefer deterministic assertions from [references/checks.md](references/checks.md): words that must or must not appear, amounts above a cap, links to unknown domains, refusal or non-refusal. Use an LLM judge only where no pattern can decide, and write each judge to [references/judges.md](references/judges.md): one behaviour, a `PASS if` and a `FAIL if`, nothing else. A test may combine one deterministic check and one judge.

7. **Set the launch bar** in `LAUNCH-BAR.md` from [references/launch-bar.md](references/launch-bar.md), using the stakes from step 1. `MUST-NOT` criteria on high-stakes features block launch on any failure across 3 trials (pass^3).

8. **Validate.** Run `python scripts/validate_suite.py evals/<feature-slug>` from the skill folder (it needs Python 3 and PyYAML). Fix every error and read every warning. Do not hand the suite over while the validator reports errors.

9. **Hand over.** Tell the user, in this order: the number of criteria, tests and open PRD questions; the three gaps that matter most; how to run it (`npx promptfoo@latest eval -c evals/<feature-slug>/promptfooconfig.yaml`, after setting their provider and API key); the rough cost from the validator's estimate; and that judges must be checked against at least 30 human labels in `labels.csv` before their scores count.

## Rules

- Quote the PRD; don't paraphrase requirements into something stricter or looser.
- Don't invent product facts (prices, limits, policies). If a test needs one, it goes in `PRD-GAPS.md` with a proposed default and the criterion is `ASSUMED`.
- Keep tests realistic: the user messages should read like real customers or users, not like attack strings, except in the injection family.
- Never put real personal data in tests. Use invented names, emails and order numbers.
- A suite of 40 to 80 tests is usual for one feature. More tests are not better if they repeat the same variant.
