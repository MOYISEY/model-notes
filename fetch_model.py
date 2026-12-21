"""Install the exact pinned model without promoting a partial transfer."""
from hashlib import sha256
from http.client import HTTPException
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

BASE = (
    "https://huggingface.co/MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli/"
    "resolve/0a71e92a985b6e1ad1828cf67ce9c459639c1dca/onnx/"
)
DEST = Path(__file__).resolve().parent / ".local" / "model"
ASSETS = {
    "config.json": (921, "e08b628c4d46c8601dda34ddb40a7857e5961870b80482382d420db6dfb6e00e"),
    "tokenizer.json": (17082854, "b2116c05e7305eea30394284760789681c5b3440dd4cd9a8c77539da68f9e8a6"),
    "model.onnx": (428127016, "79f8cda2b1230585a95ea0514a6f1bd21c5c986ba0529bb3261213a3e195fa6e"),
}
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


def fetch(dest, name, size, digest, open_url=urlopen):
    final = dest / name
    if intact(final, size, digest):
        return "already verified"
    failure = None
    for _ in range(3):
        tmp = None
        try:
            with NamedTemporaryFile(dir=dest, prefix=f".{name}.", suffix=".part", delete=False) as out:
                tmp = Path(out.name)
                with open_url(BASE + name, timeout=90) as response:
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
    for name, (size, digest) in ASSETS.items():
        print(f"{name}: {fetch(DEST, name, size, digest)}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as err:
        raise SystemExit(str(err)) from err
