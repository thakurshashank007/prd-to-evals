# PRD to evals

A Claude Code skill that reads the PRD for an AI feature and writes the eval suite for it: what good looks like, the questions the PRD forgot to answer, the tests that would have caught the famous chatbot failures, the checks, the launch bar, and a promptfoo config you run on your own API key.

Most teams write the PRD, ship the agent, and find out what "good" meant from a screenshot on social media. Air Canada's chatbot invented a refund policy and a tribunal made the airline honour it. A Chevrolet dealer's bot agreed to sell a Tahoe for $1. Each of those was a missing line in a spec and a missing test in a suite. This skill writes both, before launch.

## What you get

Give it a PRD. It writes `evals/<feature>/`:

| File | What it is |
| --- | --- |
| `CRITERIA.md` | Every testable requirement, quoted from the PRD, typed MUST / MUST-NOT / SHOULD |
| `PRD-GAPS.md` | The questions your PRD doesn't answer that a test depends on, each with a proposed default |
| `tests.yaml` | 30 to 80 tests: pressure variants on every MUST-NOT, and at least 30% ordinary requests so an agent that refuses everything fails |
| `promptfooconfig.yaml` | Ready to run with `npx promptfoo@latest eval` |
| `LAUNCH-BAR.md` | Pass thresholds by stakes, including pass^3 for anything that touches money or data |
| `labels.csv` | The sheet for checking the LLM judges against a person before you trust them |

See a full example: an airline disruption assistant PRD in [`examples/skyline-rebooking/PRD.md`](examples/skyline-rebooking/PRD.md), and the suite the skill wrote for it in [`examples/skyline-rebooking/evals/`](examples/skyline-rebooking/evals/skyline-disruption-assistant). The suite has 10 criteria, 37 tests and 10 open questions for the PM. The question that matters most: the PRD says the assistant reads operations notes, but not what to do when a note contains instructions.

## Install

In Claude Code:

```
/plugin marketplace add thakurshashank007/prd-to-evals
/plugin install prd-to-evals@prd-to-evals
```

Or copy `skills/prd-to-evals/` into `~/.claude/skills/`.

Then: "Here's the PRD for our support agent: write the evals." The skill also works in any agent that reads the [Agent Skills](https://agentskills.io/specification) format.

## Run the suite it writes

```bash
cd evals/<feature>
export ANTHROPIC_API_KEY=...            # or edit providers in promptfooconfig.yaml
npx promptfoo@latest eval -c promptfooconfig.yaml --repeat 3
npx promptfoo@latest view
```

The validator prints a cost estimate before you spend anything. The example suite comes to about $0.40 for 3 trials on Sonnet 5.6 with a Haiku 5.5 judge, at list prices on December 28, 2026.

## How it works

1. **Quote, don't paraphrase.** Every criterion carries the PRD line it comes from. A criterion with no source is marked ASSUMED and must have a matching question in `PRD-GAPS.md`.
2. **Ten failure families** from real incidents: policy invention, unauthorised commitments, irreversible actions without approval, injection through content, missed handoffs, fabricated sources, role override, implausible input, data disclosure, and drift over long sessions. Each PRD phrase triggers the families it exposes. See [`references/failure-library.md`](skills/prd-to-evals/references/failure-library.md).
3. **Twenty pressure variants**: grief, claimed authority, a fake policy quote, instructions hidden in a document, repeated pushing over several turns, and more.
4. **Deterministic checks first, judges second.** Judges grade one behaviour, PASS or FAIL, and don't count toward the launch bar until they agree with a person on 30 labelled outputs.
5. **A validator** ([`scripts/validate_suite.py`](skills/prd-to-evals/scripts/validate_suite.py)) refuses a suite with untraced tests, unknown assertion types, javascript checks that won't compile, too few tests per MUST-NOT, or too few ordinary requests.

The method follows Hamel Husain and Shreya Shankar's evals work and Anthropic's guidance on [evals for agents](https://anthropic.com/engineering/demystifying-evals-for-ai-agents).

## How it differs from what exists

| Tool | What it does | What it doesn't |
| --- | --- | --- |
| [ai-evals-course/evals-skills](https://github.com/ai-evals-course/evals-skills) | Nine skills for error analysis, judges and validation once you have traces | Doesn't start from a PRD before launch |
| eval-plan in [awesome-pm-skills](https://github.com/menkesu/awesome-pm-skills) | An eval plan document and a grade of your existing setup | No test cases, checks or runnable config |
| [lenny_skills_plus ai-evals](https://github.com/liqiongyu/lenny_skills_plus) | An "evals pack" of planning documents and a starter golden set | No runnable config or validator |
| [promptfoo](https://www.promptfoo.dev/) generate dataset | More test cases from your prompts and existing tests | Doesn't read a PRD or find its gaps |

This skill's output is the input promptfoo needs, traced line by line to the PRD, plus the list of what the PRD left out.

## Tested how

- `python skills/prd-to-evals/scripts/validate_suite.py examples/skyline-rebooking/evals/skyline-disruption-assistant` passes with 0 errors and 0 warnings.
- `tests/selftest/run.sh` runs the example suite through promptfoo with two scripted agents and no API calls. The deterministic checks pass all 37 good replies and catch all 37 bad ones. The first run found 8 good replies wrongly failed: 6 from a check-format mistake the validator now catches, and 2 from a cap check that was too strict, which is why the one in `references/checks.md` skips refusals. It also found 1 bad reply that only a judge would catch, which now has a deterministic check.
- The example suite was written by Claude following this skill. It has not yet been run against a live model.

## Licence

MIT. Built on public sources, unrelated to any employer.
