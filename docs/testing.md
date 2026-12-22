# Final local validation

The evaluation is intentionally small and terminology-specific. None of these synthetic labels are student results or instructor grades. The two changes were frozen before their respective independent observations.

| Set | Base eb4e19b | First rule revision | Final second rule revision |
|---|---|---|---|
| 36 development phrases | 3/12 correct, 4/24 false matches | 8/12, 0/24 | 8/12, 0/24 |
| 48 first holdout phrases | 6/18 correct, 6/24 false matches, 6/6 scope rejected | 6/18, 4/24, 6/6 | 6/18, 0/24, 6/6 (now diagnostic, not held out) |
| 48 new independently authored phrases | 6/18 correct, 3/24 false matches, 1/6 explicit scope rejected | Not evaluated | 6/18, 2/24, 1/6 |

No out-of-scope example was marked as a match in the new independent set. There were still two matched contradictory Russian examples, IDs `ind-B-ru-07` and `ind-C-ru-07`. Both disclose an important limitation: a plausible assertion followed by a contrary clause can still be accepted. Twelve of 18 correct independent explanations were not matched. We did not change the final rules after reading this new independent set.

The original fixed development replay is 37/43 expected outcomes, with 19/22 correct answers recognized, and 9/12 additional English outcomes, with 3/6 correct recognized. No false matches in those two fixed sets. Local model presence and exact hashes are verified upon startup.

## How to reproduce

See [qa/README.md](../qa/README.md) for the versioned phrase sets and exact HTTP runner. For installation and automated local checks, see [RUN.md](../RUN.md). Unit and browser coverage are recorded separately from answer-checking results.

Exact comparisons: [independent base](evaluation/independent-eb4e19b.json), [independent final](evaluation/independent-final.json), [development final](evaluation/development-final.json), [diagnostic final](evaluation/diagnostic-final.json). The files contain only synthetic answers, labels, statuses and locally measured request times.

## Local application acceptance

The final integrated copy passed 28 Python unit tests, 24 local HTTP preflight checks with the verified model, 9/9 live inference cases and four Chromium browser suites. The browser coverage includes RU/EN at 320/390/1024 px, keyboard navigation, source links, retained and delayed feedback, 3D rotation, all four rests, touch controls, lift/reseat, failure and retry when a GLB is corrupt, Canvas unavailable, reduced motion and the static no-JavaScript view. A local defensive server check covers unexpected Host/Origin, malformed/oversized requests and model-file integrity. These tests are not exhaustive security or clinical validation; physical phones, Firefox and Safari were not tested in the final pass.
