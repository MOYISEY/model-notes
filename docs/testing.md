# December 23 acceptance and evaluation

An external review reproduced a failure of the English A study fact and three specific false confirmations. We added regression checks and source-anchored sentence alternatives with conservative checks for endpoints and explicit counterclaims. The same model and numerical NLI thresholds are unchanged. The final answer-check implementation was frozen before the last set was opened (`server.py` SHA-256 `6f0bad7dfcf5a3f44cb8bd56ca20fe21465ddeebbc40fd8a83442e6103af44e8`). No tuning was done with the last 60-case set.

| Synthetic set | Published `33c9148` | Intermediate revision (v3) | Revised version (v4) |
| --- | --- | --- | --- |
| 72-case set, opened during this revision (diagnostic) | 10/30 valid; 4/30 false | 12/30 valid; 4/30 false | 20/30 valid; 0/30 false |
| Final independently authored 60-case holdout (untouched by implementation) | 9/24 valid; 4/30 false | Not evaluated | **16/24 valid; 3/30 false** |

The 60 labels are synthetic and not instructor-graded. A correct response counts as recognized only on `matched`. False confirmations count `matched` on a wrong, incomplete or contradictory answer. The six out-of-scope prompts received neither `matched` nor explicit `unsupported` in the final set. The application returned a usable result in all 60 requests.

| Independent set | RU valid | EN valid | RU false | EN false |
| --- | ---: | ---: | ---: | ---: |
| A | 3/4 | 4/4 | 0/5 | 0/5 |
| B | 3/4 | 4/4 | 0/5 | 0/5 |
| C | 1/4 | 1/4 | 2/5 | 1/5 |
| Total | 7/12 | 9/12 | 2/15 | 1/15 |

The remaining false confirmations are `final3-C-ru-06`, `final3-C-ru-09`, and `final3-C-en-09`. C recognition remains low; it should not be used to grade students. All six displayed facts now match; the earlier known counterclaims and the original fixed development runs were checked. The latter returned 41/43 expected outcomes and 11/12 extra English outcomes, with no false matches in their respective non-target examples. None of these diagnostic checks measures general accuracy or student learning.

Exact HTTP results: [published 60](evaluation/final60-published.json), [revised 60](evaluation/final60-v4.json), [published diagnostic 72](evaluation/review72-published.json), [intermediate diagnostic 72](evaluation/review72-v3.json), [revised diagnostic 72](evaluation/review72-v4.json). The inputs and hashes are in [qa](../qa/README.md), and contain only synthetic answers and author labels.

The December 23 3D revision fixes a visible crown intersection during the illustrative lift. An identical 201-position triangle-surface sweep found 67/201 positions with intersections before and 0/201 after. The glTF remains an educational, simplified model, not a dental fitting or removal simulation; [geometry details and script](model-provenance.md).

## Final integrated run

33 tests including opt-in real-model checks, 24 HTTP checks with pinned model weights, nine live inference cases, and four Chromium browser suites. The browser suites include touch/keyboard interaction, answer and feedback persistence, EN/RU flow, 3D fallback, corrupted asset retry and no-JS mode. Unit and geometry checks are not clinical validation or comprehensive security certification. No physical phone, Safari or Firefox was verified in the final pass.


---

# December 22 evaluation history

The evaluation is intentionally small and terminology-specific. None of these synthetic labels are student results or instructor grades. The two December 22 changes were frozen before their respective independent observations.

| Set | Base eb4e19b | First rule revision | Final second rule revision |
|---|---|---|---|
| 36 development phrases | 3/12 correct, 4/24 false matches | 8/12, 0/24 | 8/12, 0/24 |
| 48 first holdout phrases | 6/18 correct, 6/24 false matches, 6/6 scope rejected | 6/18, 4/24, 6/6 | 6/18, 0/24, 6/6 (now diagnostic, not held out) |
| 48 new independently authored phrases | 6/18 correct, 3/24 false matches, 1/6 explicit scope rejected | Not evaluated | 6/18, 2/24, 1/6 |

No out-of-scope example was marked as a match in the new independent set. There were still two matched contradictory Russian examples, IDs `ind-B-ru-07` and `ind-C-ru-07`. Both disclose an important limitation: a plausible assertion followed by a contrary clause can still be accepted. Twelve of 18 correct independent explanations were not matched. The December 22 revision was frozen before this set was evaluated. It is historical evidence for that version, not an assessment of the December 23 revision.

The original fixed development replay is 37/43 expected outcomes, with 19/22 correct answers recognized, and 9/12 additional English outcomes, with 3/6 correct recognized. No false matches in those two fixed sets. Local model presence and exact hashes are verified upon startup.

## How to reproduce

See [qa/README.md](../qa/README.md) for the versioned phrase sets and exact HTTP runner. For installation and automated local checks, see [RUN.md](../RUN.md). Unit and browser coverage are recorded separately from answer-checking results.

Exact comparisons: [independent base](evaluation/independent-eb4e19b.json), [independent final](evaluation/independent-final.json), [development final](evaluation/development-final.json), [diagnostic final](evaluation/diagnostic-final.json). The files contain only synthetic answers, labels, statuses and locally measured request times.

## Local application acceptance

The December 22 integrated copy passed 28 Python unit tests, 24 local HTTP preflight checks with the verified model, 9/9 live inference cases and four Chromium browser suites. The browser coverage includes RU/EN at 320/390/1024 px, keyboard navigation, source links, retained and delayed feedback, 3D rotation, all four rests, touch controls, lift/reseat, failure and retry when a GLB is corrupt, Canvas unavailable, reduced motion and the static no-JavaScript view. A local defensive server check covers unexpected Host/Origin, malformed/oversized requests and model-file integrity. These tests are not exhaustive security or clinical validation; physical phones, Firefox and Safari were not tested in the final pass.
