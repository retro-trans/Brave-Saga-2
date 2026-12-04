"""Title screen credit: 'github.com/retro-trans v<version>' in the bottom-right corner.

The copyright line under the title menu is TIM #13 of the TITLE.LZ package in PACK_M.BIN
(4bpp, 288x8, CLUT 0 = clear, 1 = shadow, 2 = grey ink). It is loaded to VRAM (576,154),
CLUT (0,495), and drawn by two POLY_FT4 (screen x 19..275 and 275..307, y 211..219) that
scroll in over 8 frames (v = counter - 0x66 .. counter - 0x5E while the counter runs -8..0).

The proportional English font is drawn in white with a one-pixel shadow in the rows added
below the copyright. The credit uses two spare palette entries, preserving the copyright's
original colors. Seven immediates extend the lower edges of the two polygons and their UVs.
The upload extends through VRAM row 174 at x 576–647 while the title is active.

EXE sites (SLPS_025.80 = SLPS_025.81 code):
  0x80052D60 / 0x80052DF4  addiu v0,zero,0xDB   bottom y of poly 1 / 2 (setup)
  0x80052B74               addiu a0,zero,0x99   initial bottom v (setup)
  0x80054020 / 0x80054090  addiu v1,a0,-0x5F    bottom v at scroll start
  0x80056A54 / 0x80056AC4  addiu v1,a0,-0x5E    bottom v per frame

    python tools/title_credit.py <version> [outdir]    writes TITLE.LZ / tim13.txt
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lzbs          # noqa: E402
from vwf import load_font  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'work', 'source', 'grp', 'PACK_M', 'TITLE.LZ')

TIM_INDEX = 13
EXTRA = 13            # 12-pixel font cell and one more row for descender shadows
TEXT_ROW = 8          # first credit cell row, directly below the retail TIM
RIGHT = 285           # last TIM column of the credit (copyright text ends at 285)
INK, SHADOW = 3, 4    # spare entries in the original 4bpp palette
INK_COLOR, SHADOW_COLOR = 0x7FFF, 0x0C63

EXE_SITES = [         # (address, original word, immediate delta)
    (0x80052D60, 0x240200DB, EXTRA),
    (0x80052DF4, 0x240200DB, EXTRA),
    (0x80052B74, 0x24040099, EXTRA),
    (0x80054020, 0x2483FFA1, EXTRA),
    (0x80054090, 0x2483FFA1, EXTRA),
    (0x80056A54, 0x2483FFA2, EXTRA),
    (0x80056AC4, 0x2483FFA2, EXTRA),
]


def unpack(pkg):
    n = struct.unpack_from('<I', pkg, 0)[0]
    sizes = struct.unpack_from('<%dI' % n, pkg, 4)
    o = 4 + 4 * n
    while o % 16:
        o += 1
    head = pkg[:o]
    items = []
    for s in sizes:
        items.append(pkg[o:o + s])
        o += s
    assert o == len(pkg), 'package size mismatch'
    return head, items


def pack(head, items):
    n = len(items)
    h = bytearray(head)
    struct.pack_into('<%dI' % n, h, 4, *[len(t) for t in items])
    return bytes(h) + b''.join(items)


def extend_tim(tim, version):
    """4bpp TIM with one CLUT: add EXTRA rows and draw the credit. Returns (tim, rows)."""
    assert struct.unpack_from('<II', tim, 0) == (0x10, 8)
    cl, _, _, palette_width, palette_height = struct.unpack_from('<I4H', tim, 8)
    assert (cl, palette_width, palette_height) == (44, 16, 1)
    p = 8 + cl
    block_size, x, y, w, h = struct.unpack_from('<IHHHH', tim, p)
    assert (w, h) == (72, 8), (w, h)
    stride = w * 2
    assert block_size == 12 + stride * h
    img = bytearray(tim[p + 12:p + 12 + stride * h]) + bytearray(stride * EXTRA)
    h2 = h + EXTRA
    pw = w * 4

    def put(px, py, c):
        i = py * stride + px // 2
        if px & 1:
            img[i] = (img[i] & 0x0F) | (c << 4)
        else:
            img[i] = (img[i] & 0xF0) | c

    def get(px, py):
        return (img[py * stride + px // 2] >> (4 * (px & 1))) & 15

    glyphs = load_font()
    pen = 0
    ink = set()
    for char in f'github.com/retro-trans v{version}':
        bitmap, width, advance = glyphs[char]
        for row, bits in enumerate(bitmap):
            ink.update((pen + x, TEXT_ROW + row) for x in range(width) if bits & (0x8000 >> x))
        pen += advance
    x0 = RIGHT - max(x for x, _ in ink)
    ink = {(x + x0, y) for x, y in ink}
    shadow = {(x + 1, y + 1) for x, y in ink} - ink
    assert all(0 <= px < pw and h <= py < h2 for px, py in ink | shadow)
    for px, py in shadow:
        put(px, py, SHADOW)
    for px, py in ink:
        put(px, py, INK)
    out = bytearray(tim[:p]) + struct.pack('<IHHHH', 12 + stride * h2, x, y, w, h2) + img
    for index, color in ((INK, INK_COLOR), (SHADOW, SHADOW_COLOR)):
        offset = 20 + index * 2
        assert struct.unpack_from('<H', tim, offset)[0] == 0, 'expected a spare title palette entry'
        struct.pack_into('<H', out, offset, color)
    shades = {0: '.', 1: 's', 2: '+', INK: '#', SHADOW: 's'}
    rows = [''.join(shades[get(x, y)] for x in range(pw)) for y in range(h2)]
    return bytes(out), rows


def patch_exe(exe):
    """Make the copyright polygons EXTRA rows taller. Returns (exe, records)."""
    exe = bytearray(exe)
    rec = []
    for addr, orig, delta in EXE_SITES:
        off = addr - 0x80010000 + 0x800
        w = struct.unpack_from('<I', exe, off)[0]
        assert w == orig, 'unexpected word %08X at %08X' % (w, addr)
        new = (w & 0xFFFF0000) | ((w + delta) & 0xFFFF)
        struct.pack_into('<I', exe, off, new)
        rec.append((addr, 'title credit', new))
    return bytes(exe), rec


def make_title_lz(version, outdir=None):
    raw = lzbs.decompress(open(SRC, 'rb').read())
    head, items = unpack(raw)
    items[TIM_INDEX], rows = extend_tim(items[TIM_INDEX], version)
    new = pack(head, items)
    lz = lzbs.compress(new)
    assert lzbs.decompress(lz) == new
    if outdir:
        os.makedirs(outdir, exist_ok=True)
        open(os.path.join(outdir, 'TITLE.LZ'), 'wb').write(lz)
        open(os.path.join(outdir, 'tim13.txt'), 'w').write('\n'.join(rows) + '\n')
    return lz


def build_pack_m(version, outdir):
    """PACK_M.BIN bytes with the credit in TITLE.LZ."""
    import build
    return build.stage_group('PACK_M', {'TITLE.LZ': make_title_lz(version, outdir)})


if __name__ == '__main__':
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'work', 'build', 'title')
    make_title_lz(sys.argv[1], out)
    print(open(os.path.join(out, 'tim13.txt')).read(), end='')
