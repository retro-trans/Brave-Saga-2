"""Two six-pixel English letters in one native MND 12-pixel text cell."""
import struct

from PIL import Image

from masm import assemble

BASE = 0x8000EC60  # Gap after the dialogue advances, before the prompt payload.
LIMIT = 0x8000F100
BUFFER = 0x8000F600
LOOKUP = 0x8004561C
ORIGINAL = 0x8F820004  # lw v0,4(gp)


def compact_text(text, width, *, right=False):
    """Encode two printable ASCII characters per 12-pixel MND cell."""
    if width % 2 or len(text) > width or any(not 0x20 <= ord(c) < 0x7f for c in text):
        raise ValueError(f'English menu text exceeds its {width}-character field: {text}')
    text = text.rjust(width) if right else text.ljust(width)
    encoded = bytearray()
    # The first byte in storage carries the marker so it cannot be a control.
    for first, second in zip(text[::2], text[1::2]):
        encoded.extend(b'\x40\x81' if first == second == ' ' else (ord(second) | 0x80, ord(first)))
    return bytes(encoded)


ASM = r'''
    lhu     t0, 0x24(fp)
    addiu   t2, zero, 0x80
    andi    t1, t0, 0x8080
    bne     t1, t2, stock
    srl     t1, t0, 8
    addiu   t1, t1, -0x20
    sltiu   t1, t1, 0x5f
    beqz    t1, stock
    andi    t1, t0, 0x7f
    addiu   t1, t1, -0x20
    sltiu   t1, t1, 0x5f
    beqz    t1, stock
    lw      t1, 4(gp)
    addiu   t2, zero, 12
    lbu     t1, 0xe(t1)
    nop
    bne     t1, t2, stock
    nop
    ; LoadImage may retain the previous source until the GPU queue drains.
    jal     0x8005D078
    move    a0, zero
    lhu     t0, 0x24(fp)
    la      t9, GLYPHS
    srl     t1, t0, 8
    andi    t2, t0, 0x7f
    sll     t1, t1, 3
    sll     t2, t2, 3
    addu    t1, t1, t9
    addu    t2, t2, t9
    la      t9, EXPAND
    la      t8, BUFFER
    addiu   t3, zero, 2
six_rows:
    lw      t4, -256(t1)
    lw      t5, -256(t2)
    addiu   t6, zero, 6
glyph_row:
    andi    t0, t4, 31
    andi    t7, t5, 31
    sll     t0, t0, 2
    sll     t7, t7, 2
    addu    t0, t0, t9
    addu    t7, t7, t9
    lw      a0, 0(t0)
    lw      a1, 0(t7)
    sh      a0, 0(t8)
    srl     a0, a0, 16
    sll     a2, a1, 8
    or      a2, a2, a0
    sh      a2, 2(t8)
    srl     a1, a1, 8
    sh      a1, 4(t8)
    srl     t4, t4, 5
    srl     t5, t5, 5
    addiu   t6, t6, -1
    bnez    t6, glyph_row
    addiu   t8, t8, 6
    addiu   t1, t1, 4
    addiu   t3, t3, -1
    bnez    t3, six_rows
    addiu   t2, t2, 4
    lui     v0, %hi(BUFFER)
    j       0x800457cc
    addiu   v0, v0, %lo(BUFFER)
stock:
    j       0x80045624
    lw      v0, 4(gp)
'''


def compact_glyph(rows, width):
    mask = Image.new('L', (max(width, 1), 12))
    mask.putdata([255 if row & (0x8000 >> x) else 0
                  for row in rows for x in range(mask.width)])
    if width > 5:
        mask = mask.resize((5, 12), Image.Resampling.LANCZOS)
    points = mask.load()
    return [sum(1 << x for x in range(mask.width) if points[x, y] >= 110)
            for y in range(12)]


def payload(glyphs):
    # Pack six rows in each word, with five bits of ink data per row.
    glyph_data = bytearray()
    for value in range(0x20, 0x7f):
        rows, width, _ = glyphs[chr(value)]
        rows = compact_glyph(rows, width)
        glyph_data.extend(struct.pack('<II', *[
            sum(row << (5 * i) for i, row in enumerate(rows[start:start + 6]))
            for start in (0, 6)
        ]))
    ink_data = b''.join(struct.pack('<I', sum(1 << (4 * i) for i in range(5) if n & (1 << i)))
                        for n in range(32))
    code, _ = assemble(ASM, base=BASE, symbols=dict(BUFFER=BUFFER, GLYPHS=0, EXPAND=0))
    start = BASE + len(code)
    code, _ = assemble(ASM, base=BASE, symbols=dict(
        BUFFER=BUFFER, GLYPHS=start, EXPAND=start + len(glyph_data)))
    result = code + glyph_data + ink_data
    if BASE + len(result) > LIMIT:
        raise ValueError('Menu font exceeds the resident font area')
    return bytes(result)
