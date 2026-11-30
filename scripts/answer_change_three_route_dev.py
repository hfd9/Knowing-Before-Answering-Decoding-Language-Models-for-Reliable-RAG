"""Six-call exposed IRS interface check. User alone runs collect on GPU."""
import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import time

from scripts import answer_change_7b_development as base
from scripts.answer_change_three_routes_draft import ROUTES, build_messages
from scripts.answer_change_structured_attempt import assess_attempt

ROOT = base.ROOT
SOURCE = ROOT / 'docs/review/2026-11-26-new-rule-materials-v1/public.json'
PACK = ROOT / 'docs/review/2026-11-30-three-route-interface-v1'
RUN = ROOT / 'runs/answer-change-three-route-interface-v1'
IDS = ('eitc_investment/same/missing', 'eitc_investment/different/missing')
LIMIT = 768
FILES = [Path(__file__), Path(base.__file__), ROOT / 'scripts/answer_change_three_routes_draft.py',
         ROOT / 'scripts/answer_change_structured_attempt.py', ROOT / 'scripts/answer_change_structured_prototype.py',
         ROOT / 'scripts/answer_change_merge_prototype.py', SOURCE]


def load(path):
    return json.loads(path.read_text())


def build_plan(public):
    cases = {c['id']: c for c in public['cases']}
    base.require(all(i in cases for i in IDS), 'missing development case')
    plan = []
    for case_id in IDS:
        c = cases[case_id]
        base.require(len(c['evidence']) == 2 and [e['id'] for e in c['evidence']] == ['E1', 'E2'], 'unexpected evidence')
        # No internal case/category IDs, reference labels, other case or target answers.
        public_task = {'question': c['question'], 'case_facts': c['facts_and_date_status'],
                       'possible_event_dates': [c['old_date'], c['new_date']],
                       'version_metadata': c['metadata'],
                       'versions': [{'id': e['id'], 'date': d, 'evidence_id': e['id']}
                                    for e, d in zip(c['evidence'], (c['old_date'], c['new_date']))],
                       'evidence': [{'id': e['id'], 'official_source_excerpt': e['excerpt']} for e in c['evidence']],
                       'outcome_codes': {'yes': 'The limitation alone disallows the credit.',
                                         'no': 'The limitation alone does not disallow the credit.'}}
        task = {'possible_dates': [c['old_date'], c['new_date']], 'outcomes': ['yes', 'no'],
                'versions': [{'id': e['id'], 'date': d, 'available_evidence': [e['id']]}
                             for e, d in zip(c['evidence'], (c['old_date'], c['new_date']))]}
        # Version IDs E1/E2 align with the public evidence and metadata.
        for route in ROUTES:
            plan.append({'id': case_id + '/' + route, 'route': route, 'task': task,
                         'messages': build_messages(public_task, route)})
    base.require(len(plan) == 6, 'unexpected call count')
    return plan


def check_model():
    from importlib.metadata import version
    old = load(base.PACK / 'manifest.json')
    base.require({n: base.sha(base.MODEL / n) for n in base.model_files()} == old['model_sha256'], 'model differs from previous manifest')
    versions = {n: version(n) for n in old['versions']}
    base.require(versions == old['versions'], 'dependencies differ from previous manifest')
    return old, versions


def prepare():
    old, versions = check_model()
    tokenizer = base.load_tokenizer()
    plan = build_plan(load(SOURCE))
    lengths = {item['id']: len(base.render(tokenizer, item['messages'])[1]) for item in plan}
    base.require(max(lengths.values()) + LIMIT <= old['context'], 'context exceeded')
    manifest = {'purpose': 'exposed_author_informed_interface_development', 'operator': 'user',
                'model': str(base.MODEL), 'model_sha256': old['model_sha256'], 'versions': versions,
                'context': old['context'], 'limit': LIMIT, 'input_tokens': lengths,
                'sources_sha256': {str(p.relative_to(ROOT)): base.sha(p) for p in FILES},
                'plan_sha256': hashlib.sha256(base.encode(plan)).hexdigest(),
                'independent_legal_review': False, 'gpu_inference_performed': False}
    PACK.mkdir(parents=True, exist_ok=True)
    base.write_new(PACK / 'plan.json', plan)
    base.write_new(PACK / 'manifest.json', manifest)
    print(json.dumps({'calls': len(plan), 'input_tokens': lengths, 'status': 'prepared_not_started'}))


def check():
    manifest, plan = load(PACK / 'manifest.json'), load(PACK / 'plan.json')
    old, versions = check_model()
    base.require(manifest['sources_sha256'] == {str(p.relative_to(ROOT)): base.sha(p) for p in FILES}, 'source changed')
    base.require(plan == build_plan(load(SOURCE)) and manifest['plan_sha256'] == hashlib.sha256(base.encode(plan)).hexdigest(), 'plan changed')
    base.require(manifest['model_sha256'] == old['model_sha256'] and manifest['versions'] == versions and
                 manifest['model'] == str(base.MODEL) and manifest['limit'] == LIMIT and
                 manifest['context'] == old['context'] and manifest['operator'] == 'user', 'manifest changed')
    tokenizer = base.load_tokenizer()
    lengths = {item['id']: len(base.render(tokenizer, item['messages'])[1]) for item in plan}
    base.require(lengths == manifest['input_tokens'] and max(lengths.values()) + LIMIT <= manifest['context'], 'token lengths differ')
    return manifest, plan, tokenizer


