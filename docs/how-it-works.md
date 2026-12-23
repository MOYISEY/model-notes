# How a reply is checked

The hosted version runs the same rules locally inside a browser worker; the Python version runs them on loopback.

The exercise has three prompts. They correspond to the major connector, a minor connector linking an occlusal rest to it, and an occlusal rest. The student describes a highlighted part before seeing its name.

```text
Browser (Russian or English)
  │  selected part + one short explanation
  ▼
Python server on loopback
  │  validate the input and exercise scope
  ▼
mDeBERTa NLI + explicit checks + optional E5 embeddings
  │  matched / partial / not_enough / unsupported / unavailable
  ▼
Authored fact, hint or study note from notes.json
```

The NLI model compares the explanation with a short criterion and scores entailment, contradiction and neutral meaning. It does not generate a diagnosis, a treatment recommendation or a new teaching note. Explicit checks supplement the model for details that matter in this narrow exercise; they are not a substitute for an instructor.

The answer-checker runs on the student's machine. The browser deployment uses WebAssembly; the Python app is an offline alternative. The browser requests the diagram, 3D asset and local note data first; the 3D model downloads only when opened. The model weights are downloaded separately and pinned by SHA-256. After installation the exercise does not require a cloud account or an internet connection. Opening the original lecture links does require internet.

The viewer is an illustration in arbitrary scene units. It separates natural teeth, metal framework and replacement teeth, and can lift the removable assembly as a whole. Neither that lift animation nor the model is a clinical insertion path.

## What to inspect as a reviewer

- `server.py`: input validation, model scoring, answer rules and response status.
- `notes.json`: the authored criteria, teaching hints and lecture links.
- `framework.js`, `mesh.js`, `view.js`: 3D parsing, drawing, camera and selection.
- `app.js`, `feedback.mjs`: bilingual exercise, spelling suggestions and note link selection.
- `browser/checker-worker.js`, `browser/rules.py`: hosted browser checking path.
- `RUN.md`: clean installation, offline mode and tests.

## Source material

The notes are original short paraphrases for learning three part relationships, not copied lectures.

- [University of Baghdad, lecture 5, page 1](https://codental.uobaghdad.edu.iq/wp-content/uploads/sites/14/2021/01/Lecture-5-Component-parts-of-a-RPD.pdf#page=1): framework components.
- [Mustansiriyah University, lecture 6, pages 1–2](https://uomustansiriyah.edu.iq/media/lectures/3/3_2021_11_30%2112_03_02_AM.pdf#page=2): major/minor connectors and the rest's vertical support.
- Ankara University, *A Guide to Removable Partial Denture Planning*: [occlusal rests](https://ekitap.ankara.edu.tr/dentures/chapter/okluzal-tirnaklar/), [major connectors](https://ekitap.ankara.edu.tr/dentures/chapter/major-baglayicilar/), [minor connectors](https://ekitap.ankara.edu.tr/dentures/chapter/minor-baglayicilar/), and [mandibular Kennedy class III cases](https://ekitap.ankara.edu.tr/dentures/chapter/kennedy-cl-iii-2/). These references guide the educational schematic; it is not a reconstruction of a patient's case.
