"""Unfrozen synthetic prompt construction; no model runner or data selection."""
import json

SYSTEM = ("Use only the supplied task materials. Do not invent facts or evidence. "
          "Cite evidence IDs. If evidence is insufficient, say so.")
ROUTES = {
    "direct": ("Answer the question using the supplied materials. If the date is missing "
               "and the answer depends on it, give complete date-conditional conclusions "
               "or explicitly ask for the event date. Cite support."),
    "by_version": ("First state the conclusion and supporting evidence separately for each "
                   "version. Then compare the conclusions and answer the question. "
                   "If a version is unclear, say so. Cite support."),
    "structured": ("For every listed version, evaluate the case and return only one JSON object "
                   "with a versions array. Each array item must contain exactly id, status, answer, "
                   "and evidence. Use status known, unknown, or conflict. For known, answer must "
                   "be one of the listed outcome codes and evidence must be a nonempty array of "
                   "supporting evidence IDs for that version. For unknown or conflict, answer must "
                   "be null; evidence is an array. Include every version once. Do not guess."),
}


def build_messages(public_task, route):
    """All routes see the exact same JSON public task, including outcome codes.

    Caller is responsible for curating a task that contains no hidden reference,
    labels, other case, or unsupported metadata; this draft cannot certify that.
    """
    if route not in ROUTES or not isinstance(public_task, dict):
        raise ValueError("invalid route or public task")
    common = json.dumps(public_task, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": "Task materials:\n" + common + "\n\n" + ROUTES[route]}]
