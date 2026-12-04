"""Run the preregistered four CPU probes once and preserve raw results."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/cpython-version-feasibility-20261204/four-calls"
PROBE = ROOT / "docs/review/2026-12-04-cpython-dev-probe.py"
PLAN = ROOT / "docs/review/2026-12-04-cpython-dev-four-calls.md"
INTERPRETERS = (
    ("3.10.12", "/usr/bin/python3.10", "a2f33a6e006989270f4340528eb61f8f97366e00a5d1b602ac8672ea44fc56ae"),
    ("3.11.15", "/large_disk/wf/miniconda3/envs/kba-rag/bin/python", "e76d07e7a8997834071860bd871e2926d553445a3ed0ee761096924642d3bed0"),
)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_new(path, data):
    with path.open("xb") as f:
        f.write(data)


def main():
    if len(sys.argv) != 1:
        raise SystemExit("This runner takes no arguments")
    for _, exe, expected in INTERPRETERS:
        if digest(exe) != expected:
            raise SystemExit(f"Interpreter hash mismatch: {exe}")
    OUT.mkdir(parents=False, exist_ok=False)
    start = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "probe_sha256": digest(PROBE), "plan_sha256": digest(PLAN),
        "runner_sha256": digest(__file__), "interpreters": INTERPRETERS,
    }
    write_new(OUT / "start.json", (json.dumps(start, indent=2) + "\n").encode())
    records = []
    for version, exe, _ in INTERPRETERS:
        for mode in ("r", "rU"):
            label = version + "-" + mode
            started = time.monotonic()
            try:
                run = subprocess.run([exe, "-I", "-B", str(PROBE), mode],
                                     capture_output=True, timeout=15, check=False)
                stdout, stderr, code = run.stdout, run.stderr, run.returncode
                timed_out = False
            except subprocess.TimeoutExpired as exc:
                stdout, stderr, code = exc.stdout or b"", exc.stderr or b"", None
                timed_out = True
            write_new(OUT / (label + ".stdout"), stdout)
            write_new(OUT / (label + ".stderr"), stderr)
            record = {"version": version, "mode": mode, "returncode": code,
                      "timed_out": timed_out, "seconds": time.monotonic() - started,
                      "stdout_sha256": hashlib.sha256(stdout).hexdigest(),
                      "stderr_sha256": hashlib.sha256(stderr).hexdigest()}
            records.append(record)
            write_new(OUT / (label + ".json"), (json.dumps(record, indent=2) + "\n").encode())
            if timed_out or code != 0:
                raise SystemExit(f"Incomplete probe {label}; preserve the partial directory")
    seal = {"records": records, "start_sha256": digest(OUT / "start.json"),
            "probe_sha256": digest(PROBE), "plan_sha256": digest(PLAN)}
    write_new(OUT / "seal.json", (json.dumps(seal, indent=2) + "\n").encode())
    print(json.dumps(seal, indent=2))


if __name__ == "__main__":
    main()
