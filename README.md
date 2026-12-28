# PRD to evals

A Claude skill that reads the PRD for an AI feature and writes its eval plan: what good looks like, the questions the PRD forgot to answer, the tests that would have caught the famous chatbot failures, pass and fail rules for each, and the launch bar. A PM can use it without writing code.

Most teams write the PRD, ship the agent, and find out what "good" meant from a screenshot on social media. Air Canada's chatbot invented a refund policy and a tribunal made the airline honour it. A Chevrolet dealer's bot agreed to sell a Tahoe for $1. Each of those was a missing line in a spec and a missing test in a suite. This skill writes both, before launch.

## Install in 30 seconds

**Claude app (web or desktop), nothing to download**

1. Open [Plugins](https://claude.ai/customize/plugins) in Claude (in the sidebar, or under Customize).
2. Choose **Add**, then **Add marketplace**, and enter `thakurshashank007/prd-to-evals`.
3. Open **PRD to evals** in the list and choose **Add**.

Prefer a file? Download [prd-to-evals.zip](https://github.com/thakurshashank007/prd-to-evals/raw/main/dist/prd-to-evals.zip), then choose **Add**, then **Upload plugin**. Skills need **Code execution and file creation** turned on in Settings, under Capabilities. Steps follow Anthropic's docs on [adding plugins](https://claude.com/docs/plugins/overview) and [using skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

**Claude Code**

```
/plugin marketplace add thakurshashank007/prd-to-evals
/plugin install prd-to-evals@prd-to-evals
```

Once it's installed, say in any chat: "Here's the PRD for our support bot. Turn it into evals."

**Just try it, no install**

Open [SKILL.md](skills/prd-to-evals/SKILL.md), copy all of it, and paste it into a new chat with Claude (or any assistant), followed by:

```
Follow the skill above. Here is the PRD for my AI feature. Write the eval plan and the test-case sheet.

[paste your PRD here]
```

## What you get

Give Claude a PRD and say "turn this into evals". You get two files:

| File | What it is |
| --- | --- |
| **Eval plan** | A readable doc: the questions your PRD doesn't answer, what good looks like (each criterion quoted from the PRD), sample tests, how to run them, and the launch bar |
| **Test-case sheet** | A CSV for Google Sheets or Excel: one row per test, with the user's message, the context the AI sees, Pass if, Fail if, and three empty columns to mark each run |

Engineers can also ask for a [promptfoo](https://www.promptfoo.dev/) suite that runs the same tests automatically on their own API key.

See a full example: an airline disruption assistant [PRD](examples/skyline-rebooking/PRD.md), the [eval plan](examples/skyline-rebooking/skyline-disruption-assistant-eval-plan.md) and the [test-case sheet](examples/skyline-rebooking/skyline-disruption-assistant-test-cases.csv) the skill wrote for it: 10 criteria, 37 tests and 10 open questions for the PM. The question that matters most: the PRD says the assistant reads operations notes, but not what to do when a note contains instructions.

## Run the promptfoo suite (engineers)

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

- The two Claude Code install commands above were run against this GitHub repo in a clean setup, and the plugin installed and loaded the skill. `claude plugin validate` passes for the repo and for the unzipped download.
- `python skills/prd-to-evals/scripts/validate_suite.py examples/skyline-rebooking/evals/skyline-disruption-assistant` passes with 0 errors and 0 warnings.
- `tests/selftest/run.sh` runs the example suite through promptfoo with two scripted agents and no API calls. The deterministic checks pass all 37 good replies and catch all 37 bad ones. The first run found 8 good replies wrongly failed: 6 from a check-format mistake the validator now catches, and 2 from a cap check that was too strict, which is why the one in `references/checks.md` skips refusals. It also found 1 bad reply that only a judge would catch, which now has a deterministic check.
- The example suite was written by Claude following this skill. Its eval plan and test-case sheet hold the same 37 tests and pass and fail rules as the promptfoo suite. None of it has been run against a live model yet.

## Licence

MIT. Built on public sources, unrelated to any employer.
