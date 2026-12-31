"""Get the published CESM evaluation runs and plotting scripts by Git blob ID."""
from base64 import b64decode
from hashlib import sha1, sha256
import json
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com/repos/RenevanWesten/AMOC-Saddle-Node/git/blobs/"
SOURCES = {
    "data/qe_half.nc": ("6657ff93b895d94b3566880484145eccf120a0de", 17991),
    "sources/plot_half.py": ("853701ae0004195b43e803a71562b848e38800ce", 9149),
    "data/0600_RCP45.nc": ("84c9507426e58295c51e6c3842b8fd5e52418f4e", 15016),
    "data/0600_RCP85.nc": ("eec0f1dde30ad8798bcb3ecc28e304ec5ac60408", 15162),
    "data/1500_RCP45.nc": ("fdc99b651d3c9773667ab96f655f6eb5d0b64777", 15214),
    "data/1500_RCP85.nc": ("d7ad43cf12cf90185f20960b6e5fbf2daa0d6846", 15233),
    "sources/plot_rcp.py": ("d48ecfde5fc56e52006dd8d20ea42b782735523f", 4397),
}


def fetch():
    for name, (object_id, size) in SOURCES.items():
        path = ROOT / name
        if path.exists():
            payload = path.read_bytes()
        else:
            req = Request(API + object_id, headers={"User-Agent": "PC-9921-data-check"})
            with urlopen(req, timeout=45) as stream:
                result = json.load(stream)
            assert result["encoding"] == "base64"
            payload = b64decode(result["content"])
        assert len(payload) == size
        assert sha1(f"blob {size}\0".encode() + payload).hexdigest() == object_id
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_bytes(payload)
        print(name, len(payload), "SHA256", sha256(payload).hexdigest(), API+object_id)


if __name__ == "__main__":
    fetch()
