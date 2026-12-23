# Final answer-check verification, December 24

The final version recognizes both of the typo-heavy A answers missed in the previous run. The original sentence is still evaluated: a narrow, positive, cross-arch explanation can be compared against a contextual proposition. Explicit denial that the two sides are connected, competing endpoints and one-sided claims cannot get full confirmation from this path. No thresholds for B or C were lowered.

| Diagnostic dataset | Correct explanations confirmed | Incorrect/incomplete confirmed | Outside-scope requests explicitly rejected |
| --- | ---: | ---: | ---: |
| Previous 102 answers, replayed | 55/60 | 0/42 | — |
| Follow-up 36 answers, replayed after fixes | 18/18 | 0/12 | 6/6 |
| Fresh focused A set (20) | 7/8 | 0/12 | included in the 12 |

The 36-answer replay includes six exact answers, six paraphrases, six correct answers with typos, six incomplete, six wrong and six out-of-scope requests. The first attempt before corrections incorrectly confirmed a competing B endpoint. On the final replay, all expected results were obtained. Five valid explanations from the first 102 and one fresh A paraphrase remain unconfirmed. These synthetic tests informed iterations and are not an independent estimate of human learning or model accuracy in general.

Spelling is advisory: over the opened 138 diagnostic responses, 24/24 typo cases received at least one correction; none of the other 114 received a spelling suggestion. This does not guarantee every typo or grammar issue is detected. Suggestions do not change an answer automatically or alter its verdict. Incomplete answers now receive a directed question; the full criterion remains available by choice.

Verification: 45 Python unit/regression tests with actual pinned models, 25 local HTTP preflight checks, 19 spelling checks, 10 real local-server browser scenarios across 390 and 1024 px, and four final static-worker scenarios with hash-verified models served by a local same-origin testing fixture. The worker made GET requests only. The model assets were independently fetched from the pinned upstream revisions in earlier network testing; those timings and failure tests are recorded in V4-REVIEW.md.

The complete diagnostic outputs are in `qa/release-evidence/`. Use `qa/feedback_fresh_http.py` and the JSON input sets against the local server to reproduce the follow-up results. Run `node test_spelling.mjs` for the spelling unit checks. Model installation and security boundaries are documented in RUN.md.

Neither the model nor the 3D illustration is clinically validated. The exercise is for terminology practice, not a grade, treatment or fabrication instructions. No account, payment, patient records or personal information are required.
