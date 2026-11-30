"""Keep generation failures distinct from structured merge decisions."""
from scripts.answer_change_structured_prototype import parse_and_merge


def assess_attempt(task, generation_status, raw_output):
    """Return the supplied raw output and a mechanical, non-semantic assessment.

    Only a complete generation is parsed. Failed, truncated, empty, unexpected
    stop and not-run attempts cannot become a decision, even with parseable text.
    """
    allowed = {"complete", "truncated", "failed", "empty", "unexpected_stop", "not_run"}
    if generation_status not in allowed:
        raise ValueError("invalid generation status")
    if generation_status == "not_run":
        if raw_output is not None:
            raise ValueError("not_run cannot have an output")
    elif not isinstance(raw_output, str):
        raise ValueError("attempt requires raw output text")
    result = {"generation_status": generation_status, "raw_output": raw_output,
              "parse_status": "not_attempted", "decision": None, "parse_error": None}
    if generation_status != "complete":
        return result
    try:
        result["decision"] = parse_and_merge(raw_output, task)
        result["parse_status"] = "valid"
    except ValueError as exc:
        result["parse_status"] = "invalid"
        result["parse_error"] = str(exc)
    return result
