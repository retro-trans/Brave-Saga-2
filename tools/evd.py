"""Brave Saga 2 (SLPS-02580/02581) event-script (EVD) bytecode parser.

Interpreter: dispatch 0x8001CDE4, jump table 0x8001CE1C (ops 0x00-0x95),
context struct 0x801F7B18 (+0x14 = PC).  Operand lengths come from the
handler code (tools/opscan.py) and are validated over every EVENTGRP/BEVTGRP file.

    python tools/evd.py check            parse every EVENTGRP + BEVTGRP file
    python tools/evd.py dump <file> [out.txt]

Relative offsets: signed 16-bit LE; target = op_offset + 1 + base + s16,
(field, base) pairs in JUMPS (offsets inside the operands).
Messages: op 1C, text until F9 (F8 xx = newline, skips xx; FA-FF xx = 2-byte glyph).
"""
import glob
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bscodec  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVENTGRP = os.path.join(ROOT, 'work', 'source', 'grp', 'EVENTGRP')
BEVTGRP = os.path.join(ROOT, 'work', 'source', 'grp', 'BEVTGRP')
MSG = 'msg'

LEN = {
    0x00: 0, 0x01: 2, 0x02: 3, 0x03: 2, 0x04: 1, 0x05: 0, 0x06: 2, 0x07: 2,
    0x08: 4, 0x09: 4, 0x0A: 3, 0x0B: 2, 0x0C: 2, 0x0D: 4, 0x0E: 4, 0x0F: 4,
    0x10: 1, 0x11: 2, 0x12: 1, 0x13: 2, 0x14: 2, 0x15: 5, 0x16: 6, 0x17: 0,
    0x18: 0, 0x19: 0, 0x1A: 0, 0x1B: 0, 0x1C: MSG, 0x1D: 0, 0x1E: 3, 0x1F: 3,
    0x20: 3, 0x21: 0, 0x22: 0, 0x23: 3, 0x24: 0, 0x25: 1, 0x26: 3, 0x27: 2,
    0x28: 3, 0x29: 1, 0x2A: 5, 0x2B: 3, 0x2C: 2, 0x2D: 2, 0x2E: 3, 0x2F: 2,
    0x30: 2, 0x31: 2, 0x32: 1, 0x33: 3, 0x34: 1, 0x35: 12, 0x36: 1, 0x37: 12,
    0x38: 6, 0x39: 0, 0x3A: 3, 0x3B: 1, 0x3C: 6, 0x3D: 1, 0x3E: 3, 0x3F: 4,
    0x40: 1, 0x41: 7, 0x42: 3, 0x43: 1, 0x44: 1, 0x45: 0, 0x46: 2, 0x47: 1,
    0x48: 0, 0x49: 3, 0x4A: 0, 0x4B: 2, 0x4C: 4, 0x4D: 4, 0x4E: 4, 0x4F: 4,
    0x50: 0, 0x51: 1, 0x52: 1, 0x53: 7, 0x54: 0, 0x55: 0, 0x56: 3, 0x57: 1,
    0x58: 1, 0x59: 3, 0x5A: 3, 0x5B: 3, 0x5C: 3, 0x5D: 3, 0x5E: 3, 0x5F: 4,
    0x60: 1, 0x61: 1, 0x62: 0, 0x63: 1, 0x64: 2, 0x65: 1, 0x66: 2, 0x67: 5,
    0x68: 0, 0x69: 2, 0x6A: 1, 0x6B: 1, 0x6C: 0, 0x6D: 0, 0x6E: 13, 0x6F: 1,
    0x70: 1, 0x71: 2, 0x72: 1, 0x73: 0, 0x74: 0, 0x75: 0, 0x76: 2, 0x77: 2,
    0x78: 4, 0x79: 2, 0x7A: 3, 0x7B: 4, 0x7C: 0, 0x7D: 5, 0x7E: 0, 0x7F: 1,
    0x80: 3, 0x81: 0, 0x82: 2, 0x83: 4, 0x84: 4, 0x85: 2, 0x86: 2, 0x87: 1,
    0x88: 2, 0x89: 8, 0x8A: 7, 0x8B: 6, 0x8C: 1, 0x8D: 7, 0x8E: 2, 0x8F: 2,
    0x90: 2, 0x91: 5, 0x92: 2, 0x93: 2, 0x94: 0, 0x95: 2,
}
# op -> [(field_offset, base)] : target = op + 1 + base + s16(field)
JUMPS = {
    0x01: [(0, 2)], 0x02: [(1, 3)], 0x03: [(0, 2)], 0x08: [(2, 4)], 0x09: [(2, 4)],
    0x0D: [(2, 4)], 0x0E: [(2, 4)], 0x0F: [(2, 4)], 0x1E: [(1, 3)], 0x49: [(1, 3)],
    0x4B: [(0, 2)], 0x4C: [(2, 4)], 0x4D: [(2, 4)], 0x4E: [(2, 4)], 0x4F: [(2, 4)],
    0x53: [(5, 7)], 0x56: [(1, 3)], 0x59: [(1, 3)], 0x69: [(0, 2)], 0x71: [(0, 2)],
    0x76: [(0, 2)], 0x77: [(0, 2)], 0x78: [(2, 4)], 0x79: [(0, 2)], 0x7A: [(1, 3)],
    0x7B: [(0, 2), (2, 4)], 0x80: [(1, 3)], 0x86: [(0, 2)], 0x93: [(0, 2)], 0x95: [(0, 2)],
}
ENDS = {0x00, 0x01, 0x05, 0x10}


