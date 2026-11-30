"""Read-only migration inventory for the current six-call development package.

Does not read sealed datasets, start CUDA, create files, or contact the network.
Model hashes are optional because the weight files are large.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PACK = Path('docs/review/2026-11-30-three-route-interface-v1')
RUN = Path('runs/answer-change-three-route-interface-v1')
INTAKE = Path('runs/answer-change-irs-review-intake-v1')
SNAPSHOTS = {
    'runs/answer-change-irs-source-snapshot-v1/irs-2024.html': '9d8d80d152b5846c280ef1f41111fdb79ca5332cad7cfc5a7a436cfdc7c8f148',
    'runs/answer-change-irs-source-snapshot-v1/irs-2025.html': '44a2e2df8e111d470e306b30c21b2e056ab49bc48f8c6e497cfe70783ba992d3',
    'runs/answer-change-irs-source-snapshot-v1/manifest.json': 'bdcf415125b93cdf27a1d0cea97533cf25f460fb89d19993c79fb87e3d1e08d6',
    'runs/answer-change-sec-source-snapshot-v1/sec-2016.html': 'f199943b4cf546dbe6458acbad992138cc435497bac6f51cd66171f5877490a9',
    'runs/answer-change-sec-source-snapshot-v1/sec-2021.html': 'bf6d11f32ab8d6bb904206d85ecbc7543dde28e20dc39ba45105a0c4e880ab19',
    'runs/answer-change-sec-source-snapshot-v1/manifest.json': 'c3288d4927ea2af3b9b7088f77cedaebd711ddbb40ca299fbe9c2852b7d36f88',
}


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def check_files(root, expected):
    results = {}
    for name, digest in expected.items():
        # Manifests are expected to contain ordinary relative file names only.
        name_path = Path(name)
        if name_path.is_absolute() or '..' in name_path.parts:
            raise ValueError('unsafe manifest path')
        path = root / name_path
        results[name] = 'missing' if not path.is_file() else 'match' if sha(path) == digest else 'mismatch'
    return results


def inspect(root, model_dir=None):
    manifest = json.loads((root / PACK / 'manifest.json').read_text())
    plan = json.loads((root / PACK / 'plan.json').read_text())
    encoded = (json.dumps(plan, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode()
    versions = {}
    for name, expected in manifest['versions'].items():
        try:
            actual = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            actual = None
        versions[name] = {'expected': expected, 'actual': actual, 'match': actual == expected}
    model = {'expected_path': manifest['model'], 'checked_path': None,
             'path_matches_runner': False, 'files': 'not_checked'}
    if model_dir is not None:
        model_path = Path(model_dir).absolute()
        model['checked_path'] = str(model_path)
        # The runner compares its literal path, but a symlink at that literal
        # path is usable. Do not resolve symlinks when evaluating the argument.
        model['path_matches_runner'] = str(model_path) == manifest['model']
        model['files'] = check_files(model_path, manifest['model_sha256'])
    return {'python': sys.version.split()[0], 'dependencies': versions,
            'plan_hash_matches': hashlib.sha256(encoded).hexdigest() == manifest['plan_sha256'],
            'package_sources': check_files(root, manifest['sources_sha256']),
            'model': model, 'source_snapshots': check_files(root, SNAPSHOTS),
            'run_directory_exists': (root / RUN).exists(),
            'irs_review_intake_exists': (root / INTAKE).exists(),
            'gpu_checked': False,
            'note': 'File matches do not establish source authenticity, semantic correctness or review independence.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-dir', help='optional model path to hash; may take several minutes')
    args = parser.parse_args()
    print(json.dumps(inspect(ROOT, args.model_dir), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
