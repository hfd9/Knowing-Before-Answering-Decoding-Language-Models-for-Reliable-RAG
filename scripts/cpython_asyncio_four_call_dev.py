"""Run four preregistered CPU probes once, preserving each raw result."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/cpython-asyncio-feasibility-20261204/four-calls"
PROBE = ROOT / "docs/review/2026-12-04-asyncio-probe.py"
PLAN = ROOT / "docs/review/2026-12-04-asyncio-four-calls.md"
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
        raise SystemExit("no arguments expected")
    for _, exe, expected in INTERPRETERS:
        if digest(exe) != expected:
            raise SystemExit(f"interpreter mismatch: {exe}")
    OUT.mkdir(parents=False, exist_ok=False)
    start = {"utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
             "probe_sha256": digest(PROBE), "plan_sha256": digest(PLAN),
             "runner_sha256": digest(__file__), "interpreters": INTERPRETERS}
    write_new(OUT / "start.json", (json.dumps(start, indent=2) + "\n").encode())
    records = []
    for version, exe, _ in INTERPRETERS:
        for kind in ("thread", "process"):
            label = version + "-" + kind
            started = time.monotonic()
            try:
                proc = subprocess.run([exe, "-I", "-B", str(PROBE), kind],
                                      capture_output=True, timeout=15, check=False)
                stdout, stderr, code, timed_out = proc.stdout, proc.stderr, proc.returncode, False
            except subprocess.TimeoutExpired as exc:
                stdout, stderr, code, timed_out = exc.stdout or b"", exc.stderr or b"", None, True
            write_new(OUT / (label + ".stdout"), stdout)
            write_new(OUT / (label + ".stderr"), stderr)
            record = {"version": version, "kind": kind, "returncode": code,
                      "timed_out": timed_out, "seconds": time.monotonic() - started,
                      "stdout_sha256": hashlib.sha256(stdout).hexdigest(),
                      "stderr_sha256": hashlib.sha256(stderr).hexdigest()}
            write_new(OUT / (label + ".json"), (json.dumps(record, indent=2) + "\n").encode())
            records.append(record)
            if timed_out or code != 0:
                raise SystemExit(f"incomplete {label}; preserve the directory")
            try:
                output = json.loads(stdout)
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise SystemExit(f"invalid output {label}: {exc}") from exc
            if output.get("kind") != kind or output.get("status") not in ("set_ok", "set_error"):
                raise SystemExit(f"setup failed or invalid output for {label}; preserve the directory")
    seal = {"records": records, "start_sha256": digest(OUT / "start.json"),
            "probe_sha256": digest(PROBE), "plan_sha256": digest(PLAN)}
    write_new(OUT / "seal.json", (json.dumps(seal, indent=2) + "\n").encode())
    print(json.dumps(seal, indent=2))


if __name__ == "__main__":
    main()
