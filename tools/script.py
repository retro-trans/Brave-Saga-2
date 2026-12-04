"""Event-script text: extract to translation JSON, rebuild EVD files.

    python tools/script.py extract          -> work/translation/en/events/EVENTnnn.json (keeps 'en' already there)
    python tools/script.py stats            -> counts, speakers -> work/source/scan/speakers.txt
    python tools/script.py build <outdir>   -> rebuilt EVD files (+ report of fit problems)
    python tools/script.py fit [file]       -> list rows that do not fit the window

Message layout in the original (op 0x1C ... F9) -- Brave Saga 2:
    <speaker> F8 1C  <indent> line1  F8 1C <indent> line2 ... F9
The renderer skips the byte after F8 (always 0x1C). The first line is the
speaker (a full-width space 0x00 for narration); text lines start with the
indent glyph 0x00 (12 px). Rows in the JSON:
    {"id": "EVENT051:000E", "speaker": "...", "ja": "line1\\nline2", "en": "", ...}
'en' is English with '\\n' line breaks; leave empty to keep the Japanese.
Other control codes inside the text are written {F6} (pause) / {F7} (wait key) and kept.

Rebuild: every op is re-emitted; messages get their new bytes; all relative
jumps/pointers (evd.JUMPS) are recomputed from an old->new offset map.
"""
import glob
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evd          # noqa: E402
import bscodec      # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'work', 'source', 'grp', 'EVENTGRP')
TR = os.path.join(ROOT, 'work', 'translation', 'en', 'events')
GLOSS = os.path.join(ROOT, 'work', 'glossary', 'names.json')

INDENT = b'\x00'
NL = b'\xF8\x1C'
LINE_PX = 288          # 24 cells x 12 px from x=16 (window inner width)
MAX_LINES = 3          # text lines under the speaker line (4-line window)


def split_msg(raw):
    """raw = text bytes without F9 -> (speaker_bytes, [line_bytes]) (indent removed)."""
    parts = []
    i = 0
    cur = bytearray()
    n = len(raw)
    while i < n:
        c = raw[i]
        if c == 0xF8:
            parts.append(bytes(cur))
            cur = bytearray()
            i += 2
            continue
        if c >= 0xFA:
            cur += raw[i:i + 2]
            i += 2
        else:
            cur.append(c)
            i += 1
    parts.append(bytes(cur))
    speaker = parts[0]
    lines = [p[1:] if p.startswith(INDENT) else p for p in parts[1:]]
    indented = [p.startswith(INDENT) for p in parts[1:]]
    return speaker, lines, indented


def dec(b):
    return bscodec.decode(b) if b else ''


def narration_set():
    if not os.path.exists(GLOSS):
        return set()
    g = json.load(open(GLOSS, encoding='utf-8'))
    return {e['ja'] for e in g.get('speakers', []) if e.get('kind') == 'narration' and e['ja']}


def speaker_set():
    """First segments of messages whose text lines are all indented = real speaker names."""
    sp = set()
    for path in sorted(glob.glob(os.path.join(SRC, 'EVENT*.EVD'))):
        data = open(path, 'rb').read()
        for off, ts, te in evd.messages(data):
            s, lines, ind = split_msg(data[ts:te])
            if lines and all(ind):
                sp.add(dec(s).strip('　'))
    return sp


