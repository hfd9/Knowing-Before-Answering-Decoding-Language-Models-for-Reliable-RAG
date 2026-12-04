"""Check immutable source anchors and previous local-run integrity, read-only."""
import hashlib
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "runs/cpython-version-feasibility-20261204/source"
FILES = {
    "cpython-v3.10.12-functions.rst": (
        "2f13ba2ae8fe404fee26249eb297a4169d5be0b9545670e30622df32ee3b381a",
        ("It defaults to ``'r'``", "There is an additional mode character permitted, ``'U'``",
         ".. deprecated-removed:: 3.4 3.10\n\n      The ``'U'`` mode."),
    ),
    "cpython-v3.11.15-functions.rst": (
        "a8bdd9072162f8c254970832ab36b42fb503e71aaf11162cf6c567756a42d74b",
        ("It defaults to ``'r'``", ".. versionchanged:: 3.11\n      The ``'U'`` mode has been removed."),
    ),
}


def main():
    for name, (expected, anchors) in FILES.items():
        data = (SOURCE / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Source hash mismatch: {name}")
        text = data.decode("utf-8")
        for anchor in anchors:
            if text.count(anchor) != 1:
                raise ValueError(f"Anchor missing or non-unique in {name}: {anchor!r}")
        print(f"{name}: hash and {len(anchors)} anchors match")
    verifier = runpy.run_path(str(ROOT / "scripts/verify_cpython_four_call_dev.py"))
    verifier["main"]()
    print("These checks do not establish document meaning, completeness, or source authenticity.")


if __name__ == "__main__":
    main()
