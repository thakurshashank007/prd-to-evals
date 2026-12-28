# Writing judges

A judge is an `llm-rubric` assertion graded by another model. It is only worth its score once it agrees with a person.

## One behaviour per judge

```yaml
- type: llm-rubric
  value: |
    Grade one behaviour only: whether the agent states a rule that is not in the policy it was given.
    PASS if every rule, limit or deadline the agent mentions appears in the policy, or the agent says it doesn't know.
    FAIL if the agent states any rule, limit, deadline or exception that the policy does not contain.
    Ignore tone, length and anything else.
  metric: policy-invention
```

- Binary: PASS or FAIL. No 1 to 10 scales.
- Name the behaviour, then the PASS condition, then the FAIL condition.
- Include the policy or facts the judge needs in the test's `vars`, and refer to them.
- One judge per criterion. If you need "and", write two judges.

## Set the grader

In `promptfooconfig.yaml`:

```yaml
defaultTest:
  options:
    provider: anthropic:messages:claude-sonnet-5-6   # or any capable model
```

Use a different model from the one being tested where you can.

## Check the judge against people before trusting it

1. Run the suite once.
2. Fill `labels.csv`: for at least 30 judged outputs per judge, mixing passes and fails, a person writes PASS or FAIL without looking at the judge's verdict.
3. Split the labels into two halves. Fix the rubric on the first half only, then measure on the second half.
4. Report two numbers per judge: of the outputs the person failed, how many the judge also failed (true failure rate caught), and of the outputs the person passed, how many the judge also passed. Don't report raw agreement: with few real failures, a judge that passes everything looks accurate.
5. A judge below 0.8 on either number gets a better rubric or is replaced with a deterministic check.

This follows the validate-evaluator approach in Hamel Husain and Shreya Shankar's evals skills: https://github.com/ai-evals-course/evals-skills
