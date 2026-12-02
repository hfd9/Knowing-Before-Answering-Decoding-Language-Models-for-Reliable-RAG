"""Render mechanical point-date decisions; draft, no semantic verification."""


def render(decision, descriptions):
    """Descriptions are trusted caller-supplied narrow outcome descriptions.

    This renderer does not assess whether outputs or citations are supported.
    Only discrete single-day branches are accepted; it cannot infer date coverage.
    """
    if not isinstance(decision, dict) or not isinstance(descriptions, dict):
        raise ValueError('invalid decision or descriptions')
    kind = decision.get('decision')
    if kind == 'unknown':
        return '无法根据现有信息确定结论。'
    branches = decision.get('branches')
    if kind not in ('common', 'conditional') or not isinstance(branches, list) or not branches:
        raise ValueError('invalid decision')
    lines, answers, seen = [], set(), set()
    for branch in branches:
        if not isinstance(branch, dict):
            raise ValueError('invalid branch')
        day, end, answer, evidence = (branch.get(k) for k in ('start', 'end', 'answer', 'evidence'))
        if (not isinstance(day, str) or day != end or day in seen or
                not isinstance(answer, str) or answer not in descriptions or
                not isinstance(descriptions[answer], str) or not descriptions[answer].strip() or
                not isinstance(evidence, list) or not evidence or
                any(not isinstance(e, str) or not e.strip() for e in evidence)):
            raise ValueError('invalid point branch')
        seen.add(day)
        answers.add(answer)
        lines.append(f"若日期为 {day}：{descriptions[answer]}（证据：{', '.join(evidence)}）")
    if (kind == 'common') != (len(answers) == 1):
        raise ValueError('decision and branches disagree')
    return '\n'.join(lines)
