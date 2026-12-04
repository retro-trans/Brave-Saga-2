"""Fast-forward combat animation through the stock battle loop."""
import struct

from font_style import BASE as STYLE_BASE, ROW_SHADES, SHADOW_SHADE
from masm import assemble


BASE = 0x8000EA00
DRAW_OT = 0x8005D66C
BUILD_MODEL_OT = 0x80039D20
PRESENT = 0x80019E3C
VSYNC = 0x8005BFCC
XA_START = 0x80022F3C
XA_STOP = 0x8001BDF8
SFX_START = 0x80022ED4
SFX_LOAD_BANK = 0x80022CDC
BATTLE_INIT = 0x8003B89C
BATTLE_CLEANUP = 0x8003D8C4
SKIPPABLE_PHASES = 0x1B7F
BATCH = 32
PROMPT_BASE = 0x8000F100
PROMPT_LIMIT = STYLE_BASE
PROMPT_TEXT = 'Press START to skip'
PROMPT_X = 12
PROMPT_Y = 10

ASM = r'''
battle_enter:
    lui     t0, %hi(battle_ticks)
    sw      zero, %lo(battle_ticks)(t0)
    addiu   t1, zero, 1
    j       BATTLE_INIT
    sb      t1, %lo(battle_active)(t0)

battle_leave:
    lui     t0, %hi(battle_ticks)
    j       BATTLE_CLEANUP
    sw      zero, %lo(battle_ticks)(t0)

battle_frame_end:
    lui     t0, 0x8020
    lbu     t1, -0x72B0(t0)      ; Phase after the stock battle update.
    lui     t0, %hi(battle_ticks)
    ori     t2, zero, PHASE_MASK ; Attack, counterattack, transitions, recovery.
    srlv    t2, t2, t1
    andi    t2, t2, 1
    beqz    t2, present          ; Results, confirmation, or scripted messages.
    nop
    lbu     t3, %lo(battle_ticks)(t0)
    lui     t1, 0x8009
    bnez    t3, advance
    nop
    lhu     t2, -0x16DA(t1)      ; Pad 1's newly pressed buttons.
    addiu   t3, zero, BATCH
    andi    t2, t2, 8            ; Start.
    beqz    t2, SHOW_PROMPT
    nop
    lbu     t1, %lo(battle_xa)(t0)
    nop
    beqz    t1, advance
    sb      zero, %lo(battle_xa)(t0)
    addiu   sp, sp, -16
    sw      ra, 12(sp)
    jal     XA_STOP              ; Request CD pause through the native XA callback.
    nop
    lw      ra, 12(sp)
    lui     t0, %hi(battle_ticks)
    addiu   t3, zero, BATCH
    addiu   sp, sp, 16
advance:
    addiu   t3, t3, -1
    bnez    t3, return
    sb      t3, %lo(battle_ticks)(t0)
    addiu   t3, zero, BATCH
    j       VSYNC
    sb      t3, %lo(battle_ticks)(t0) ; Wait without flipping the display.
present:
    j       PRESENT
    sb      zero, %lo(battle_ticks)(t0)

battle_draw:
    lui     t0, %hi(battle_ticks)
    lbu     t0, %lo(battle_ticks)(t0)
    nop
    beqz    t0, draw_normal
    nop
return:
    jr      ra
    nop
draw_normal:
    j       DRAW_OT
    nop

battle_geometry:
    lui     t0, %hi(battle_ticks)
    lbu     t0, %lo(battle_ticks)(t0)
    nop
    bnez    t0, return
    nop
    j       BUILD_MODEL_OT
    nop

battle_voice:
    la      t2, XA_START
    b       battle_audio
    addiu   t4, zero, 1
battle_effect_bank:
    la      t2, SFX_LOAD_BANK
    b       battle_audio
    move    t4, zero
battle_effect:
    la      t2, SFX_START
    move    t4, zero

battle_audio:
    lui     t0, %hi(battle_ticks)
    lbu     t1, %lo(battle_active)(t0)
    lui     t3, 0x8020
    beqz    t1, play_audio
    lbu     t3, -0x72B0(t3)
    ori     t1, zero, PHASE_MASK
    srlv    t1, t1, t3
    andi    t1, t1, 1
    beqz    t1, play_audio       ; Keep scripted dialogue and results audio.
    lbu     t3, %lo(battle_ticks)(t0)
    nop
    bnez    t3, return
    nop
play_audio:
    beqz    t4, forward_audio
    nop
    sb      t1, %lo(battle_xa)(t0)
forward_audio:
    jr      t2
    nop

battle_ticks:
    .byte   0
battle_active:
    .byte   0
battle_xa:
    .byte   0
    .byte   0
'''


def payload():
    return assemble(ASM, base=BASE, symbols=dict(
        BATCH=BATCH, DRAW_OT=DRAW_OT, BUILD_MODEL_OT=BUILD_MODEL_OT, PRESENT=PRESENT, VSYNC=VSYNC,
        PHASE_MASK=SKIPPABLE_PHASES, XA_START=XA_START, XA_STOP=XA_STOP,
        SFX_START=SFX_START, SFX_LOAD_BANK=SFX_LOAD_BANK,
        BATTLE_INIT=BATTLE_INIT, BATTLE_CLEANUP=BATTLE_CLEANUP,
        SHOW_PROMPT=PROMPT_BASE))


