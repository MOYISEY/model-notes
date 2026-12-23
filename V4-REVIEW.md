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
