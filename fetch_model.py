"""Install the exact pinned model without promoting a partial transfer."""
from hashlib import sha256
from http.client import HTTPException
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

BASE = "https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/resolve/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/"
EMBED_BASE = "https://huggingface.co/Xenova/multilingual-e5-small/resolve/761b726dd34fb83930e26aab4e9ac3899aa1fa78/"
DEST = Path(__file__).resolve().parent / ".local" / "nli-v4"
EMBED_DEST = Path(__file__).resolve().parent / ".local" / "e5-v4"
ASSETS = {'config.json': (1093, 'bc7b85f164a17c1b007d87fb99d3676f4a4d2e6511d2288dd3f5334dc0f34e6b'), 'tokenizer.json': (16316151, 'e23095eb61ba944c7be3a5d3e8ec19e37ce7ced0daa03550bde03e83c21b3f8a'), 'model.onnx': (338679133, '18307c3bcb5d896a624c077af061b259d341829f3d13c8b3d49a044e28d4fe6a')}
EMBED_ASSETS = {'config.json': (658, 'cb99455288675345e1a4f411438d5d0adbba5fbd3a67ea4fb03c015433b996c1'), 'tokenizer.json': (17082730, '0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39'), 'model.onnx': (118308185, 'f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193')}
CHUNK = 1024 * 1024


def intact(path, size, digest):
    if not path.is_file() or path.stat().st_size != size:
        return False
    value = sha256()
    with path.open("rb") as data:
        for chunk in iter(lambda: data.read(CHUNK), b""):
            value.update(chunk)
    return value.hexdigest() == digest


def copy_checked(response, output, size, digest):
    remaining = size
    value = sha256()
    while remaining:
        chunk = response.read(min(remaining, CHUNK))
        if not chunk:
            raise ValueError(f"download ended at {size-remaining} of {size} bytes")
        if len(chunk) > remaining:
            raise ValueError(f"download exceeded the expected {size} bytes")
        remaining -= len(chunk)
        value.update(chunk)
        output.write(chunk)
    if response.read(1):
        raise ValueError(f"download exceeded the expected {size} bytes")
    if value.hexdigest() != digest:
        raise ValueError("download failed the pinned SHA-256 check")


def fetch(dest, name, size, digest, open_url=urlopen, base=BASE):
    final = dest / name
    if intact(final, size, digest):
        return "already verified"
    failure = None
    for _ in range(3):
        tmp = None
        try:
            with NamedTemporaryFile(dir=dest, prefix=f".{name}.", suffix=".part", delete=False) as out:
                tmp = Path(out.name)
                with open_url(base + ("onnx/model_quantized.onnx" if name=="model.onnx" else name), timeout=90) as response:
                    copy_checked(response, out, size, digest)
            tmp.replace(final)
            return "downloaded and verified"
        except (OSError, ValueError, HTTPException) as err:
            failure = err
        finally:
            if tmp is not None:
                tmp.unlink(missing_ok=True)
    raise RuntimeError(f"{name}: no verified download after 3 attempts: {failure}") from failure


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    EMBED_DEST.mkdir(parents=True,exist_ok=True)
    for folder, assets, base in ((DEST,ASSETS,BASE),(EMBED_DEST,EMBED_ASSETS,EMBED_BASE)):
        for name,(size,digest) in assets.items():
            print(f"{folder.name}/{name}: {fetch(folder,name,size,digest,base=base)}",flush=True)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as err:
        raise SystemExit(str(err)) from err