def prompt_spans(glyphs):
    """Convert the existing proportional glyphs and offset shadow into horizontal runs."""
    pen = PROMPT_X
    ink = set()
    for char in PROMPT_TEXT:
        rows, width, advance = glyphs[char]
        for y, row in enumerate(rows):
            ink.update((pen + x, y) for x in range(width) if row & (0x8000 >> x))
        pen += advance
    shadow = {(x + 1, y + 1) for x, y in ink} - ink

    spans = []
    for color, pixels in enumerate((shadow, ink)):
        for x, y in sorted(pixels, key=lambda point: (point[1], point[0])):
            if (x - 1, y) in pixels:
                continue
            width = 1
            while (x + width, y) in pixels:
                width += 1
            if x > 127 or y > 15 or width > 15:
                raise ValueError('Battle prompt exceeds packed span dimensions')
            spans.append(x | y << 7 | width << 11 | color << 15)
    return spans


def prompt_payload(glyphs):
    """Draw the gradient and shadow with native untextured GPU rectangles."""
    spans = prompt_spans(glyphs)
    # One DMA tag and three GP0 words per rectangle, plus a terminal tag.
    stack_size = (0x20 + 16 * len(spans) + 7) & ~7
    row_colors = ', '.join(str(0x60000000 | shade * 0x080808) for shade in ROW_SHADES)
    code, _ = assemble(f'''
        addiu   sp, sp, -FRAME
        sw      ra, FRAME - 4(sp)
        addiu   a0, sp, 0x10
        move    t0, a0
        la      t1, spans
        la      t8, ink_by_row
        addiu   t6, zero, COUNT
        li      t7, 0x00FFFFFF
    span:
        lhu     t2, 0(t1)
        addiu   t1, t1, 2
        addiu   t3, t0, 16
        and     t3, t3, t7
        lui     t4, 0x0300
        or      t3, t3, t4
        sw      t3, 0(t0)
        andi    t3, t2, 0x7F
        srl     t4, t2, 7
        andi    t4, t4, 0xF
        andi    t5, t2, 0x8000
        beqz    t5, shadow_color
        sll     t5, t4, 2
        addu    t5, t8, t5
        lw      t5, 0(t5)
        b       color_ready
        nop
    shadow_color:
        li      t5, SHADOW_COLOR
    color_ready:
        sw      t5, 4(t0)
        addiu   t4, t4, TOP
        sll     t4, t4, 16
        or      t3, t3, t4
        sw      t3, 8(t0)
        srl     t3, t2, 11
        andi    t3, t3, 0xF
        lui     t4, 1
        or      t3, t3, t4
        sw      t3, 12(t0)
        addiu   t6, t6, -1
        bnez    t6, span
        addiu   t0, t0, 16
        jal     DRAW_OT
        sw      t7, 0(t0)
        jal     DRAW_SYNC
        move    a0, zero
        lw      ra, FRAME - 4(sp)
        addiu   sp, sp, FRAME
        j       PRESENT
        move    a0, zero
    ink_by_row:
        .word   {row_colors}
    spans:
    ''', base=PROMPT_BASE, symbols=dict(FRAME=stack_size, COUNT=len(spans),
                                      TOP=PROMPT_Y, DRAW_OT=DRAW_OT, DRAW_SYNC=0x8005D078,
                                      SHADOW_COLOR=0x60000000 | SHADOW_SHADE * 0x080808,
                                      PRESENT=PRESENT))
    data = code + struct.pack('<%dH' % len(spans), *spans)
    data += bytes(-len(data) % 4)
    if PROMPT_BASE + len(data) > PROMPT_LIMIT:
        raise ValueError('Battle prompt exceeds its resident RAM budget')
    return data


def hooks(labels):
    def jal(target):
        return 0x0C000000 | ((target >> 2) & 0x3FFFFFF)

    yield 0x8003EA44, jal(PRESENT), jal(labels['battle_frame_end']), 'battle frame timing'
    for site in (0x8003D4F0, 0x8003EA2C):
        yield site, jal(DRAW_OT), jal(labels['battle_draw']), 'battle ordering-table draw'
    yield 0x8003D4D8, jal(BUILD_MODEL_OT), jal(labels['battle_geometry']), 'omit hidden battle geometry'
    yield 0x8003E828, jal(BATTLE_INIT), jal(labels['battle_enter']), 'initialize battle skip state'
    yield 0x8003EA8C, jal(BATTLE_CLEANUP), jal(labels['battle_leave']), 'clear battle skip state'
    for site in (0x8001EAF8, 0x8004669C):
        yield site, jal(XA_START), jal(labels['battle_voice']), 'skip battle XA voice cue'
    for site in (0x8001EA78, 0x80046544):
        yield site, jal(SFX_START), jal(labels['battle_effect']), 'skip battle sound effect cue'
    # The script still polls the native bank loader, including any in-flight load.
    yield 0x8001EA18, jal(SFX_LOAD_BANK), jal(labels['battle_effect_bank']), 'skip battle sound effect bank load'