def extract():
    os.makedirs(TR, exist_ok=True)
    known = speaker_set()
    total = 0
    for path in sorted(glob.glob(os.path.join(SRC, 'EVENT*.EVD'))):
        name = os.path.basename(path)
        data = open(path, 'rb').read()
        out = os.path.join(TR, name.replace('.EVD', '.json'))
        old = {}
        if os.path.exists(out):
            for r in json.load(open(out, encoding='utf-8'))['rows']:
                old[r['id']] = r
        rows = []
        for off, ts, te in evd.messages(data):
            sp, lines, ind = split_msg(data[ts:te])
            rid = '%s:%04X' % (name[:-4], off)
            spk = dec(sp).strip('　')
            ja = '\n'.join(dec(l) for l in lines)
            r = {'id': rid, 'speaker': spk, 'ja': ja, 'indent': ind, 'en': ''}
            if spk and spk not in known and not (lines and all(ind)):
                # first segment is narration text, not a name: it is translated as line 1 ('head')
                r['speaker'] = ''
                r['head'] = True
                r['ja'] = spk + ('\n' + ja if lines else '')
            if rid in old:
                for k in ('en', 'note', 'flag'):
                    if old[rid].get(k):
                        r[k] = old[rid][k]
            rows.append(r)
        if rows:
            json.dump({'file': name, 'rows': rows}, open(out, 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=1)
        total += len(rows)
    print('%d messages extracted to %s' % (total, TR))


# ---------------------------------------------------------------- encoding English

def names():
    if os.path.exists(GLOSS):
        g = json.load(open(GLOSS, encoding='utf-8'))
        return {e['ja']: e['en'] for e in g.get('speakers', []) if e.get('en')}
    return {}


CTRL = re.compile(r'\{(F[67])\}')
SUBST = {'’': "'", '‘': "'", '“': '"', '”': '"', '—': '--', '–': '-',
         '…': '...', ' ': ' '}


def enc_en(s):
    """English line -> bytes (ASCII + {Fx} control codes)."""
    for a, b in SUBST.items():
        s = s.replace(a, b)
    out = bytearray()
    pos = 0
    for m in CTRL.finditer(s):
        out += enc_ascii(s[pos:m.start()])
        out.append(int(m.group(1), 16))
        pos = m.end()
    out += enc_ascii(s[pos:])
    return bytes(out)


def enc_ascii(s):
    b = s.encode('ascii', 'strict')
    assert all(0x20 <= c < 0x7F for c in b), s
    return b


def enc_speaker(ja_sp, raw_sp, nm):
    if not ja_sp:
        return raw_sp
    en = nm.get(ja_sp)
    return enc_ascii(en) if en else raw_sp


def indent_lines(row, count):
    flags = row.get('indent') or [True]
    if row.get('head') and 0 < count < len(flags):
        flags = flags[-count:]
    return [flags[min(i, len(flags) - 1)] for i in range(count)]


def build_msg(row, raw_sp, nm):
    lines = row['en'].split('\n')
    if row.get('head'):
        sp = enc_en(lines.pop(0))      # narration: first line sits in the speaker slot (no indent)
    else:
        sp = enc_speaker(row['speaker'], raw_sp, nm)
    body = bytearray(sp)
    for ln, indented in zip(lines, indent_lines(row, len(lines))):
        body += NL + (INDENT if indented else b'') + enc_en(ln)
    return bytes(body) + b'\xF9'


def rebuild(data, newtext):
    """newtext: {op_off: bytes incl. F9}.  Returns rebuilt EVD bytes."""
    ops, end = evd.walk(data)
    assert end == len(data), 'linear parse does not cover file'
    omap = {}
    chunks = []
    pos = 0
    for o in ops:
        omap[o.off] = pos
        if o.op == 0x1C and o.off in newtext:
            b = bytes([0x1C]) + newtext[o.off]
        else:
            b = data[o.off:o.off + o.size]
        chunks.append((o, bytearray(b)))
        pos += len(b)
    omap[len(data)] = pos
    for o, b in chunks:
        for fld, base in evd.JUMPS.get(o.op, ()):
            old_t = o.off + 1 + base + evd.s16(data, o.off + 1 + fld)
            if old_t not in omap:
                raise ValueError('target %X of op at %X not an op boundary' % (old_t, o.off))
            new_rel = omap[old_t] - (omap[o.off] + 1 + base)
            assert -0x8000 <= new_rel < 0x8000
            struct.pack_into('<h', b, 1 + fld, new_rel)
    return b''.join(bytes(b) for _, b in chunks)


# ---------------------------------------------------------------- fit

def line_size(line, indented, glyphs):
    pixels, cells = (12, 1) if indented else (0, 0)
    cell_width = 0
    for char in enc_en(line):
        if char in (0xF6, 0xF7):
            cells += bool(cell_width)
            cell_width = 0
            continue
        advance = glyphs[chr(char)][2]
        pixels += advance
        if cell_width + advance > 16:
            cells += 1
            cell_width = 0
        cell_width += advance
    return pixels, cells + bool(cell_width)


def fit_problems(row, glyphs):
    out = []
    lines = row['en'].split('\n')
    head = bool(row.get('head'))
    if len(lines) > MAX_LINES + head:
        out.append('%d lines' % len(lines))
    flags = ([False] if head else []) + indent_lines(row, len(lines) - head)
    for ln, indented in zip(lines, flags):
        pixels, cells = line_size(ln, indented, glyphs)
        if pixels > LINE_PX or cells > 24:
            out.append(f'{pixels}px in {cells} cells: {ln}')
    return out


def build(outdir):
    import vwf
    glyphs = vwf.load_font()
    nm = names()
    os.makedirs(outdir, exist_ok=True)
    nmsg = nprob = 0
    report = []
    for path in sorted(glob.glob(os.path.join(SRC, 'EVENT*.EVD'))):
        name = os.path.basename(path)
        data = open(path, 'rb').read()
        tj = os.path.join(TR, name.replace('.EVD', '.json'))
        newtext = {}
        if os.path.exists(tj):
            rows = {r['id']: r for r in json.load(open(tj, encoding='utf-8'))['rows']}
            for off, ts, te in evd.messages(data):
                r = rows.get('%s:%04X' % (name[:-4], off))
                if not r or not r.get('en'):
                    continue
                p = fit_problems(r, glyphs)
                if p:
                    nprob += 1
                    report.append('%s %s' % (r['id'], '; '.join(p)))
                sp, _, _ = split_msg(data[ts:te])
                newtext[off] = build_msg(r, sp, nm)
                nmsg += 1
        out = rebuild(data, newtext) if newtext else data
        # sanity: the rebuilt file must parse cleanly with the same op count
        a, e = evd.walk(out)
        assert e == len(out) and len(a) == len(evd.walk(data)[0]), name
        open(os.path.join(outdir, name), 'wb').write(out)
    print('%d messages inserted, %d with fit problems' % (nmsg, nprob))
    return report


def stats():
    from collections import Counter
    sp = Counter()
    nlines = Counter()
    chars = 0
    ctl = Counter()
    rows = 0
    for f in sorted(glob.glob(os.path.join(TR, 'EVENT*.json'))):
        if f.endswith('.en.json'):
            continue
        for r in json.load(open(f, encoding='utf-8'))['rows']:
            rows += 1
            sp[r['speaker']] += 1
            ls = r['ja'].split('\n')
            nlines[len(ls)] += 1
            chars += sum(len(l) for l in ls)
            for m in re.findall(r'\{F.\}', r['ja']):
                ctl[m] += 1
    print('rows', rows, 'chars', chars)
    print('lines per message', sorted(nlines.items()))
    print('controls', dict(ctl))
    print('speakers', len(sp))
    with open(os.path.join(ROOT, 'work', 'source', 'scan', 'speakers.txt'), 'w', encoding='utf-8') as fh:
        for k, v in sp.most_common():
            fh.write('%5d %s\n' % (v, k))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'extract':
        extract()
    elif cmd == 'stats':
        stats()
    elif cmd == 'build':
        rep = build(sys.argv[2])
        for r in rep[:50]:
            print(r)
    elif cmd == 'fit':
        import vwf
        g = vwf.load_font()
        for f in sorted(glob.glob(os.path.join(TR, 'EVENT*.json'))):
            if f.endswith('.en.json') or (len(sys.argv) > 2 and sys.argv[2] not in f):
                continue
            for r in json.load(open(f, encoding='utf-8'))['rows']:
                if r.get('en'):
                    p = fit_problems(r, g)
                    if p:
                        print(r['id'], '; '.join(p))
