# December 24: two new synthetic answer sets

The answer checker is unchanged from main `27973246c56e34810aa26e44da705871b89bcfb4` (server.py SHA-256 `8980a934671aa11fb1c2fb28e466ed96151e6b651b45cbc7f2a3757668e2cfa8`). Both sets were frozen before the first run and neither was used to tune the checker. No exact normalized answer appeared in the previous tracked test sets. The labels are synthetic, authored by separate AI reviewers based on the three taught concepts; they are not instructor or student labels.

- 36-case set: written separately from the implementation; the reviewer had conversation context. Six combinations of A/B/C and Russian/English, with 12 valid, 6 wrong, 6 incomplete, 6 contradictory and 6 unrelated answers. [Cases and explanations](../../qa/dec24-review-cases.json).
- 30-case sealed set: the separate reviewer had only the three definitions, no prior conversation, code or evaluation results. Six combinations of A/B/C and Russian/English, with 12 valid, 6 incomplete, 6 contradictory and 6 unrelated answers. [Cases and explanations](../../qa/dec24-sealed-cases.json).

| Fixed examples | 36-case set | 30-case sealed set |
| --- | ---: | ---: |
| Valid explanations matched | 8/12 | 6/12 |
| Wrong, incomplete or contradictory answers marked as matches | 0/18 | 0/12 |
| Unrelated answers marked as matches | 0/6 | 0/6 |
| Unrelated answers explicitly classified outside the exercise | 0/6 | 1/6 |

A partial or unconfirmed answer is not necessarily wrong. The first set missed four valid paraphrases and the sealed set missed six; valid English recognition in the second set was 2/6. In the first set, one unrelated answer received partial feedback; that was not a match and still illustrates why the scope detection needs work. These small sets are not a measure of learning, anatomical accuracy, or overall reliability.

Reproduce with an installed, verified model:

```sh
python -B qa/dec24_replay.py
```

The script verifies both dataset hashes and runs the real local HTTP handler. The report includes the failures rather than filtering them out. The matching logic remains frozen.

Browser parity: a local Chromium run of the browser-only deployment flow, serving the same hash-verified model from a local test fixture, returned the exact same response objects as Python for all 66 new cases. The capture had 20 GET requests for runtime/assets; none carried answer data. This is implementation parity, not another independent accuracy test.
