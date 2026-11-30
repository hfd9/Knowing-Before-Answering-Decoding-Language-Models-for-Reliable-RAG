"""Development-only merger of supplied structured claims; no semantic verification."""

from datetime import date, timedelta


def _date(value):
    if not isinstance(value, str):
        raise ValueError("date must be an ISO date string")
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("date must use YYYY-MM-DD")
    return parsed


def merge(window, versions, event_date=None):
    """Merge a complete inclusive date partition and per-version structured results.

    Evidence IDs and canonical answers are supplied by the caller. Membership and
    literal equality are mechanical checks, not evidence entailment or equivalence.
    Malformed input raises ValueError; unresolved claims return unknown.
    """
    try:
        start, end = _date(window["start"]), _date(window["end"])
        if start > end or not isinstance(versions, list) or not versions:
            raise ValueError("invalid window or empty versions")
        entries = []
        seen = set()
        for v in versions:
            vid = v["id"]
            if not isinstance(vid, str) or not vid.strip() or vid in seen:
                raise ValueError("invalid or duplicate version ID")
            seen.add(vid)
            a, b = _date(v["start"]), _date(v["end"])
            if a > b or a < start or b > end:
                raise ValueError("version outside window or reversed")
            available, cited = v["available_evidence"], v["evidence"]
            for ids in (available, cited):
                if not isinstance(ids, list) or any(not isinstance(x, str) or not x.strip() for x in ids) or len(set(ids)) != len(ids):
                    raise ValueError("invalid evidence IDs")
            if not set(cited).issubset(available):
                raise ValueError("citation not available for version")
            if v["status"] not in ("known", "unknown", "conflict"):
                raise ValueError("invalid status")
            answer = v.get("answer")
            if v["status"] == "known" and (not isinstance(answer, str) or not answer.strip() or not cited):
                raise ValueError("known requires an answer and evidence")
            if v["status"] != "known" and answer is not None:
                raise ValueError("unresolved version cannot have an answer")
            entries.append((a, b, v))
        entries.sort(key=lambda x: x[0])
        if entries[0][0] != start or entries[-1][1] != end:
            raise ValueError("incomplete window")
        for left, right in zip(entries, entries[1:]):
            if left[1] == date.max or left[1] + timedelta(days=1) != right[0]:
                raise ValueError("gap or overlap")
        if event_date is not None:
            selected_date = _date(event_date)
            if not start <= selected_date <= end:
                return {"decision": "unknown", "reason": "date_outside_window"}
            entries = [entry for entry in entries if entry[0] <= selected_date <= entry[1]]
        if any(v["status"] != "known" for _, _, v in entries):
            return {"decision": "unknown", "reason": "unresolved_version"}
        branches = [{"version": v["id"], "start": a.isoformat(), "end": b.isoformat(),
                     "answer": v["answer"], "evidence": v["evidence"]} for a, b, v in entries]
        answers = {branch["answer"] for branch in branches}
        return {"decision": "common" if len(answers) == 1 else "conditional", "branches": branches}
    except (KeyError, TypeError, OverflowError) as exc:
        raise ValueError("malformed input") from exc


def merge_points(possible_dates, versions, event_date=None):
    """Merge explicitly enumerated dates, without asserting intervening coverage."""
    try:
        if not isinstance(possible_dates, list) or not possible_dates:
            raise ValueError("empty possible dates")
        dates = [_date(x) for x in possible_dates]
        if len(set(dates)) != len(dates):
            raise ValueError("duplicate possible dates")
        if not isinstance(versions, list) or len(versions) != len(dates):
            raise ValueError("one version per possible date required")
        by_date = {}
        seen = set()
        for v in versions:
            day = _date(v["date"])
            vid = v["id"]
            if day not in dates or day in by_date or not isinstance(vid, str) or not vid.strip() or vid in seen:
                raise ValueError("invalid date or version ID")
            seen.add(vid)
            # Reuse the interval validator on exactly one day, without filling gaps.
            single = dict(v, start=v["date"], end=v["date"])
            by_date[day] = merge({"start": v["date"], "end": v["date"]}, [single])
        if event_date is not None:
            day = _date(event_date)
            if day not in by_date:
                return {"decision": "unknown", "reason": "date_outside_possible_dates"}
            dates = [day]
        if any(by_date[d]["decision"] == "unknown" for d in dates):
            return {"decision": "unknown", "reason": "unresolved_version"}
        branches = [by_date[d]["branches"][0] for d in sorted(dates)]
        return {"decision": "common" if len({b["answer"] for b in branches}) == 1 else "conditional",
                "branches": branches}
    except (KeyError, TypeError) as exc:
        raise ValueError("malformed point input") from exc
