"""Conservative JSONL recovery. Caller holds the runner's exclusive lock."""
import hashlib
import json
import math
import os
import re
import stat
import tempfile
import uuid
from datetime import datetime, timezone

from data_io import digest
from experiment_io import validate


def _object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate JSON key')
    return obj


def _constant(value):
    raise ValueError('non-finite JSON number: ' + value)


def _torn(data):
    """Only unfinished JSON objects at physical EOF, never malformed closed records."""
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError as exc:
        if exc.reason != 'unexpected end of data' or exc.end != len(data):
            return False
        text = data[:exc.start].decode('utf-8')
        # A split multibyte character can only be inside an open JSON string.
        try:
            json.loads(text, object_pairs_hook=_object)
        except json.JSONDecodeError as err:
            return err.msg.startswith('Unterminated string') and text.lstrip().startswith('{')
        return False
    if not text.lstrip().startswith('{'):
        return False
    try:
        json.loads(text, object_pairs_hook=_object, parse_constant=_constant)
    except json.JSONDecodeError as exc:
        tail = text[exc.pos:]
        if exc.msg.startswith('Unterminated string'):
            return True
        if exc.pos == len(text):
            return exc.msg.startswith(('Expecting value', 'Expecting property name',
                                       "Expecting ',' delimiter", "Expecting ':' delimiter"))
        if exc.msg == 'Expecting value':
            return tail in ('t','tr','tru','f','fa','fal','fals','n','nu','nul','-')
        if exc.msg == "Expecting ',' delimiter" and text[exc.pos-1].isdigit():
            return bool(re.search(r'[:,\[]\s*-?(0|[1-9]\d*)(\.|(?:\.\d+)?[Ee][+-]?)\Z', text))
        if exc.msg.startswith('Invalid \\u'):
            return bool(re.fullmatch(r'u[0-9a-fA-F]{0,3}', tail))
    return False


def _sync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _repair(path, original, repaired, suffix, line):
    """Preserve input and a durable intent log before replacing the active file."""
    stamp = uuid.uuid4().hex
    prefix = path.name + '.' + stamp
    backup = path.with_name(prefix + '.bak')
    log = path.with_name('recovery.jsonl')
    event = dict(at=datetime.now(timezone.utc).isoformat(), line=line, backup=backup.name,
                 sha256_before=hashlib.sha256(original).hexdigest(),
                 sha256_after=hashlib.sha256(repaired).hexdigest(),
                 action='quarantine' if suffix else 'add-newline')

    def persist(dest, content, mode='xb'):
        flags = os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK
        flags |= os.O_APPEND if mode == 'ab' else os.O_EXCL
        fd = os.open(dest, flags, 0o600)
        with os.fdopen(fd, 'ab' if mode == 'ab' else 'wb') as f:
            info = os.fstat(fd)
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or
                    os.path.samestat(info, path.stat())):
                raise ValueError('unsafe recovery artifact')
            f.write(content)
            f.flush()
            os.fsync(f.fileno())

    if log.is_symlink():
        raise ValueError('unsafe recovery log')
    persist(backup, original)
    if digest(backup) != event['sha256_before']:
        raise OSError('backup checksum mismatch')
    if suffix:
        quarantine = path.with_name(prefix + '.quarantine')
        persist(quarantine, suffix)
        event.update(quarantine=quarantine.name, quarantine_sha256=digest(quarantine))
    persist(log, (json.dumps(dict(event, state='prepared'))+'\n').encode(), 'ab')
    _sync_dir(path.parent)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        os.fchmod(tmp.fileno(), stat.S_IMODE(path.stat().st_mode))
        tmp.write(repaired)
        tmp.flush()
        os.fsync(tmp.fileno())
    try:
        if digest(path) != event['sha256_before'] or _completed(path):
            raise ValueError('resume file changed during repair')
        os.replace(tmp.name, path)
        _sync_dir(path.parent)
    finally:
        if os.path.exists(tmp.name):
            os.unlink(tmp.name)
    persist(log, (json.dumps(dict(event, state='applied'))+'\n').encode(), 'ab')


def _completed(path):
    return any((path.parent/name).exists() for name in
               ('checksums.json','summary.csv','publication.json','complete.json'))


def accept_record(row, cells, alg, token, repetitions, done):
    """Validate and index a trial for either recovery or read-only analysis."""
    if not isinstance(row, dict) or row.get('run_hash') != token:
        raise ValueError('invalid resume run hash')
    idx, rep = row['index'], row['rep']
    if (type(idx) is not int or not 0 <= idx < len(cells) or type(rep) is not int
            or not 0 <= rep <= repetitions or row['warmup'] is not (rep == 0)):
        raise ValueError('invalid trial index, repetition or warmup')
    if (idx,rep) in done:
        raise ValueError('duplicate trial')
    if rep and (idx,0) not in done:
        raise ValueError('measured sample before warmup')
    cell = cells[idx]
    # Standard records bind the entire plan (including input hashes) via run_hash.
    if 'config_hash' in row or any(row[k] != cell[k] for k in row.keys() & cell.keys()):
        raise ValueError('conflicting metadata')
    for name in ('wall_s','started','rss'):
        value = row[name]
        if type(value) not in (float,int) or not math.isfinite(value) or value <= 0:
            raise ValueError('invalid '+name)
    cpus = row['before'].get('cpus') if isinstance(row['before'], dict) else None
    if (type(row['rss']) is not int or not isinstance(cpus, list) or not cpus or
            any(type(i) is not int or i < 0 for i in cpus) or len(set(cpus)) != len(cpus)):
        raise ValueError('missing CPU metadata')
    p = row['payload']
    if not isinstance(p, dict):
        raise ValueError('invalid payload')
    validate(p,cell,alg)
    if alg == 'kmeans':
        if 'inertia_trace' not in p or not 0 <= p['timing_ms']['final_assignment'] <= p['timing_ms']['compute']:
            raise ValueError('invalid trace or final assignment')
        if (cell['fixed_iterations'] or not p['converged']) and p['iterations'] != cell['max_iter']:
            raise ValueError('inconsistent stop')
    if rep:
        ref = done[idx,0]['payload']
        field = 'result' if alg=='dot_product' else 'inertia'
        if (not math.isclose(p[field],ref[field],rel_tol=1e-10 if field=='result' else 1e-9,abs_tol=1e-9)
                or any(p.get(k)!=ref.get(k) for k in ('iterations','converged'))):
            raise ValueError('inconsistent result')
    done[idx,rep] = row


def recover(path, cells, alg, token, repetitions=5, *, read_only=False):
    if not read_only and _completed(path):
        raise ValueError('completed output is immutable')
    if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
        raise ValueError('unsafe raw path')
    done = {}
    if not path.exists():
        return done
    with path.open('rb') as stream:
        for n, line in enumerate(stream, 1):
            last = not line.endswith(b'\n')
            try:
                try:
                    row = json.loads(line.decode('utf-8'), object_pairs_hook=_object, parse_constant=_constant)
                except (UnicodeDecodeError,json.JSONDecodeError):
                    if read_only or not last or not _torn(line):
                        raise
                    src = path.read_bytes()
                    if not src.endswith(line):
                        raise ValueError('raw changed')
                    _repair(path, src, src[:-len(line)], line, n)
                    break
                accept_record(row,cells,alg,token,repetitions,done)
                if last and not read_only:
                    src = path.read_bytes()
                    _repair(path, src, src+b'\n', b'', n)
            except (ValueError,KeyError,TypeError,OverflowError) as exc:
                raise ValueError(f'resume line {n}: {exc}') from exc
    return done
