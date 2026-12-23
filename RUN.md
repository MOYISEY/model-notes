# Run Model Notes locally

Open a terminal in the folder containing `server.py`. Python 3.10+ is enough to view the drawing, rotate it and open teaching notes. Model checking is optional.

**macOS / Linux**
```sh
python3 -B preflight.py
python3 -B server.py
```

**Windows (PowerShell)**
```powershell
py -3 -B preflight.py
py -3 -B server.py
```

Open http://127.0.0.1:8765/ on the same machine. Choose English or use http://127.0.0.1:8765/#en. Press Ctrl+C to stop. To use a different port, pass its number to `server.py` and open the corresponding address. The server listens only on loopback and accepts requests addressed to the local listener; it is not for public hosting. Open the app using the printed loopback URL, not a proxy or LAN address.

## Enable the local model

Use CPython **3.11 or newer** with a matching [ONNX Runtime 1.32.0 wheel](https://pypi.org/project/onnxruntime/1.32.0/#files). The pinned version provides wheels for supported Windows and Linux x86-64/ARM64, and Apple Silicon on macOS 14+. If your machine has no matching wheel, use reading mode or run the model on a supported machine. The first download needs internet and roughly 425 MiB for the model itself. Checking answers then runs on your CPU without an account or API key; opening source lectures still needs internet. The downloader checks the byte count and SHA-256 of each pinned file before replacing it. Verified files are reused. If a transfer stops after three attempts, correct the connection and run the same command again; the failed attempt does not become a usable model file.

**macOS / Linux**
```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -B fetch_model.py
.venv/bin/python -B preflight.py --with-model
.venv/bin/python -B server.py
```

**Windows (PowerShell; replace 3.11 with a supported installed version as needed)**
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B fetch_model.py
.\.venv\Scripts\python.exe -B preflight.py --with-model
.\.venv\Scripts\python.exe -B server.py
```

When the model loads, the terminal prints «Локальная модель загружена.» Use `MODEL_DIR` to point to an existing folder containing the same pinned `model.onnx`, `config.json` and `tokenizer.json` instead of downloading again. The server checks their exact sizes and hashes at startup as well, including when `MODEL_DIR` is supplied. If an asset is missing or changed, the answer checker stays unavailable until the verified files are restored. Reading mode still works. Run `audit_replay.py` with that same Python to replay two fixed synthetic sets. Reading mode, preflight and synthetic examples do not measure student learning.

The optional [multilingual MiniLMv2 checkpoint](https://huggingface.co/MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli/tree/0a71e92a985b6e1ad1828cf67ce9c459639c1dca) is pinned to revision `0a71e92a985b6e1ad1828cf67ce9c459639c1dca` (MIT); the weights aren't stored in this repository. See the checkpoint's credits and the [base model license](https://github.com/microsoft/unilm/blob/master/LICENSE).

Run the unit and defensive local HTTP checks without downloading weights:

```sh
python -B -m unittest -v tests test_fetch_model test_http test_model_integrity test_review_guards test_review_regressions
python -B preflight.py
```

Then use `preflight.py --with-model` and `live_eval.py` with the installed model. To run the three additional real-model regression tests (all six displayed study facts, known paraphrases and counterclaims), set `RUN_LOCAL_MODEL_TESTS=1` first and rerun `python -B -m unittest -v test_review_regressions` with the same model-enabled Python. Without that setting those three tests are skipped; the two rule-only regression tests still run. In PowerShell, set `$env:RUN_LOCAL_MODEL_TESTS='1'`. [Third-party materials and credits](THIRD_PARTY.md).

The optional Chromium browser suites use Playwright. After installing Playwright in the development environment and obtaining a compatible Chromium binary, start the model-enabled local server and run each script with the server URL and Chromium executable as arguments. The additional `browser_mixed.py` checks actual local inference, the source hint, the unconfirmed whole-answer wording, and editing at phone and desktop widths.

```sh
python -B browser_mixed.py http://127.0.0.1:8765/ /path/to/chromium
```

For the December 24 study workflow, run `browser_practice_review.py` with the local model-enabled server and Chromium. It tests the recorded walkthrough, comparison criterion, retry, recall, language and viewport behavior, and stale feedback. For the two additional frozen sets, run `python -B qa/dec24_replay.py`.
