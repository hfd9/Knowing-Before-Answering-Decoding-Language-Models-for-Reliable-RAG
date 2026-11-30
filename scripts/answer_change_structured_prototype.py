"""Unfrozen structured-output interface for synthetic development only.

Trusted task metadata and allowed outcomes are supplied independently of model
output. This is a mechanical validation layer, not semantic evidence validation.
"""
import json

from scripts.answer_change_merge_prototype import merge, merge_points


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def parse_and_merge(raw, task):
    """Parse one exact JSON object and merge against trusted version metadata.

    task contains window, versions (id, start, end, available_evidence),
    outcomes (predefined distinct codes), and optional event_date. No missing,
    extra or duplicate versions or fields are silently repaired.
    """
    try:
        outcomes = task["outcomes"]
        if (not isinstance(outcomes, list) or not outcomes or
                any(not isinstance(x, str) or not x.strip() for x in outcomes) or
                len(set(outcomes)) != len(outcomes)):
            raise ValueError("invalid predefined outcomes")
        metadata = task["versions"]
        if not isinstance(metadata, list) or not metadata:
            raise ValueError("invalid version metadata")
        ids = [v["id"] for v in metadata]
        if any(not isinstance(x, str) or not x.strip() for x in ids) or len(set(ids)) != len(ids):
            raise ValueError("duplicate or invalid metadata version")
        data = json.loads(raw, object_pairs_hook=_unique_object,
                          parse_constant=lambda x: (_ for _ in ()).throw(ValueError("invalid JSON constant")))
        if not isinstance(data, dict) or set(data) != {"versions"} or not isinstance(data["versions"], list):
            raise ValueError("expected versions object")
        responses = {}
        for row in data["versions"]:
            if not isinstance(row, dict) or set(row) != {"id", "status", "answer", "evidence"}:
                raise ValueError("invalid version output fields")
            vid = row["id"]
            if not isinstance(vid, str) or vid not in ids or vid in responses:
                raise ValueError("unknown or duplicate output version")
            if row["status"] not in ("known", "unknown", "conflict"):
                raise ValueError("invalid output status")
            if row["status"] == "known":
                if not isinstance(row["answer"], str) or row["answer"] not in outcomes:
                    raise ValueError("answer outside predefined outcomes")
            elif row["answer"] is not None:
                raise ValueError("unresolved answer must be null")
            responses[vid] = row
        if set(responses) != set(ids):
            raise ValueError("missing version")
        versions = [{**v, "status": responses[v["id"]]["status"],
                     "answer": responses[v["id"]]["answer"],
                     "evidence": responses[v["id"]]["evidence"]} for v in metadata]
        if ("window" in task) == ("possible_dates" in task):
            raise ValueError("supply exactly one date domain")
        if "possible_dates" in task:
            return merge_points(task["possible_dates"], versions, task.get("event_date"))
        return merge(task["window"], versions, task.get("event_date"))
    except (KeyError, TypeError, json.JSONDecodeError) as exc:
        raise ValueError("malformed structured output or task") from exc
