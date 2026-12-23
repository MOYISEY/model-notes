# Credits and third-party materials

## Language model and Python packages

The optional local answer checker uses the following packages; the earlier MiniLM checkpoint is historical. They are downloaded from their respective upstream projects, not copied into this repository.

| Component | Upstream source and published license |
| --- | --- |
| multilingual-MiniLMv2-L6-mnli-xnli, Moritz Laurer; ONNX export at revision `0a71e92a985b6e1ad1828cf67ce9c459639c1dca` | [Pinned checkpoint and its model card (MIT)](https://huggingface.co/MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli/tree/0a71e92a985b6e1ad1828cf67ce9c459639c1dca); [Microsoft UniLM base model license (MIT)](https://github.com/microsoft/unilm/blob/master/LICENSE) |
| ONNX Runtime 1.32.0 (CPU) | [Package](https://pypi.org/project/onnxruntime/1.32.0/), [MIT license](https://github.com/microsoft/onnxruntime/blob/v1.32.0/LICENSE) |
| Hugging Face Tokenizers 0.22.2 | [Package](https://pypi.org/project/tokenizers/0.22.2/), [Apache 2.0 license](https://github.com/huggingface/tokenizers/blob/v0.22.2/LICENSE) |
| NumPy (installed with model dependencies) | [BSD 3-clause license](https://numpy.org/doc/stable/license.html) |

The pinned checkpoint files are checked against byte counts and SHA-256 digests in `fetch_model.py`. The upstream package distributions and their dependencies carry their own license notices. No model weights, Python environment or package binaries are bundled.

## Dental source material

- University of Baghdad, College of Dentistry: [lecture 5, Component parts of a RPD, page 1](https://codental.uobaghdad.edu.iq/wp-content/uploads/sites/14/2021/01/Lecture-5-Component-parts-of-a-RPD.pdf#page=1).
- Mustansiriyah University: [lecture 6, Components of the removable partial denture, pages 1–2](https://uomustansiriyah.edu.iq/media/lectures/3/3_2021_11_30%2112_03_02_AM.pdf#page=2).
- Ankara University guides inform the illustration's [rest-seat shape](https://ekitap.ankara.edu.tr/dentures/chapter/destek-dis-hazirliklari/), [major connector](https://ekitap.ankara.edu.tr/dentures/chapter/major-baglayicilar/) and [minor connectors](https://ekitap.ankara.edu.tr/dentures/chapter/minor-baglayicilar/).

The teaching notes summarize terminology in short original wording and point to the lectures. The lecture PDFs, their figures and university branding are not bundled. The links do not imply endorsement, permission to republish the lectures, or instructor review of the project.

The project's teaching mesh is `model-notes-framework.glb` (Blender glTF exporter). It contains no external image files or texture references. Its geometry is illustrative, not a patient scan or a clinically validated appliance.

## Demo audio

The prepared English demo uses synthesized narration from [Piper's en_US-ljspeech-medium voice](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/ljspeech/medium/MODEL_CARD). Its model card identifies the training recordings as the [public-domain LJ Speech Dataset](https://keithito.com/LJ-Speech-Dataset/). No voice model or synthesis engine is distributed with the application.

This attribution list describes third-party materials only; it does not grant a license for the project's own code or assets.

The current checker uses [mDeBERTa 2mil7](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7) (MIT), ONNX revision `b5113eb38ab63efdd7f280f8c144ea8b13f978ce`, and [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) (MIT) with [Xenova ONNX conversion](https://huggingface.co/Xenova/multilingual-e5-small/tree/761b726dd34fb83930e26aab4e9ac3899aa1fa78). No model weights are redistributed.
