"""Brave Saga's gradient and shadow for the sequel's 4bpp dialogue font."""
from masm import assemble


BASE = 0x8000F480
LIMIT = 0x8000F700
PALETTE_CALL = 0x80022130
PALETTE_UPLOAD = 0x8002245C
ROW_SHADES = (31, 31, 30, 30, 29, 28, 27, 26, 25, 24, 24, 24)
SHADOW_SHADE = 5
DIALOGUE_COLORS = (0x7FFF, 0x4210, 0x7FE0, 0x7C00, 0x03FF)


def palette_words():
    """Entries 8–15 of each stock dialogue CLUT. Entry 1 is the full ink color."""
    words = []
    for color in DIALOGUE_COLORS:
        for shade in range(30, 23, -1):
            words.append(sum(((((color >> bit) & 31) * shade + 15) // 31) << bit
                             for bit in (0, 5, 10)))
        words.append(SHADOW_SHADE * 0x421)
    return words


def payload(font):
    indices = [1 if shade == 31 else 38 - shade for shade in ROW_SHADES]
    rows = ', '.join(map(str, indices + [1]))  # Final row holds descender shadows.
    colors = ', '.join(map(str, palette_words()))
    code, labels = assemble(f'''
; a0 selects an ASCII glyph, a1 is its x in the cell, a3 points to the cell.
; Preserve a0, a1 and t7 (the caller's pen). Draw one extra row for the shadow.
styled_glyph:
    addiu   t0, a0, -0x20
    sll     t1, t0, 4
    sll     t0, t0, 3
    addu    t0, t0, t1
    la      t1, FONT
    addu    t0, t0, t1
    la      t1, ink_by_row
    addiu   t2, zero, 12
    move    t3, zero
styled_row:
    beqz    t2, row_pixels
    move    t4, zero
    lhu     t4, 0(t0)
row_pixels:
    lbu     t5, 0(t1)
    srl     t6, t3, 1
    move    t3, t4
    or      t8, t4, t6
    move    t9, a1
styled_pixel:
    beqz    t8, styled_row_end
    andi    a2, t8, 0x8000
    beqz    a2, styled_next
    andi    a2, t4, 0x8000
    srl     v0, t9, 1
    addu    v0, a3, v0
    lbu     v1, 0(v0)
    andi    t6, t9, 1
    sll     t6, t6, 2
    bnez    a2, styled_write
    move    a2, t5
    srlv    a2, v1, t6
    andi    a2, a2, 15
    bnez    a2, styled_next   ; Preserve ink from neighboring glyphs.
    addiu   a2, zero, 15
styled_write:
    addiu   at, zero, 15
    sllv    at, at, t6
    nor     at, at, zero
    and     v1, v1, at
    sllv    a2, a2, t6
    or      v1, v1, a2
    sb      v1, 0(v0)
styled_next:
    sll     t4, t4, 1
    sll     t8, t8, 1
    andi    t8, t8, 0xFFFF
    b       styled_pixel
    addiu   t9, t9, 1
styled_row_end:
    addiu   t0, t0, 2
    addiu   t1, t1, 1
    addiu   a3, a3, 8
    bnez    t2, styled_row
    addiu   t2, t2, -1
    jr      ra
    nop

dialogue_palette:
    la      t0, palette_data
    addiu   t1, a1, 16
    addiu   t2, zero, {len(DIALOGUE_COLORS)}
palette_bank:
    lw      t3, 0(t0)
    lw      t4, 4(t0)
    lw      t5, 8(t0)
    lw      t6, 12(t0)
    sw      t3, 0(t1)
    sw      t4, 4(t1)
    sw      t5, 8(t1)
    sw      t6, 12(t1)
    addiu   t0, t0, 16
    addiu   t2, t2, -1
    bnez    t2, palette_bank
    addiu   t1, t1, 32
    j       {PALETTE_UPLOAD}
    nop
ink_by_row:
    .byte   {rows}
    .align  4
palette_data:
    .half   {colors}
''', base=BASE, symbols={'FONT': font})
    if BASE + len(code) > LIMIT:
        raise ValueError('Styled font exceeds its resident code space')
    return code, labels
