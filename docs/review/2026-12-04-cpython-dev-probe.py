"""One fixed open() probe; mode is the sole varied input."""
import json
import sys
import warnings

mode = sys.argv[1]
if mode not in ("r", "rU"):
    raise SystemExit("unexpected mode")
warnings.simplefilter("default", DeprecationWarning)
try:
    with open(__file__, mode, encoding="utf-8") as source:
        source.read(1)
except Exception as exc:
    print(json.dumps({"mode": mode, "success": False, "exception": type(exc).__name__}))
else:
    print(json.dumps({"mode": mode, "success": True, "exception": None}))
