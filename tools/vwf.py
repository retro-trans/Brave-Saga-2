"""Variable-width font (VWF) for Brave Saga 2's dialogue window (ported from Brave Saga 1).

How the game draws a message (renderer 0x80021D0C, window struct 0x801F7DE4):
  every glyph is one 12x12 SPRT from a 4-line x 24-column sprite grid at
  0x801F7E04 (0x14 bytes each). For each glyph the 1bpp font is rasterised
  (0x80022320) into a 16x12 4bpp cell buffer (0x801F7D60, 8 bytes per row) and
  uploaded with LoadImage to that sprite's own 16 px wide texture cell. The
  patch uploads one extra row to keep the bottom of the English font's shadow.

The VWF hook (at 0x80021E78, the 'single byte or FA..FF prefix?' test) packs as
many English glyphs as fit into one 16 px cell, then moves the cell's sprite to
a pixel cursor (line start x + cursor) and widens it to 16. Line breaks come
from the script (F8 1C), wrapped offline by the build (3 lines x 276 px).

Encoding (script bytes):
  0x20..0x7E   English (ASCII) -> Fusion Pixel 12px Proportional Latin
  everything else unchanged (0x00..0x1F and 0x7F..0xF1 original 1-byte glyphs,
  FA..FF xx original 2-byte glyphs, F6..F9 control codes).
  NOTE: original 1-byte glyphs 0x20..0x7E (kana) can no longer be shown by the
  dialogue renderer; every event message is therefore written in English.

The boot stub copies resident code to 0x8000E800 and the 16-bit glyph bitmaps
to 0x8000C000 (see docs/VWF.md). It runs at the EXE entry
(0x80019C38) before the game clears its BSS. The EXE has almost no BSS inside
the file, so the build appends the stub and payload to the EXE (t_size grows);
they load at 0x8007A800.., inside the BSS range that the game clears right after.
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from masm import assemble   # noqa: E402
import battle_skip          # noqa: E402
import font_style           # noqa: E402
import menu_font            # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_JSON = os.path.join(ROOT, 'tools', 'fonts', 'fusion-pixel-12px.json')

EXE_BASE = 0x80010000
ENTRY = 0x80019C38              # lui a0,0x8008 ; addiu a0,a0,-0x5c30 (BSS clear start 0x8007A3D0)
ENTRY_RET = 0x80019C40
FLUSHCACHE = 0x8005862C         # BIOS A(44h) stub in the EXE
ORIG_TEXT_END = 0x8007A800      # end of the original EXE text (t_addr + t_size)
STUB = 0x8007A800               # appended to the EXE (inside BSS, cleared at boot)
PAYLOAD_SRC = 0x8007A900

KBASE = 0x8000E800              # resident code (kernel RAM, observed free)
CURSOR = 0x8000EBF0             # dialogue pixel cursor (word)
WIDTHS = 0x8000EC00             # 96 advance bytes for 0x20..0x7F
FONT = 0x8000C000               # 96 glyphs x 12 rows, halfwords (bit 15 = left)
FONT_LIMIT = 0x8000D000         # debugger scratch starts here

DLG_HOOK = 0x80021E78           # bltz t2,0x80021e98 (delay slot 0x80021E7C addiu t2,zero,0x100)
DLG_HOOK_ORIG = 0x05400007
DLG_RET = 0x80021EA8            # after 'jal rasterise' in the renderer
RASTER = 0x80022320             # (glyph a0, buf a1, colour a2)
CELLBUF = 0x801F7D60
SPRITES = 0x801F7E04

def load_font(path=FONT_JSON):
    """Return {char: (12 row masks, ink width, advance)} from the Latin strike."""
    with open(path, encoding='utf-8') as file:
        source = json.load(file)['glyphs']
    glyphs = {}
    for char, (advance, rows) in source.items():
        width = max(len(row.rstrip('0')) for row in rows)
        if len(rows) != 12 or any(len(row) > 16 for row in rows) or not 0 <= width < advance <= 16:
            raise ValueError(f'Glyph {char!r} does not fit the dialogue cell and shadow')
        masks = tuple(int(row.ljust(16, '0'), 2) for row in rows)
        glyphs[char] = (masks, width, advance)
    return glyphs


def font_tables(glyphs):
    widths = bytearray(96)
    font = bytearray(96 * 24)
    for c in range(0x20, 0x7F):
        g = glyphs.get(chr(c))
        if g is None:
            continue
        rows, width, adv = g
        if not 0 <= width < adv <= 16:
            raise ValueError(f'Glyph {chr(c)!r} has no room for its one-pixel shadow')
        widths[c - 0x20] = adv
        struct.pack_into('<12H', font, (c - 0x20) * 24, *rows)
    assert FONT + len(font) <= FONT_LIMIT
    return bytes(widths), bytes(font)


def text_width(s, glyphs=None):
    """Pixel width of an English string as the dialogue hook lays it out."""
    glyphs = glyphs or load_font()
    w = 0
    for ch in s:
        g = glyphs.get(ch)
        w += g[2] if g else 12
    return w


DLG_ASM = r'''
; entry from 0x80021E78: a0 = text byte just read, s0 = window, 0x1C(s0) = text ptr after it
vwf_dlg:
    sltiu   t2, a0, 0x20
    bnez    t2, orig
    sltiu   t2, a0, 0x7F
    beqz    t2, orig
    nop
    ; ---- English: pack glyphs into the 16 px cell buffer ----
    la      t4, CELLBUF
    li      t5, 26
    move    t6, t4
clr:
    sw      zero, 0(t6)
    addiu   t5, t5, -1
    bnez    t5, clr
    addiu   t6, t6, 4
    move    t7, zero                ; px
glyph:
    la      a3, CELLBUF
    jal     STYLED_GLYPH
    move    a1, t7
    ; px += advance(a0)
    la      t5, WIDTHS
    addu    t5, t5, a0
    lbu     t6, -0x20(t5)
    nop
    addu    t7, t7, t6
    ; peek the next byte: pack it too if it is English and still fits
    lw      t0, 0x1C(s0)
    nop
    lbu     a0, 0(t0)
    nop
    sltiu   t2, a0, 0x20
    bnez    t2, place
    sltiu   t2, a0, 0x7F
    beqz    t2, place
    la      t5, WIDTHS
    addu    t5, t5, a0
    lbu     t6, -0x20(t5)
    nop
    addu    t6, t6, t7
    sltiu   t2, t6, 17
    beqz    t2, place
    addiu   t0, t0, 1
    b       glyph
    sw      t0, 0x1C(s0)
orig:
    ; original single / two byte glyph (same as 0x80021E74..0x80021EA4)
    addiu   t2, a0, -0xFA
    bltz    t2, orig1
    li      t2, 0x100
    subu    t2, t2, a0
    sll     t2, t2, 8
    lw      t0, 0x1C(s0)
    nop
    lbu     a0, 0(t0)
    addiu   t0, t0, 1
    or      a0, a0, t2
    sw      t0, 0x1C(s0)
orig1:
    la      a1, CELLBUF
    sw      zero, 0x60(a1)           ; Retail rasterizer writes the first 12 rows.
    sw      zero, 0x64(a1)
    jal     RASTER
    li      a2, 1
    li      t7, 12
place:
    ; cursor: reset at column 0 of a line
    lbu     t1, 9(s0)               ; col
    la      t3, CURSOR
    lw      t2, 0(t3)
    bnez    t1, havecur
    nop
    move    t2, zero
havecur:
    lbu     t0, 8(s0)               ; line
    sll     t4, t0, 3
    sll     t5, t0, 4
    addu    t4, t4, t5              ; line*24
    sll     t5, t4, 2
    sll     t4, t4, 4
    addu    t4, t4, t5              ; *0x14
    la      t5, SPRITES
    addu    t4, t4, t5              ; line's first sprite
    sll     t5, t1, 2
    sll     t6, t1, 4
    addu    t5, t5, t6              ; col*0x14
    addu    t5, t5, t4              ; this sprite
    lh      t6, 8(t4)
    nop
    addu    t6, t6, t2
    sh      t6, 8(t5)
    li      t6, 16
    sh      t6, 0x10(t5)
    li      t6, 13
    sh      t6, 0x12(t5)
    addu    t2, t2, t7
    sw      t2, 0(t3)
    j       DLG_RET
    nop
'''

STUB_ASM = r'''
stub:
    la      t0, PAYLOAD_SRC
    la      t1, KBASE
    la      t2, PAYLOAD_END
copy:
    lw      t3, 0(t0)
    addiu   t0, t0, 4
    sw      t3, 0(t1)
    bne     t0, t2, copy
    addiu   t1, t1, 4
    la      t1, FONT
    la      t2, FONT_END
copy_font:
    lw      t3, 0(t0)
    addiu   t0, t0, 4
    sw      t3, 0(t1)
    bne     t0, t2, copy_font
    addiu   t1, t1, 4
    jal     FLUSHCACHE
    nop
    lui     a0, 0x8008
    j       ENTRY_RET
    addiu   a0, a0, -0x5C30
'''


def build_payload(glyphs=None):
    glyphs = glyphs or load_font()
    widths, _ = font_tables(glyphs)
    style, style_labels = font_style.payload(FONT)
    sym = dict(CELLBUF=CELLBUF, WIDTHS=WIDTHS, CURSOR=CURSOR, SPRITES=SPRITES,
               RASTER=RASTER, DLG_RET=DLG_RET, STYLED_GLYPH=style_labels['styled_glyph'])
    code, labels = assemble(DLG_ASM, base=KBASE, symbols=sym)
    assert KBASE + len(code) <= battle_skip.BASE, hex(KBASE + len(code))
    battle_code, battle_labels = battle_skip.payload()
    assert battle_skip.BASE + len(battle_code) <= CURSOR
    img = bytearray(battle_skip.PROMPT_BASE - KBASE)
    img[0:len(code)] = code
    offset = battle_skip.BASE - KBASE
    img[offset:offset + len(battle_code)] = battle_code
    img[WIDTHS - KBASE:WIDTHS - KBASE + 96] = widths
    menu = menu_font.payload(glyphs)
    offset = menu_font.BASE - KBASE
    img[offset:offset + len(menu)] = menu
    labels.update({key: val for key, val in battle_labels.items() if key.startswith('battle_')})
    labels.update(style_labels)
    img.extend(battle_skip.prompt_payload(glyphs))
    assert KBASE + len(img) <= font_style.BASE
    img.extend(bytes(font_style.BASE - KBASE - len(img)))
    img.extend(style)
    assert KBASE + len(img) <= menu_font.BUFFER
    return bytes(img), labels


def j(target):
    return 0x08000000 | ((target >> 2) & 0x3FFFFFF)


def patch_exe(exe, glyphs=None, extra=()):
    """Return patched EXE bytes and a list of (addr, len, what) patch records.

    extra: [(asm_or_bytes...)] reserved for later UI hooks."""
    exe = bytearray(exe)
    rec = []
    t_addr, t_size = struct.unpack_from('<II', exe, 0x18)
    assert t_addr == EXE_BASE and t_addr + t_size == ORIG_TEXT_END, 'unexpected EXE layout'

    glyphs = glyphs or load_font()
    payload, labels = build_payload(glyphs)
    _, font = font_tables(glyphs)
    font_source = PAYLOAD_SRC + len(payload)
    pend = font_source + len(font)
    stub, _ = assemble(STUB_ASM, base=STUB, symbols=dict(
        PAYLOAD_SRC=PAYLOAD_SRC, PAYLOAD_END=font_source, KBASE=KBASE,
        FONT=FONT, FONT_END=pend, FLUSHCACHE=FLUSHCACHE,
        ENTRY_RET=ENTRY_RET))
    assert STUB + len(stub) <= PAYLOAD_SRC
    new_end = (pend + 0x7FF) & ~0x7FF
    exe += bytes(1) * (new_end - EXE_BASE + 0x800 - len(exe))
    struct.pack_into('<I', exe, 0x1C, new_end - EXE_BASE)

    def put(addr, data, what):
        o = addr - EXE_BASE + 0x800
        exe[o:o + len(data)] = data
        rec.append((addr, len(data), what))

    put(STUB, stub, 'boot stub (appended, t_size 0x%X)' % (new_end - EXE_BASE))
    put(PAYLOAD_SRC, payload, 'resident payload -> 0x%08X' % KBASE)
    put(font_source, font, 'Fusion Pixel glyphs -> 0x%08X' % FONT)
    o = ENTRY - EXE_BASE + 0x800
    assert struct.unpack_from('<II', exe, o) == (0x3C048008, 0x2484A3D0), 'entry changed'
    put(ENTRY, struct.pack('<II', j(STUB), 0), 'entry -> boot stub')
    o = DLG_HOOK - EXE_BASE + 0x800
    assert struct.unpack_from('<I', exe, o)[0] == DLG_HOOK_ORIG, 'dialogue hook site changed'
    put(DLG_HOOK, struct.pack('<I', j(labels['vwf_dlg'])), 'dialogue VWF hook')
    o = menu_font.LOOKUP - EXE_BASE + 0x800
    if struct.unpack_from('<I', exe, o)[0] != menu_font.ORIGINAL:
        raise ValueError('Unexpected native menu font lookup')
    put(menu_font.LOOKUP, struct.pack('<I', j(menu_font.BASE)), 'compact Library text cells')
    for address, original, replacement, description in (
        (font_style.PALETTE_CALL, j(font_style.PALETTE_UPLOAD) | 0x04000000,
         j(labels['dialogue_palette']) | 0x04000000, 'dialogue gradient and shadow CLUTs'),
        (0x80021F60, 0x3C08000C, 0x3C08000D, 'upload 13 dialogue rows including bottom shadow'),
    ):
        offset = address - EXE_BASE + 0x800
        if struct.unpack_from('<I', exe, offset)[0] != original:
            raise ValueError(f'Unexpected dialogue instruction at {address:08X}')
        put(address, struct.pack('<I', replacement), description)
    for address, original, replacement, description in battle_skip.hooks(labels):
        offset = address - EXE_BASE + 0x800
        if struct.unpack_from('<I', exe, offset)[0] != original:
            raise ValueError('Unexpected battle hook at 0x%08X' % address)
        put(address, struct.pack('<I', replacement), description)
    return bytes(exe), rec


if __name__ == '__main__':
    g = load_font()
    payload, labels = build_payload(g)
    print('font %d glyphs' % len(g))
    for k in sorted(labels, key=labels.get):
        print('  %-10s %08X' % (k, labels[k]))
