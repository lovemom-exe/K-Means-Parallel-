"""Crash-safe, single-writer publication of a validated trial set on Linux."""
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import tempfile
import uuid

from data_io import digest
from experiment_io import canonical_id
from trial_recovery import _sync_dir, _object


OUTPUTS = ('summary.csv', 'checksums.json', 'publication.json', 'complete.json')


def present(path):
    if path.is_symlink():
        raise ValueError('unsafe link: ' + path.name)
    if not path.exists():
        return False
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError('unsafe publication file: ' + path.name)
    return True


def started(folder):
    return any([present(folder / name) for name in OUTPUTS])


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False)+'\n').encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def atomic(path, data):
    # The expected bytes are derived exclusively from validated inputs.
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix='.publish-')
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if digest(Path(tmp)) != sha(data):
            raise OSError('staged content mismatch: '+path.name)
        os.replace(tmp, path)
        _sync_dir(path.parent)
    finally:
        Path(tmp).unlink(missing_ok=True)


def backup(folder, previous):
    tag = uuid.uuid4().hex
    records = {}
    for name, data in previous.items():
        dest = folder / (name+'.'+tag+'.bak')
        atomic(dest, data)
        records[name] = dict(file=dest.name, sha256=sha(data))
    log = folder/'finalization.jsonl'
    history = log.read_bytes() if present(log) else b''
    event = dict(action='backup-before-finalization', id=tag, backups=records)
    atomic(log, history + json.dumps(event).encode() + b'\n')


def render(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    for row in rows:
        if row.keys() != rows[0].keys():
            raise ValueError('summary schema mismatch')
        writer.writerow(row)
    return stream.getvalue().encode()


def evidence(folder, cells):
    names = {'raw.jsonl', 'plan.json', 'env.json'}
    for c in cells:
        if 'K' in c:
            key = c['dataset'], c['K'], c['init'], c['init_seed']
            names.add(canonical_id(key)+'.csv')
    if not all(present(folder/name) for name in names):
        raise ValueError('missing evidence')
    return {name:digest(folder/name) for name in sorted(names)}


def checksum_prefix(data, expected, optional):
    """Match the old pretty printer byte-for-byte, independent of readdir order."""
    if b'{\n'.startswith(data):
        return True
    if not data.startswith(b'{\n'):
        return False
    remaining = expected | optional
    tail = data[2:]
    while remaining:
        for name, value in remaining.items():
            field = encode({name:value})[2:-3]
            if field.startswith(tail):
                return True
            if tail.startswith(field):
                tail = tail[len(field):]
                break
        else:
            return False
        del remaining[name]
        if not remaining.keys() & expected.keys() and b'\n}\n'.startswith(tail):
            return True
        if remaining and b',\n'.startswith(tail):
            return True
        if not tail.startswith(b',\n'):
            return False
        tail = tail[2:]
    return False


def check_legacy(folder, data, expected):
    # Previous writers included auxiliary files in directory iteration order.
    # Accept a complete manifest only if every recorded digest still matches.
    try:
        recorded = json.loads(data.decode(), object_pairs_hook=_object)
    except json.JSONDecodeError:
        aux = {}
        tail = data.rpartition(b'\n')[2]
        for path in folder.iterdir():
            if path.name in OUTPUTS or path.name in expected:
                continue
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                continue
            key = b'  ' + json.dumps(path.name, ensure_ascii=False).encode()
            if b'\n' + key in data:
                aux[path.name] = digest(path)
            elif key.startswith(tail) or data.endswith(b','):
                # Only the key or separator is visible; no digest bytes to match.
                aux[path.name] = ''
        if checksum_prefix(data, expected, aux):
            return False
        raise ValueError('unrecognized checksum fragment')
    if not isinstance(recorded, dict) or not expected.keys() <= recorded.keys():
        raise ValueError('incomplete checksum inventory')
    for name, value in recorded.items():
        if (Path(name).name != name or name in ('.','..','checksums.json') or
                not present(folder/name) or digest(folder/name) != value):
            raise ValueError('legacy checksum mismatch')
    return True


def publish(folder, rows, inputs, token, verify_only=False):
    """Reconstruct deterministic output; never bless a mismatching completed run."""
    summary, checks, intent, seal = (folder/name for name in OUTPUTS)
    csv_bytes = render(rows)
    expected = dict(inputs, **{'summary.csv':sha(csv_bytes)})
    manifest = encode(expected)
    marker = encode(dict(run_hash=token, checksums_sha256=sha(manifest)))
    old = {p.name:p.read_bytes() for p in (summary, checks) if present(p)}
    prior = old.get(summary.name)
    recorded = old.get(checks.name)
    if any(not present(folder/n) or digest(folder/n)!=value for n,value in inputs.items()):
        raise ValueError('evidence changed during finalization')
    if present(seal):
        if (not present(intent) or intent.read_bytes()!=marker or seal.read_bytes()!=marker or
                prior!=csv_bytes or recorded!=manifest):
            raise ValueError('completed evidence mismatch')
        return 'COMPLETED_VERIFIED'
    if present(intent) and intent.read_bytes()!=marker:
        raise ValueError('publication metadata mismatch')
    if prior is not None and not csv_bytes.startswith(prior):
        raise ValueError('inconsistent summary schema, row order or statistics')
    if recorded is not None:
        if prior!=csv_bytes:
            raise ValueError('checksum without matching summary')
        if check_legacy(folder, recorded, expected):
            if not present(intent):
                return 'COMPLETED_VERIFIED'
            if recorded!=manifest:
                raise ValueError('changed checksum document')
    state = 'FINALIZATION_INTERRUPTED' if old or present(intent) else 'RAW_COMPLETE'
    print(state)
    if verify_only:
        raise RuntimeError('not completed; verification made no changes')
    if old:
        backup(folder, old)
    if not present(intent):
        atomic(intent, marker)
    if prior!=csv_bytes:
        atomic(summary, csv_bytes)
    if recorded!=manifest:
        atomic(checks, manifest)
    if any(digest(folder/name)!=value for name,value in expected.items()) or digest(checks)!=sha(manifest):
        raise ValueError('evidence changed before completion')
    atomic(seal, marker)
    return 'COMPLETED_VERIFIED'
