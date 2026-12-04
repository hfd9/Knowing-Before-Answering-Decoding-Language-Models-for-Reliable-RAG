"""Read-only integrity check of the four-call CPU development record."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/cpython-version-feasibility-20261204/four-calls"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    seal = json.loads((OUT / "seal.json").read_text())
    start = json.loads((OUT / "start.json").read_text())
    require(digest(OUT / "start.json") == seal["start_sha256"], "start hash")
    for key, path in (("probe_sha256", ROOT / "docs/review/2026-12-04-cpython-dev-probe.py"),
                      ("plan_sha256", ROOT / "docs/review/2026-12-04-cpython-dev-four-calls.md")):
        require(digest(path) == seal[key] == start[key], key)
    require(digest(ROOT / "scripts/cpython_four_call_dev.py") == start["runner_sha256"], "runner hash")
    records = seal["records"]
    require(len(records) == 4 and {(r["version"], r["mode"]) for r in records} ==
            {(v, m) for v in ("3.10.12", "3.11.15") for m in ("r", "rU")}, "four cases")
    for record in records:
        label = record["version"] + "-" + record["mode"]
        require(json.loads((OUT / (label + ".json")).read_text()) == record, label + " record")
        for stream in ("stdout", "stderr"):
            require(digest(OUT / (label + "." + stream)) == record[stream + "_sha256"], label + " " + stream)
        output = json.loads((OUT / (label + ".stdout")).read_text())
        require(output.get("mode") == record["mode"] and type(output.get("success")) is bool,
                label + " output")
        require(record["returncode"] == 0 and not record["timed_out"], label + " process")
        print(json.dumps({"version": record["version"], **output}, ensure_ascii=False))
    print("Integrity checks passed; this does not establish provenance or semantic correctness.")


if __name__ == "__main__":
    main()
