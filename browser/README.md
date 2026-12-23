# Browser deployment

This is the complete static browser build, including the runtime and third-party notices. No model weights are bundled. Start a local static server from the repository root:

```sh
python -m http.server 8771 --bind 127.0.0.1 --directory browser
```

Open http://127.0.0.1:8771/. First inference downloads pinned model assets from Hugging Face with size and SHA-256 verification. A dedicated Web Worker performs the check on the device. The production host uses the policies in `_headers`; the small Python static server is for local testing only.

The Python application in the repository root can run offline after installing the models; see RUN.md. Both implementations use the same teaching notes, geometry, rubric and checking rules. The public demo is https://model-notes-moyisey.givingcouch64.chatgpt.site/.
