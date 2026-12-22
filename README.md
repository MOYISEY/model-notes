# Model Notes

A short answer exercise for dental technology students learning the parts of a removable partial denture, with a diagram and an optional interactive 3D model.

Pick one of three marked parts. Explain what it does without looking at the note first. The local check compares your answer with a criterion written for that part. You can then read the source note and try again. If the check doesn't recognize your wording, it does not mean your answer is wrong.

## Try it locally

With Python 3.10 or later, run:

```sh
python -B preflight.py
python -B server.py
```

Open http://127.0.0.1:8765/ in a browser on the same machine and choose **English**. On Windows, use `py -3` if `python` is not available. The drawing, 3D view and notes work without the optional language model. For answer checking, use CPython 3.11+ and follow the [local model setup for Windows, macOS and Linux](RUN.md#enable-the-local-model). No account or API key is needed.

[Русская инструкция](README.ru.md)

## Explore the 3D framework

Choose **3D** to load the lower arch. In this example both first molars (36 and 46) are missing. **Teeth only** shows each gap between teeth 5 and 7. **Framework** shows the lingual bar, the four clasp assemblies with rests on 35, 37, 45 and 47, and a metal grid in each space. **Denture** adds the pink bases and artificial first molars. Choose **№** for full FDI labels. In the default orientation, the patient’s left (31–37) is at viewer left and their right (41–47) is at viewer right; the labels move with their teeth when you rotate. Hidden or crowded labels may be omitted. The grids retain the pink bases; in this exercise B marks the smaller link between the rest and the main connector, not a grid.

Drag to rotate, scroll or pinch to zoom, and tap a marked component or A/B/C to highlight the corresponding group on both sides. Selecting a point in **Teeth only** reveals the framework. Clasp arms, grids and bases provide context and remain neutral. Pan with two fingers or Shift-drag. Switching back to the diagram retains the current answer.

- **Focus on** moves the camera smoothly to the selected part. In close view, switch A/B/C to move between details. Tap a rest directly to choose the left or right side.
- **Lift framework** raises the metal as one piece. Use the slider for intermediate positions. Focus changes only the camera, not the lift height. Try this while focused on C, then choose **Lower framework** to see the rest meet the tooth. The percentage describes an illustrative distance in the scene. This movement is for teaching part relationships only.
- **Full arch** keeps the selected height. Reset returns to the seated overview. With focus on the model, use arrow keys, +, − and 0 to reset. On the slider, use arrows, Home or End. Reduced motion skips automatic transitions.

The teaching model in `model-notes-framework.glb` includes 12 natural and two artificial teeth. The viewer uses Canvas 2D and only requests local files. Its reader supports this asset’s uncompressed, indexed triangles and translation-only hierarchy. The cast and natural teeth store ambient visibility in the normalized 16-bit RGBA vertex attribute `COLOR_0`. The viewer moves the framework, bases and replacement teeth together along glTF +Y. Clasp deflection and bite forces are outside this illustration. If loading fails, the exercise and diagram remain available.

## What the check does

The browser sends the current answer to the local Python server. MiniLM compares it with a short authored statement; separate checks look for key details or reject requests outside the exercise. The app shows a written fact or hint, never model-generated dental text. If it can't evaluate an answer, the notes are still available.

The drawing and 3D model are simplified teaching illustrations, not to scale. The bar, rests, clasps and tooth contours are not anatomically exact and have not been reviewed by a dental instructor. They do not demonstrate clinical fit, treatment, fabrication or a real insertion path. The check does not assign a grade.

## What we've tested

The same 43 team-audit examples matched 28 expected outcomes on the original version, 35 on the bilingual candidate, and 36 after the rule re-audit. The latest run recognized 19 of the 22 correct answers in that set. On 12 additional English examples, the patched build matched 9 outcomes and recognized 3 of the 6 correct answers. Neither run produced a false confirmation across the 27 non-target cases. These are fixed synthetic checks that informed development, not an independent measure of model accuracy or student learning. In a separate AI-assisted reviewer-authored synthetic set of 30 answers, the build accepted 6 of 12 correct answers and confirmed none of the 18 incomplete or incorrect answers. Point A accepted 1 of 4 correct answers. The labels are not instructor grades. These results do not guarantee that future incorrect answers will be rejected.

The original notes cite lectures from the University of Baghdad and Mustansiriyah University. The optional MiniLMv2 checkpoint is pinned independently of this code; see [RUN.md](RUN.md).

To reproduce both synthetic checks with the model already installed, run `python -B audit_replay.py`.

## Built during ForgeHacks

Before the event we had only the idea, not runnable code. After the event's build window opened at 17:00 UTC on December 20, we built the runnable exercise, the rotatable 3D view and local feedback tied to teaching notes. The [December 21 repository import](https://github.com/MOYISEY/model-notes/commit/4c4bdcfd9df1b3f1a5080b892b51c6e601de7992) collects that initial working version. A [later change](https://github.com/MOYISEY/model-notes/commit/69512e6b89c1390858cb6d4dc640352621009f66) kept feedback visible when revisiting a point.
