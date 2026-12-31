"""Download immutable public Git blobs, or verify already-present inputs."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

PROJECT = Path(__file__).resolve().parents[1]
MANIFEST = PROJECT / "src/data-manifest.json"


def check(raw, item):
    sha1 = hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    sha256 = hashlib.sha256(raw).hexdigest()
    if len(raw) != item["size"] or sha1 != item["git_blob_sha1"] or sha256 != item["sha256"]:
        raise ValueError("Input digest/size mismatch: " + item["destination"])
    return sha256


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=PROJECT,
                        help="Target directory; defaults to this checkout")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    items = json.loads(MANIFEST.read_text())["items"]
    for item in items:
        target = args.root/item["destination"]
        if target.exists():
            raw = target.read_bytes()
        elif args.verify_only:
            raise FileNotFoundError(target)
        else:
            url = ("https://api.github.com/repos/"+item["repository"]+
                   "/git/blobs/"+item["git_blob_sha1"])
            with urlopen(Request(url,headers={"User-Agent":"PC-9921-reproducibility"}),timeout=60) as f:
                content = json.load(f)
            if content.get("encoding") != "base64":
                raise ValueError("Unexpected GitHub blob encoding")
            raw = base64.b64decode(content["content"])
        digest = check(raw,item)
        if not target.exists():
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(raw)
        print("PASS",item["destination"],"bytes",len(raw),"sha256",digest,
              "git-blob",item["git_blob_sha1"])
    print("PASS",len(items),"pinned public inputs; no existing input overwritten")


if __name__ == "__main__":
    main()
