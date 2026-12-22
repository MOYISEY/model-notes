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
