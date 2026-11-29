#!/usr/bin/env python3
"""Offline packaging checks; no scientific accuracy assertions."""
import argparse
import gzip
import hashlib
import importlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile

SHARE = Path('/opt/clair3/share')


def run(args, cwd=None):
    result = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    if result.returncode:
        print('FAILED:', repr(args), 'exit=', result.returncode, file=sys.stderr)
        print(result.stdout[-16000:], file=sys.stderr)
        raise SystemExit(result.returncode if result.returncode > 0 else 1)
    return result.stdout


def digest(path):
    with open(path, 'rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def buildtime():
    assert run(['run_clair3.sh', '-v']).strip() == 'Clair3 v2.0.6'
    help_text = run(['run_clair3.sh', '--help'])
    for flag in ['--bam_fn', '--model_path', '--enable_dwell_time']:
        assert flag in help_text, flag
    for name in ['python3', 'pypy3', 'samtools', 'whatshap', 'longphase',
                 'parallel', 'pigz', 'bgzip', 'tabix', 'zstd', 'bash', 'awk',
                 'sed', 'sort', 'readlink', 'gzip', 'cut', 'tee', 'seq']:
        assert shutil.which(name), name
    # Import/link checks only: model inference and pipelines are runtime tests.
    for name in ['torch', 'numpy', 'h5py', 'hdf5plugin', 'numexpr', 'tqdm', 'cffi', 'torchmetrics']:
        importlib.import_module(name)
    sys.path.insert(0, '/opt/bin')
    importlib.import_module('libclair3')
    assert 'Python 3.11' in run(['pypy3', '--version'])
    # Upstream LongPhase is static; ldd's nonzero status is not a missing-library error.
    assert run(['longphase', '--version']).splitlines()[0].strip() == 'Version: 1.7.3'
    for path in ['/opt/bin/libclair3.so', '/opt/bin/preprocess/realign/realigner',
                 '/opt/bin/preprocess/realign/debruijn_graph', shutil.which('samtools')]:
        text = run(['ldd', path])
        assert 'not found' not in text, (path, text)
    print('clair3-2.0.6-buildtime-ok')


def inventory():
    models = {}
    for directory in sorted(Path('/opt/models').iterdir()):
        assert directory.is_dir() and not directory.is_symlink(), directory
        files = {}
        for path in sorted(directory.iterdir()):
            assert path.is_file() and not path.is_symlink(), path
            files[path.name] = {'sha256': digest(path), 'bytes': path.stat().st_size}
        assert set(files) == {'pileup.pt', 'full_alignment.pt'}, directory
        models[directory.name] = files
    record = {'schema': 'taffish.clair3.bundled-models.v1',
              'upstream_image_digest': 'sha256:90b598bf94858948e3de4f51b1cafdf389f18e8e0e14a8fd871c49823749f2d0',
              'resource_identity': 'official-cpu-image-snapshot', 'models': models}
    (SHARE / 'models.json').write_text(json.dumps(record, indent=2, sort_keys=True) + '\n')
    from importlib.metadata import distributions
    packages = sorted((d.metadata['Name'], d.version) for d in distributions())
    (SHARE / 'python-packages.json').write_text(json.dumps(packages, indent=2) + '\n')
    print('recorded', len(models), 'bundled model directories')


def models():
    record = json.loads((SHARE / 'models.json').read_text())
    assert set(p.name for p in Path('/opt/models').iterdir()) == set(record['models'])
    for model, files in record['models'].items():
        for name, expected in files.items():
            path = Path('/opt/models') / model / name
            assert not path.is_symlink() and path.stat().st_size == expected['bytes'], str(path)
            assert digest(path) == expected['sha256'], str(path)
    print('bundled-models-sha256-ok', len(record['models']))


def fixture(root):
    root.mkdir(parents=True, exist_ok=True)
    rng = random.Random(206)
    sequence = ''.join(rng.choice('ACGT') for _ in range(2400))
    (root / 'ref.fa').write_text('>chr1\n' + sequence + '\n')
    run(['samtools', 'faidx', str(root / 'ref.fa')])
    lines = ['@HD\tVN:1.6\tSO:coordinate', '@SQ\tSN:chr1\tLN:2400',
             '@RG\tID:synthetic\tSM:SYNTHETIC\tPL:ONT']
    for i in range(32):
        read = list(sequence[500:1500])
        if i % 2:
            for offset in (300, 400, 500):
                read[offset] = next(base for base in 'ACGT' if base != read[offset])
        lines.append('\t'.join([f'synthetic{i}', str(16 if i % 4 < 2 else 0), 'chr1', '501',
                                '60', '1000M', '*', '0', '0', ''.join(read), 'I' * 1000,
                                'RG:Z:synthetic']))
    (root / 'input.sam').write_text('\n'.join(lines) + '\n')
    run(['samtools', 'view', '-b', '-o', str(root / 'input.bam'), str(root / 'input.sam')])
    run(['samtools', 'index', str(root / 'input.bam')])
    (root / 'regions.bed').write_text('chr1\t700\t1200\n')


def call():
    with tempfile.TemporaryDirectory(prefix='clair3-call-') as name:
        root = Path(name)
        fixture(root / 'inputs')
        text = run(['run_clair3.sh', '--bam_fn', str(root / 'inputs/input.bam'),
                    '--ref_fn', str(root / 'inputs/ref.fa'), '--model_path', '/opt/models/ont',
                    '--threads', '2', '--platform', 'ont', '--output', str(root / 'out'),
                    '--ctg_name', 'chr1', '--include_all_ctgs', '--pileup_only',
                    '--print_ref_calls', '--chunk_size', '2400'])
        target = root / 'out/pileup.vcf.gz'
        if not target.is_file() or not Path(str(target) + '.tbi').is_file():
            print(text[-16000:], file=sys.stderr)
            raise AssertionError('pileup-only output or index is missing')
        assert target.stat().st_size > 0 and Path(str(target) + '.tbi').stat().st_size > 0
        with gzip.open(target, 'rt') as stream:
            rows = stream.read().splitlines()
        assert any(row.startswith('#CHROM') for row in rows)
        calls = [row for row in rows if row and not row.startswith('#')]
        if not calls:
            print(text[-16000:])
            raise AssertionError('synthetic nonempty calling path produced no records')
        assert all(row.split('\t')[0] == 'chr1' for row in calls)
        print('synthetic-pileup-records', len(calls))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['buildtime', 'inventory', 'models', 'call', 'fixture'])
    parser.add_argument('--directory', type=Path)
    args = parser.parse_args()
    if args.mode == 'fixture':
        if args.directory is None:
            parser.error('--directory is required for fixture')
        fixture(args.directory)
    else:
        globals()[args.mode]()
