from pathlib import Path
from urllib.request import urlopen
import shutil
BASE="https://huggingface.co/MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli/resolve/0a71e92a985b6e1ad1828cf67ce9c459639c1dca/onnx/"
DEST=Path(__file__).resolve().parent / ".local" / "model"
DEST.mkdir(parents=True,exist_ok=True)
for name in ("config.json","tokenizer.json","model.onnx"):
    tmp=DEST/(name+".part")
    with urlopen(BASE+name,timeout=90) as response, tmp.open("wb") as out:
        shutil.copyfileobj(response,out)
    tmp.replace(DEST/name)
    print(name,flush=True)
