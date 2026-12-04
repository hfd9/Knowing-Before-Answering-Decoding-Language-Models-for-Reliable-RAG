"""Observe only whether setting a newly constructed executor returns."""
import asyncio
import concurrent.futures
import json
import sys
import warnings

kind = sys.argv[1]
if kind not in ("thread", "process"):
    raise SystemExit("unexpected executor kind")
warnings.simplefilter("default", DeprecationWarning)
loop = None
executor = None
try:
    loop = asyncio.new_event_loop()
    cls = (concurrent.futures.ThreadPoolExecutor if kind == "thread"
           else concurrent.futures.ProcessPoolExecutor)
    executor = cls(max_workers=1)
except Exception as exc:
    print(json.dumps({"kind": kind, "status": "setup_error", "exception": type(exc).__name__}))
else:
    try:
        loop.set_default_executor(executor)
    except Exception as exc:
        print(json.dumps({"kind": kind, "status": "set_error", "exception": type(exc).__name__}))
    else:
        print(json.dumps({"kind": kind, "status": "set_ok", "exception": None}))
finally:
    if loop is not None:
        loop.close()
    if executor is not None:
        executor.shutdown(wait=True)