def collect():
    import torch
    from transformers import AutoModelForCausalLM, GenerationConfig
    base.require(os.environ.get('ANSWER_CHANGE_USER_EXECUTED') == '1', 'user execution flag required')
    manifest, plan, tokenizer = check()
    base.require(not RUN.exists(), 'run exists; preserve it')
    base.require(torch.cuda.is_available() and torch.cuda.device_count() == 1 and torch.cuda.is_bf16_supported(), 'one bf16 CUDA device required')
    free, total = torch.cuda.mem_get_info(0)
    base.require(free >= 18 * 1024**3, 'less than 18 GiB free GPU memory')
    RUN.mkdir(parents=True, mode=0o700)
    base.write_new(RUN / 'start.json', {'manifest_sha256': base.sha(PACK / 'manifest.json'),
        'started_utc': datetime.now(timezone.utc).isoformat(), 'device_name': torch.cuda.get_device_name(0),
        'free_bytes': free, 'total_bytes': total})
    model = AutoModelForCausalLM.from_pretrained(str(base.MODEL), local_files_only=True,
        dtype=torch.bfloat16, device_map={'': 0}, attn_implementation='sdpa').eval()
    eos = model.generation_config.eos_token_id
    eos = eos if isinstance(eos, list) else [eos]
    base.require(eos == load(base.MODEL / 'generation_config.json')['eos_token_id'] and all(type(x) is int for x in eos), 'EOS mismatch')
    config = GenerationConfig(max_new_tokens=LIMIT, do_sample=False, num_beams=1, use_cache=True,
        eos_token_id=eos, pad_token_id=tokenizer.pad_token_id, bos_token_id=model.generation_config.bos_token_id)
    for i, task in enumerate(plan):
        text, ids = base.render(tokenizer, task['messages'])
        base.write_new(RUN / f'{i:02d}.attempt.json', {'task': task, 'rendered_prompt': text, 'input_token_ids': ids})
        start = time.monotonic()
        x = torch.tensor([ids], dtype=torch.long, device='cuda:0')
        with torch.inference_mode():
            y = model.generate(input_ids=x, attention_mask=torch.ones_like(x), generation_config=config)
        base.require(y[0, :len(ids)].tolist() == ids, 'generation prefix mismatch')
        tokens = y[0, len(ids):].tolist()
        output = tokenizer.decode(tokens, skip_special_tokens=True)
        status = 'empty' if not output.strip() else 'complete' if tokens and tokens[-1] in eos else 'truncated' if len(tokens) == LIMIT else 'unexpected_stop'
        base.write_new(RUN / f'{i:02d}.record.json', {'id': task['id'], 'output': output,
            'generated_token_ids': tokens, 'eos_token_ids': eos, 'status': status, 'seconds': time.monotonic() - start})
        print(i, task['id'], status, len(tokens), flush=True)
        base.require(status == 'complete', 'non-complete output; stop and preserve run')
    base.write_new(RUN / 'seal.json', {p.name: base.sha(p) for p in sorted(RUN.iterdir())})
    print('Run sealed; ask assistant to verify before interpretation.')


def verify():
    _, plan, tokenizer = check()
    seal = load(RUN / 'seal.json')
    base.require(set(seal) | {'seal.json'} == {p.name for p in RUN.iterdir()}, 'file set differs')
    base.require(all(base.sha(RUN / name) == digest for name, digest in seal.items()), 'seal mismatch')
    base.require(load(RUN / 'start.json')['manifest_sha256'] == base.sha(PACK / 'manifest.json'), 'manifest mismatch')
    eos = load(base.MODEL / 'generation_config.json')['eos_token_id']
    parsed = []
    for i, task in enumerate(plan):
        attempt, row = load(RUN / f'{i:02d}.attempt.json'), load(RUN / f'{i:02d}.record.json')
        text, ids = base.render(tokenizer, task['messages'])
        base.require(attempt == {'task': task, 'rendered_prompt': text, 'input_token_ids': ids}, 'attempt mismatch')
        tokens = row['generated_token_ids']
        base.require(row['id'] == task['id'] and row['eos_token_ids'] == eos and 0 < len(tokens) <= LIMIT and
                     tokens[-1] in eos and not any(t in eos for t in tokens[:-1]), 'token or EOS mismatch')
        base.require(row['output'] == tokenizer.decode(tokens, skip_special_tokens=True) and row['status'] == 'complete' and row['output'].strip(), 'output mismatch')
        if task['route'] == 'structured':
            parsed.append({'id': task['id'], 'assessment': assess_attempt(task['task'], row['status'], row['output'])})
    print(json.dumps({'verified': True, 'records': len(plan), 'structured': parsed}, ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('prepare', 'check', 'collect', 'verify'))
    args = parser.parse_args()
    {'prepare': prepare, 'check': lambda: (check(), print('Prepared inputs verified.')),
     'collect': collect, 'verify': verify}[args.stage]()
