"""Synthetic draft connecting attempt assessment to a safe response state."""
from scripts.answer_change_render_draft import render
from scripts.answer_change_structured_attempt import assess_attempt


def respond(task, generation_status, raw_output, descriptions):
    assessment = assess_attempt(task, generation_status, raw_output)
    result = {'assessment': assessment, 'response_status': None, 'response': None}
    if assessment['parse_status'] == 'not_attempted':
        result['response_status'] = 'generation_incomplete'
    elif assessment['parse_status'] == 'invalid':
        result['response_status'] = 'invalid_format'
    else:
        try:
            response = render(assessment['decision'], descriptions)
        except (TypeError, ValueError):
            result['response_status'] = 'render_failed'
        else:
            result['response'] = response
            result['response_status'] = ('unresolved' if assessment['decision']['decision'] == 'unknown'
                                         else 'rendered')
    return result
