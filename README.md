# Model Notes

Look at a removable partial denture framework. Explain what a marked part does before you see its name.

Model Notes is a small bilingual exercise for dental technology students. It covers the major connector, one minor connector and the occlusal rest. The answer checker runs locally and points to authored study notes; you can use the diagram and 3D view without it.

[Русская версия](README.ru.md) · [How it works and teaching sources](docs/how-it-works.md) · [Credits](THIRD_PARTY.md)

![The actual 3D exercise, with occlusal rests highlighted and the question visible](docs/overview.png)

## Start the exercise

For the diagram, 3D viewer and reading mode, install Python 3.10 or later and run these commands in the repository root:

```sh
python -B preflight.py
python -B server.py
```

Open http://127.0.0.1:8765/ in a browser on the same machine. Choose **English** or **RU**. On Windows, use `py -3` if `python` is not available.

**To enable the answer checker:** use CPython 3.11+ and follow the [verified model installation for Windows, macOS and Linux](RUN.md#enable-the-local-model). The current checker downloads about 490 MB of model assets on the first setup. No account or API key is needed. After installation, the exercise runs without internet; only the original lecture links need it.

The public [browser version](https://model-notes-moyisey.givingcouch64.chatgpt.site/) downloads approximately 383 MB for the NLI model and runtime; difficult answers can require another 135 MB. The diagram, 3D view and recorded examples require neither model.

## Explore the 3D framework

Choose **3D** to load the lower arch. In this example both first molars (36 and 46) are missing. **Teeth only** shows each gap between teeth 5 and 7. **Framework** shows the lingual bar, the four clasp assemblies with rests on 35, 37, 45 and 47, and a metal grid in each space. **Denture** adds the pink bases and artificial first molars. Choose **№** for full FDI labels. In the default orientation, the patient’s left (31–37) is at viewer left and their right (41–47) is at viewer right; the labels move with their teeth when you rotate. Hidden or crowded labels may be omitted. The grids retain the pink bases; in this exercise B marks the smaller link between the rest and the main connector, not a grid.

Drag to rotate, scroll or pinch to zoom, and tap a marked component or A/B/C to highlight the corresponding group on both sides. Selecting a point in **Teeth only** reveals the framework. Clasp arms, grids and bases provide context and remain neutral. Pan with two fingers or Shift-drag. Switching back to the diagram retains the current answer.

- **Focus on** moves the camera smoothly to the selected part. In close view, switch A/B/C to move between details. Tap a rest directly to choose the left or right side.
- **Lift framework** raises the metal as one piece. Use the slider for intermediate positions. Focus changes only the camera, not the lift height. Try this while focused on C, then choose **Lower framework** to see the rest meet the tooth. The percentage describes an illustrative distance in the scene. This movement is for teaching part relationships only.
- **Full arch** keeps the selected height. Reset returns to the seated overview. With focus on the model, use arrow keys, +, − and 0 to reset. On the slider, use arrows, Home or End. Reduced motion skips automatic transitions.

[Model history and limitations](docs/model-provenance.md). The teaching model in `model-notes-framework.glb` includes 12 natural and two artificial teeth. The viewer uses Canvas 2D and only requests local files. Its reader supports this asset’s uncompressed, indexed triangles and translation-only hierarchy. The cast and natural teeth store ambient visibility in the normalized 16-bit RGBA vertex attribute `COLOR_0`. The viewer moves the framework, bases and replacement teeth together along glTF +Y. Clasp deflection and bite forces are outside this illustration. If loading fails, the exercise and diagram remain available.

## What the check does

The browser sends the current answer to the local Python server. Multilingual mDeBERTa compares the answer with authored propositions. A small multilingual E5 encoder and three trained linear classifiers assist with difficult paraphrases only when the NLI evidence is compatible. Additional checks guard explicit contradictions and incomplete claims; no model is guaranteed to catch every error. No answer text is sent to a remote model. The app shows a written fact or hint, never model-generated dental text. If it can't evaluate an answer, the notes are still available.

The drawing and 3D model are simplified teaching illustrations, not to scale. The bar, rests, clasps and tooth contours are not anatomically exact and have not been reviewed by a dental instructor. They do not demonstrate clinical fit, treatment, fabrication or a real insertion path. The check does not assign a grade.

## Practice, not a grade

Possible spelling slips appear separately from the meaning check; applying them edits the answer but does not award a match. Missing concepts receive targeted questions instead of an immediate full answer. After checking an answer, open the comparison criterion to see the authored sentence and its source. The practice summary distinguishes a first and latest answer status from simply opening a note. Retry an unconfirmed point, or start a second recall pass after reviewing all three. A recorded example is available without loading the model; it shows actual fixed test answers and is labelled as a recording, not live inference. Answers and practice history are cleared on reload.

## What we tested

**Current release:** 18/18 correct explanations, 0/12 incomplete or wrong confirmations, 6/6 outside-scope rejections on an opened 36-case diagnostic replay. Previous 102: 55/60 and 0/42; fresh 20 focused A cases: 7/8 valid, 0/12 non-valid. These are synthetic diagnostics, not grades or clinical accuracy. [Full final results and reproducibility](docs/final-checks.md).

Earlier revisions tested the local server, model integrity, bilingual navigation, 3D loading and failure recovery, and the real pinned MiniLM model over the HTTP endpoint. Their results below are historical. The latest revision fixes a concrete failure: the checker previously missed even its own English note about the major connector. All six displayed facts now match with the installed model.

| 60 synthetic answers | Published Dec 22 | First Dec 23 revision (independent) | Latest regression replay |
| --- | ---: | ---: | ---: |
| Valid explanations recognized | 9 / 24 | 16 / 24 | 16 / 24 |
| Incorrect, incomplete or contradictory answers marked as matches | 4 / 30 | 3 / 30 | 0 / 30 |
| Unrelated requests marked as matches | 0 / 6 | 0 / 6 | 0 / 6 |

English and Russian valid recognition remains 9/12 and 7/12. The three previously confirmed wrong or contradictory C answers are now partial or unconfirmed. This latest replay is **diagnostic**, because the earlier outcomes informed the correction. Eight valid answers are still missed, and none of the six unrelated requests receives an explicit unsupported status. No instructor marked these synthetic answers. A matched response identifies the main idea only; additional assertions are not verified.

A 34-case targeted regression suite checks the narrower risks found by the two external reviews. The latest version recognizes all 12 intended valid examples and does not fully match any of 20 mixed, wrong or incomplete examples; both out-of-scope requests are rejected. These are author-written regression cases, not a new blinded evaluation. The fixed earlier development checks returned 41/43 and 11/12 expected outcomes without false confirmations.

**The checker is a revision aid, not a grader.** Compare your explanation with the cited teaching note. For a supported example on A, try “It joins the right and left sides of the framework.”

See [test cases and reproduction commands](qa/README.md), [the evaluation history and limitations](docs/testing.md), and [the 3D revision and geometry sweep](docs/model-provenance.md). The shortened notes and model references are in the [technical overview](docs/how-it-works.md).

Two additional fixed sets were authored by separate reviewers on December 24 with the same unchanged answer checker. The 36-case replay recognized 8/12 valid explanations and the sealed 30-case replay 6/12; neither fully confirmed a wrong, incomplete or contradictory answer (0/18 and 0/12). Neither matched unrelated requests (0/6 each); only one of twelve was explicitly classified outside the exercise. [Full method, failures and reproduction](docs/evaluation/dec24-fresh-review.md).

**Answer feedback, December 24:** the checker now points out which part of an explanation needs clarification and attempts bounded paraphrase recovery. On a final 24-case synthetic holdout, 6/12 correct answers matched (previously 5/12), and 0/12 incomplete or incorrect answers matched. The remaining six correct explanations were still unconfirmed. [Method and cases](docs/evaluation/semantic-feedback-dec24.md).

See [current answer checker, feedback and limitations](V4-REVIEW.md) and [final checks](docs/final-checks.md).

## Built during ForgeHacks

Before the event we had only the idea, not runnable code. After the event's build window opened at 17:00 UTC on December 20, we built the runnable exercise, the rotatable 3D view and local feedback tied to teaching notes. The [December 21 repository import](https://github.com/MOYISEY/model-notes/commit/4c4bdcfd9df1b3f1a5080b892b51c6e601de7992) collects that initial working version. A [later change](https://github.com/MOYISEY/model-notes/commit/69512e6b89c1390858cb6d4dc640352621009f66) kept feedback visible when revisiting a point.
