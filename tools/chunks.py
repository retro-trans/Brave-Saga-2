"""Translation run bookkeeping over work/translation/plan.json.

    python tools/chunks.py status          done / pending chunks, rows translated
    python tools/chunks.py next N          the next N pending chunks as 'chunk: parts'
    python tools/chunks.py merge           merge every slice file into the event files
    python tools/chunks.py rstatus         review units done (work/translation/review_plan.json)
    python tools/chunks.py rnext N         the next N pending review units as 'unit: files'
    python tools/chunks.py rmerge          merge every EVENTnnn_rv.json review file
"""
import glob
import io
import json
import os
import sys
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slice as sl   # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = os.path.join(ROOT, 'work', 'translation', 'plan.json')
RPLAN = os.path.join(ROOT, 'work', 'translation', 'review_plan.json')


def rdone(u):
    return all(os.path.exists(os.path.join(sl.SL, ev + '_rv.json')) for ev in u['files'])


def part_file(ev, start):
    return os.path.join(sl.SL, '%s_%03d.json' % (ev, start))


def done(c):
    return all(os.path.exists(part_file(ev, st)) for ev, st, n in c['parts'])


def main():
    plan = json.load(open(PLAN))
    cmd = sys.argv[1]
    if cmd == 'status':
        d = [c for c in plan if done(c)]
        print('chunks done %d / %d, rows %d / %d' % (len(d), len(plan), sum(c['rows'] for c in d),
                                                     sum(c['rows'] for c in plan)))
    elif cmd == 'next':
        n = int(sys.argv[2])
        for c in [c for c in plan if not done(c)][:n]:
            print('%d: %s' % (c['chunk'], '; '.join('%s %d %d' % tuple(p) for p in c['parts'])))
    elif cmd == 'merge':
        files = sorted(f for f in glob.glob(os.path.join(sl.SL, 'EVENT*_[0-9][0-9][0-9].json')))
        for f in files:
            with redirect_stdout(io.StringIO()):
                sl.merge(f)
        print('merged %d slice files' % len(files))
    elif cmd == 'rstatus':
        rp = json.load(open(RPLAN))
        d = [u for u in rp if rdone(u)]
        print('review units done %d / %d, rows %d / %d' % (len(d), len(rp), sum(u['rows'] for u in d),
                                                          sum(u['rows'] for u in rp)))
    elif cmd == 'rnext':
        rp = json.load(open(RPLAN))
        for u in [u for u in rp if not rdone(u)][:int(sys.argv[2])]:
            print('%d: %s (%d rows)' % (u['unit'], ' '.join(u['files']), u['rows']))
    elif cmd == 'rmerge':
        files = sorted(glob.glob(os.path.join(sl.SL, 'EVENT*_rv.json')))
        n = 0
        for f in files:
            n += len(json.load(open(f, encoding='utf-8'))['rows'])
            with redirect_stdout(io.StringIO()):
                sl.merge(f)
        print('merged %d review files, %d changed rows' % (len(files), n))


if __name__ == '__main__':
    main()
