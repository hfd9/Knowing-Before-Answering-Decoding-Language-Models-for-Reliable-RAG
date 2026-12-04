"""Verify preserved asyncio evidence and four CPU results without rerunning."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "runs/cpython-asyncio-feasibility-20261204"
OUT = BASE / "four-calls"
SOURCES = {
    "asyncio-doc-3.10.12.rst": "4bfa317d1156852d8613b8841207bb376f64fc39a605932756b24699c2499e8f",
    "asyncio-doc-3.11.15.rst": "b5b59ce3fd09cced663a628eeaf6e28ec8723ac4d9cf37fa2be7df5655fc62b4",
    "base-events-3.10.12.py": "c6eae278db516bb7330204f7117ba4f80f200879c53d04a5e1e9c1131413c4f7",
    "base-events-3.11.15.py": "cc9ac9cf0cea307701991c275fda4d972228f6d174451ffa116800fb0fb856ca",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, description):
    if not condition:
        raise ValueError(description)


def main():
    for name, expected in SOURCES.items():
        require(digest(BASE / "source" / name) == expected, name)
    seal = json.loads((OUT / "seal.json").read_text())
    start = json.loads((OUT / "start.json").read_text())
    require(digest(OUT / "start.json") == seal["start_sha256"], "start hash")
    for key, path in (("probe_sha256", ROOT / "docs/review/2026-12-04-asyncio-probe.py"),
                      ("plan_sha256", ROOT / "docs/review/2026-12-04-asyncio-four-calls.md")):
        require(digest(path) == seal[key] == start[key], key)
    require(digest(ROOT / "scripts/cpython_asyncio_four_call_dev.py") == start["runner_sha256"], "runner hash")
    records = seal["records"]
    require(len(records) == 4 and {(r["version"], r["kind"]) for r in records} ==
            {(v, k) for v in ("3.10.12", "3.11.15") for k in ("thread", "process")}, "four cases")
    for r in records:
        label = r["version"] + "-" + r["kind"]
        require(json.loads((OUT / (label + ".json")).read_text()) == r, label + " record")
        for stream in ("stdout", "stderr"):
            require(digest(OUT / (label + "." + stream)) == r[stream + "_sha256"], label + " " + stream)
        result = json.loads((OUT / (label + ".stdout")).read_text())
        require(r["returncode"] == 0 and not r["timed_out"] and result.get("kind") == r["kind"]
                and result.get("status") in ("set_ok", "set_error"), label + " result")
        print(json.dumps({"version": r["version"], **result}, ensure_ascii=False))
    print("Source and run hashes match; no source authenticity or semantic correctness is certified.")


if __name__ == "__main__":
    main()
