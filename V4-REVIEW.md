# Private candidate: the answer checker, not the design

The learner should be able to explain a part in their own words. For the original incomplete B example, the checker now points to the missing endpoint instead of asking the student to repeat the textbook.

## What changed

- Primary model: quantized mDeBERTa-v3-base-xnli-multilingual-nli-2mil7, 338,679,133 bytes of weights. It was trained on multilingual NLI, including Russian. It compares a student's answer with the two concepts and full authored proposition.
- A compact second model (multilingual E5-small, 118,308,185 bytes of weights) is used only for harder paraphrases. Three regularized linear classifiers use its 384-dimensional embeddings. They were fitted on 460 existing synthetic diagnostic answers, with leave-one-set-out evaluation and a conservative NLI gate. The embedding score alone cannot confirm an answer.
- Explicit wrong endpoints, one-sided links, contradiction, extra claims, and the dangling “с большим” type of answer are guarded. Source notes, 3D geometry and clinical limitations are unchanged. No answer is transmitted to either model provider.

The browser loads the NLI model and runtime (roughly 383 MB) first; harder answers may require another 135 MB. The local Python downloader installs both. In browser testing, warm ordinary checks took about one second; harder ones took several seconds. Initial downloads depend on the connection. This remains a study aid, not an automated examiner.

## Results

| Dataset | Previous PR #5: correct accepted | Private v4: correct accepted | Non-correct matched by v4 |
|---|---:|---:|---:|
| historical diagnostic replay (460) | 135/174 | 163/174 | 0/286 |
| 48-case first independent comparison, later opened for corrections | 11/24 | 20/24 | 0/24 after guards |
| 36-case independently written set, frozen before the first hybrid test | 11/18 | 18/18 | 0/18 |
| 24-case follow-up, opened for a new contradiction guard | 8/12 | 10/12 | 0/12 after guard |

The historical run was fully scored once with the earlier hybrid, then 106 potentially affected cases were rescored with the integrated local implementation after refinements. Do not treat diagnostic replay as independent validation. In the 48-case first comparison, the NLI-only hybrid initially fully matched two invalid answers; the embedding-assisted version initially matched one. In the 24-case follow-up, a bypass-of-rest example was incorrectly confirmed before the explicit endpoint guard. Those failures remain part of the record. The 36-case independent result had zero full matches for invalid answers on its first run and on the integrated replay. All labels are synthetic, AI-assisted, not validated by students or instructors.

## Reproduce

Use [RUN.md](RUN.md) to install the exact pinned assets. Then:

```sh
python -B qa/v4_replay.py qa/v4-diagnostic-48.json qa/v4-independent-36.json qa/v4-followup-24.json
RUN_LOCAL_MODEL_TESTS=1 python -B -m unittest -v tests test_fetch_model test_http test_model_integrity test_review_guards test_review_regressions test_semantic_feedback test_hybrid_guards
python -B preflight.py --with-model
python -B live_eval.py
```

The separately packaged browser build was tested using the exact hash-verified model files served from a same-origin fixture, not a public rollout. The currently published site remains the previous version. No submission has been sent.

## Follow-up download and recovery check

A clean isolated Chromium run fetched both pinned models from their actual Hugging Face/CDN URLs over HTTPS; no certificate validation was disabled. The primary first answer completed after approximately 66 seconds with the cloud connection, and the first difficult answer requiring the secondary download took another 26 seconds. A subsequent ordinary check took 0.5 seconds. All external requests were GETs for model assets, no request had an answer body. Other networks and laptop performance may differ.

A primary fetch outage, a truncated response and a same-length corrupted file all failed closed, and the original study note remained accessible. Retrying with valid assets worked. The follow-up revision also preserves the primary model if the optional E5 download fails: it displays that the additional wording check is unavailable and offers the source criterion; ordinary answers remain checkable and the user can retry. In an actual browser fault test the primary weight file was requested once, not downloaded again after the second model failed. No new model weights, user storage or server endpoints were added.

## Learner-requested stress test

90 balanced synthetic questions plus 12 focused B cases were exercised through the actual HTTP endpoint. Categories deliberately include fully correct, equivalent paraphrases, correct answers with spelling mistakes, missing one required element, and explicit wrong answers. The first 60-case run exposed four incomplete explanations wrongly confirmed; a second set exposed two further vague B answers. We added a bounded completeness gate with spelling-tolerant concept detection: the model cannot fully confirm a statement missing either required concept. It does not replace the answer before model inference. When both concepts are mentioned but the models remain uncertain, the interface says so without calling the answer wrong. The cases were replayed after fixes, so these results are diagnostic rather than independent accuracy.

Use `python -B qa/v4_stress_http.py qa/v4-stress-60.json qa/v4-stress-30.json qa/v4-stress-B12.json`. All inputs and category-level outputs are included in the private review evidence. No public update or submission has occurred.

After the coverage and endpoint refinements, the actual local HTTP replay reports:
- exact: 18/18 matched;
- correct with spelling mistakes: 18/18 matched;
- paraphrases: 19/24 matched;
- incomplete: 0/24 fully matched (10 partial, 14 not enough);
- incorrect: 0/18 fully matched (1 partial, 17 not enough).

That is 55/60 valid explanations recognized and 0/42 non-valid explanations fully confirmed in the opened 102-case diagnostic replay. The 6 focused B paraphrases matched after broadening ordinary synonyms for the main connector; all six focused incomplete answers remained unconfirmed. These are AI-assisted synthetic tests, not a blinded estimate after the fixes. Five difficult correct paraphrases remain unconfirmed. The checker is designed to explain uncertainty rather than force the student's wording to be identical.
