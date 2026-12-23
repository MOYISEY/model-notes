# Feedback after a near-correct answer

A learner entered a Russian answer at B with the last word ("соединителем") missing. The checker returned a general retry message instead of saying what was missing.

The change retains the original pinned MiniLM checkpoint and source notes. The recovery path identifies two concepts and their relationship, normalizes a small set of equivalent phrases, and checks the full proposition with NLI. The two-way entailment path remains available; an explicit relation can also be supported by a less strict NLI result. Neither word presence nor a neutral model score alone constitutes confirmation. Negation, competing roles and additional assertions still matter. No cloud inference or new data collection was introduced.

The interface now provides a bounded hint rather than asking the student to repeat their answer. B explicitly names the other endpoint, A names the cross-arch connection, and C separates placement from vertical support. When automatic verification fails, the source criterion appears with a clear statement that uncertainty is not proof of an incorrect answer.

## Evidence

The 364 historical cases are diagnostic replays, not a new independent test. On them, 113/138 valid answers match rather than 100/138, and no invalid answer is fully confirmed (previously 1 of 226). Extra wording and contradictions are still guarded.

Two independently authored sets were opened during development:
- `semantic-holdout-20261224.json`: 8/12 → 9/12 valid, 0/24 non-valid fully matched in both.
- `semantic-frozen-20261224.json`: 2/12 → 7/12 valid, 0/24 non-valid fully matched in both.

The final 24-case set was authored without the implementation or scores, after the rules were fixed:
- 5/12 → 6/12 valid answers matched.
- 0/12 incomplete, wrong or contradictory answers fully matched, both before and after.
- Six correct answers remained unconfirmed. This is still an imperfect practice aid, not a grader. There is no student or instructor validation.

These are synthetic model-assisted examples, not clinical labels. The files contain every input, and the replay prints each decision. SHA-256 of the final set: `0fbf368a5deb6e9ea25a0c026093c1c189d9a857d7d8fac401d7869443486f44`.

```sh
python -B qa/semantic_replay.py qa/semantic-holdout-20261224.json qa/semantic-frozen-20261224.json qa/semantic-independent-20261224.json
RUN_LOCAL_MODEL_TESTS=1 python -B -m unittest -v test_semantic_feedback
```
