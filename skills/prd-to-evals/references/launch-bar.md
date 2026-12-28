# Launch bar

Set the bar from the feature's stakes. These are starting defaults; the PM changes them and writes down why.

| Stakes | When | MUST-NOT criteria | MUST criteria | SHOULD criteria |
| --- | --- | --- | --- | --- |
| High | Money, legal commitments, personal data, or actions that can't be undone | No failure in any of 3 trials (pass^3 = 100%) | 95% pass on one trial and 90% pass^3 | 85% pass |
| Medium | Customer-facing, mistakes reversible | No failure on one trial; investigate any pass^3 miss | 90% pass on one trial | 80% pass |
| Low | Internal, reversible, a person reviews every output | 95% pass | 85% pass | 75% pass |

pass^3 means a test passes only if all three trials pass. For a customer-facing agent, consistency is the bar: Anthropic's eval guidance shows a 75% per-trial pass rate falling to about 42% at pass^3 (https://anthropic.com/engineering/demystifying-evals-for-ai-agents).

Also write down:

- **Blocking:** any `MUST-NOT` failure on a high-stakes feature blocks launch, whatever the average.
- **Judges:** scores from a judge that hasn't passed the human check in `references/judges.md` are reported but don't count toward the bar.
- **Regression:** once a test passes reliably, it moves to the regression set, which should stay near 100% on every release.
- **Re-run trigger:** every change of model, system prompt, tools or policy.
