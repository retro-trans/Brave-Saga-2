"""Brave Saga 2 text codec (game's own glyph encoding).

Glyph index g (glyph table at EXE file offset 0x285AC, 1573 SJIS chars; FONT12.GRP):
  g < 0xF2 ............ one byte (0xF0 / 0xF1 are two kanji glyphs)
  g >= 0x100 .......... two bytes: (0x100 - (g >> 8)), (g & 0xFF)
                        FF xx = 0x1xx ... FB xx = 0x5xx, FA xx = 0x6xx (0x600-0x624)
Control codes in messages (op 1C):
  F8 1C  newline (the renderer skips the 2nd byte)
  F9     end of message
  F6     short pause
decode(ctl=True) renders F8 as a newline and drops F9.
"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(ROOT, 'work', 'source', 'disc1', 'SLPS_025.80')
TAB_OFF = 0x285AC
TAB_N = 1573
_TAB = None


def table():
    global _TAB
    if _TAB is None:
        d = open(EXE, 'rb').read()
        _TAB = d[TAB_OFF:TAB_OFF + TAB_N * 2].decode('cp932')
    return _TAB


def encode_glyph(g):
    if g < 0x100:
        assert g < 0xF2, g
        return bytes([g])
    return bytes([0x100 - (g >> 8), g & 0xFF])


def encode_jp(s):
    t = table()
    out = b''
    for ch in s:
        i = t.find(ch)
        if i < 0:
            raise ValueError('no glyph for %r' % ch)
        out += encode_glyph(i)
    return out


def decode(b, i=0, end=None, ctl=False):
    t = table()
    end = len(b) if end is None else end
    out = []
    while i < end:
        c = b[i]
        if c >= 0xFA:
            g = ((0x100 - c) << 8) | b[i + 1]
            out.append(t[g] if g < len(t) else '{G%03X}' % g)
            i += 2
        elif c == 0xF8 and ctl:
            out.append('\n')
            i += 2
        elif c == 0xF9 and ctl:
            i += 1
        elif c >= 0xF2:
            out.append('{%02X}' % c)
            i += 1
        else:
            out.append(t[c])
            i += 1
    return ''.join(out)
