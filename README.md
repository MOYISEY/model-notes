# Model Notes

A short 3D exercise for dental technology students learning the parts of a removable partial denture.

Pick one of three marked parts. Explain what it does without looking at the note first. The local check compares your answer with a criterion written for that part. You can then read the source note and try again. If the check doesn't recognize your wording, it does not mean your answer is wrong.

## Try it locally

With Python 3.10 or later, run:

```sh
python -B preflight.py
python -B server.py
```

Open http://127.0.0.1:8765/ in a browser on the same machine and choose **English**. On Windows, use `py -3` if `python` is not available. The drawing, 3D view and notes work without model files. For answer checking, use CPython 3.11+ and follow the [local model setup for Windows, macOS and Linux](RUN.md#enable-the-local-model). No account or API key is needed.

[Русская инструкция](README.ru.md)

## What the check does

The browser sends the current answer to the local Python server. MiniLM compares it with a short authored statement; separate checks look for key details or reject requests outside the exercise. The app shows a written fact or hint, never model-generated dental text. If it can't evaluate an answer, the notes are still available.

The drawing is a schematic for revision. It isn't a design, fabrication or treatment guide, and the check doesn't assign a grade.

## What we've tested

The same 43 team-audit examples matched 28 expected outcomes on the original version, 35 on the bilingual candidate, and 36 after the rule re-audit. The latest run recognized 19 of the 22 correct answers in that set. On 12 additional English examples, the patched build matched 9 outcomes and recognized 3 of the 6 correct answers. Neither run produced a false confirmation across the 27 non-target cases. These are fixed synthetic checks that informed development, not an independent measure of model accuracy or student learning. In a separate reviewer-authored 30-answer set, the build accepted 6 of 12 correct answers and did not confirm any of the 18 incomplete or wrong answers. Point A accepted 1 of 4 correct answers. The reviewer supplied the labels; these results are not a student study or a guarantee against false confirmations.

The original notes cite lectures from the University of Baghdad and Mustansiriyah University. The optional MiniLMv2 checkpoint is pinned independently of this code; see [RUN.md](RUN.md).

To reproduce both synthetic checks with the model already installed, run `python -B audit_replay.py`.

## Built during ForgeHacks

We sketched the concept on December 16. After the event's build window opened at 17:00 UTC on December 20, we built the runnable exercise, the rotatable 3D view and local feedback tied to teaching notes. The [December 21 repository import](https://github.com/MOYISEY/model-notes/commit/4c4bdcfd9df1b3f1a5080b892b51c6e601de7992) collects that initial working version. A [later change](https://github.com/MOYISEY/model-notes/commit/69512e6b89c1390858cb6d4dc640352621009f66) kept feedback visible when revisiting a point.
