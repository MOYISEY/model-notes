# Reproducing the answer checks

These are synthetic explanations, not instructor-graded answers, clinical accuracy data or evidence of student outcomes.

- `audit-cases.json` and `english-extra-cases.json` are the original fixed development sets. Run `python -B audit_replay.py` from the repository root after installing the pinned model.
- `final-development.json` has 36 synthetic phrases created and labelled before running the model (12 correct, 24 wrong, incomplete or contradictory).
- `final-holdout.json` has 48 phrases initially withheld from the first changes. After opening the first-pass results we made a second limited correction, so this set is now **diagnostic**, not independent evidence of the final revision.
- `final-independent.json` has 48 newly authored phrases (18 correct, 24 wrong/incomplete/contradictory, 6 out-of-scope). Its author was not shown the implementation, earlier phrase sets or model outputs. The file was frozen before the second revision was evaluated. SHA-256 hashes and counts are in `final-cases-frozen.txt`.

The HTTP runner records both the exact application status and the author's expected category. A non-target answer counts as a false confirmation only if the check returns `matched`; a correct answer counts as recognized only when it returns `matched`. Out-of-scope status is counted separately. A failure to recognize correct wording is not proof that the answer was wrong.

Start the app with the installed model (`python -B server.py`) in one terminal. In a second terminal, in the repository root:

```sh
python -B qa/review_http.py final-development.json final-development-results.json 8765
python -B qa/review_http.py final-holdout.json final-holdout-results.json 8765
python -B qa/review_http.py final-independent.json final-independent-results.json 8765
```

Each command writes the detailed outcomes to a file inside `qa/` and prints totals and per-part/language results. Do not use these outputs to tune the final independent set and then present it as untouched; a further iteration would require a new independent evaluation.

## December 23 correction cycle

- `review-diagnostic-20261223.json` is a 72-case set (30 valid, 30 non-target, 12 out-of-scope) initially withheld from v3, then **opened during** the last correction. It must not be used as independent evidence for v4.
- `final-holdout-20261223.json` is the final 60-case set (24 valid, 30 non-target, 6 out-of-scope), independently authored and frozen without reading the implementation or any evaluations. The frozen server was compared to the published version on the same input. Its results were not used to tune this release. It is synthetic, not instructor-validated.

With the server running at port 8765:

```sh
python -B qa/review_http.py review-diagnostic-20261223.json review72-results.json 8765
python -B qa/review_http.py final-holdout-20261223.json final60-results.json 8765
```

The exact results and separate English/Russian counts are in [docs/testing.md](../docs/testing.md). The six displayed-fact regressions are in `test_review_regressions.py` and are enabled against the pinned model with `RUN_LOCAL_MODEL_TESTS=1`. For optional Blender validation, see [geometry sweep](../docs/model-provenance.md).

## Late December 23: mixed-claim regressions

`postbonus-targeted.json` (34 author-written cases: 12 correct, 10 mixed additional assertions, 8 wrong, 2 incomplete, 2 unsupported) was frozen before the initial correction, SHA-256 `5d9fa2c43fc0f65d9a37af3fce21bfeda2ad06c54ba769cb02d91d9cb0515e5a`. The results were opened during the correction; this is a diagnostic regression set.

```sh
python -B qa/review_http.py postbonus-targeted.json postbonus-results.json 8765
python -B qa/review_http.py final-holdout-20261223.json final60-v5-results.json 8765
```

The old 60-case set is a diagnostic replay for the latest revision, not a new holdout. Keep the prior results alongside the new ones.