class Op:
    __slots__ = ('off', 'op', 'size', 'targets', 'text')

    def __init__(self, off, op, size):
        self.off, self.op, self.size, self.targets, self.text = off, op, size, [], None


def msg_end(d, i):
    """i = first text byte; returns offset just past the F9 terminator."""
    while True:
        c = d[i]
        if c == 0xF9:
            return i + 1
        if c >= 0xFA or c == 0xF8:
            i += 2
        else:
            i += 1


def decode_op(d, off):
    op = d[off]
    if op not in LEN:
        raise ValueError('unknown op %02X at %X' % (op, off))
    ln = LEN[op]
    if ln == MSG:
        end = msg_end(d, off + 1)
        o = Op(off, op, end - off)
        o.text = (off + 1, end)
        return o
    o = Op(off, op, 1 + ln)
    for f, b in JUMPS.get(op, ()):
        rel = struct.unpack_from('<h', d, off + 1 + f)[0]
        o.targets.append(off + 1 + b + rel)
    return o


def walk(d):
    ops, i = [], 0
    while i < len(d):
        o = decode_op(d, i)
        ops.append(o)
        i += o.size
    return ops, i


def check(files):
    bad = 0
    nmsg = 0
    for fn in files:
        d = open(fn, 'rb').read()
        try:
            ops, end = walk(d)
        except (ValueError, IndexError) as e:
            print(os.path.basename(fn), 'FAIL', e)
            bad += 1
            continue
        starts = {o.off for o in ops}
        miss = [(o.off, t) for o in ops for t in o.targets if t not in starts and t != len(d)]
        nmsg += sum(1 for o in ops if o.text)
        if end != len(d) or miss:
            print(os.path.basename(fn), 'end', end, len(d), 'badtargets', [(hex(a), hex(b)) for a, b in miss[:5]], len(miss))
            bad += 1
    print(len(files), 'files,', bad, 'bad,', nmsg, 'messages')


def dump(fn, out=None):
    d = open(fn, 'rb').read()
    ops, _ = walk(d)
    lines = []
    for o in ops:
        s = '%05X: %02X %s' % (o.off, o.op, d[o.off + 1:o.off + o.size].hex(' ') if not o.text else '')
        if o.text:
            s += bscodec.decode(d, *o.text)
        if o.targets:
            s += '  -> ' + ','.join('%05X' % t for t in o.targets)
        lines.append(s)
    txt = '\n'.join(lines) + '\n'
    if out:
        open(out, 'w', encoding='utf-8').write(txt)
    else:
        sys.stdout.buffer.write(txt.encode('utf-8'))


if __name__ == '__main__':
    if sys.argv[1] == 'check':
        fs = sorted(glob.glob(os.path.join(EVENTGRP, '*.EVD'))) + sorted(glob.glob(os.path.join(BEVTGRP, '*.EVD')))
        check(fs)
    elif sys.argv[1] == 'dump':
        dump(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)


def s16(d, o):
    return struct.unpack_from('<h', d, o)[0]


def messages(d):
    """Yield (op_off, text_start, text_end) for every 1C message; text_end excludes the F9."""
    ops, _ = walk(d)
    for o in ops:
        if o.text:
            yield o.off, o.text[0], o.text[1] - 1
