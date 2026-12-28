# Contributing

The most useful contributions:

- **A PRD and the suite the skill wrote for it**, under `examples/`, with notes on what it got wrong.
- **A new failure family or pressure variant**, with a public source for the incident behind it.
- **Better check recipes** in `references/checks.md`, each with a reply it should pass and one it should fail.

Run `python skills/prd-to-evals/scripts/validate_suite.py <suite>` and `tests/selftest/run.sh` before opening a pull request. Don't put real personal data in tests.
