"""Localize the stock 4-bit textures used by the tactical battle interface."""
import json
import struct
import unicodedata
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import grp
import lzbs
import prologue_card
import save_prompts
import uitext
import vwf

TRANSLATION = prologue_card.ROOT / 'work' / 'translation' / 'en' / 'battle-ui' / 'ui.en.json'
TURN_SIZE = 251 * 8 * 32
RUMBLE_SPRITE = 0x2460C  # File offset of the system menu's (u, v, width, height) record.
RUMBLE_WIDTH = 48

# These 3x5 capitals keep the pair of letters readable inside an 8x8 cell.
AFFINITY_LETTERS = {
    '-': (0, 0, 7, 0, 0), 'A': (2, 5, 7, 5, 5), 'D': (6, 5, 5, 5, 6),
    'E': (7, 4, 6, 4, 7), 'F': (7, 4, 6, 4, 4), 'I': (7, 2, 2, 2, 7),
    'K': (5, 5, 6, 5, 5), 'L': (4, 4, 4, 4, 7), 'R': (6, 5, 6, 5, 5),
    'T': (7, 2, 2, 2, 2), 'W': (5, 5, 7, 7, 5),
}

# The battle map's 8-pixel HUD retains six full rows for these capitals and
# reserves the other two rows for an outline.
HUD_LETTERS = {
    'A': (2, 5, 5, 7, 5, 5), 'C': (7, 4, 4, 4, 4, 7),
    'K': (5, 5, 6, 6, 5, 5), 'R': (6, 5, 5, 6, 5, 5),
    'T': (7, 2, 2, 2, 2, 2),
}

# Native-size capitals for the turn gauge and the deployment roster. Each
# tuple contains six rows and uses the highest occupied bit as its left edge.
TURN_LETTERS = {
    'A': (6, 9, 9, 15, 9, 9), 'B': (14, 9, 14, 9, 9, 14),
    'C': (7, 8, 8, 8, 8, 7), 'D': (14, 9, 9, 9, 9, 14),
    'E': (15, 8, 14, 8, 8, 15), 'F': (15, 8, 14, 8, 8, 8),
    'G': (7, 8, 8, 11, 9, 7), 'H': (9, 9, 15, 9, 9, 9),
    'I': (7, 2, 2, 2, 2, 7), 'J': (3, 1, 1, 1, 5, 2),
    'K': (9, 10, 12, 10, 9, 9), 'L': (8, 8, 8, 8, 8, 15),
    'M': (17, 27, 21, 17, 17, 17), 'N': (9, 13, 13, 11, 11, 9),
    'O': (6, 9, 9, 9, 9, 6), 'P': (14, 9, 9, 14, 8, 8),
    'Q': (6, 9, 9, 9, 11, 7), 'R': (14, 9, 9, 14, 10, 9),
    'S': (7, 8, 6, 1, 1, 14), 'T': (7, 2, 2, 2, 2, 2),
    'U': (9, 9, 9, 9, 9, 6), 'V': (9, 9, 9, 9, 6, 6),
    'W': (17, 17, 17, 21, 27, 17), 'X': (9, 9, 6, 6, 9, 9),
    'Y': (5, 5, 5, 2, 2, 2), 'Z': (15, 1, 2, 4, 8, 15),
    '0': (6, 9, 11, 13, 9, 6), '1': (2, 6, 2, 2, 2, 7),
    '2': (6, 9, 1, 6, 8, 15), '3': (14, 1, 6, 1, 1, 14),
    '4': (2, 6, 10, 15, 2, 2), '5': (15, 8, 14, 1, 1, 14),
    '6': (7, 8, 14, 9, 9, 6), '7': (15, 1, 2, 2, 4, 4),
    '8': (6, 9, 6, 9, 9, 6), '9': (6, 9, 9, 7, 1, 14),
    ' ': (0, 0, 0, 0, 0, 0), '-': (0, 0, 7, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 1), "'": (1, 1, 0, 0, 0, 0),
    '(': (1, 2, 2, 2, 2, 1), ')': (2, 1, 1, 1, 1, 2),
}

# The longest names use a narrower strike with the same six-row baseline.
NARROW_TURN_LETTERS = {
    **TURN_LETTERS,
    **HUD_LETTERS,
    'B': (6, 5, 6, 5, 5, 6), 'D': (6, 5, 5, 5, 5, 6),
    'E': (7, 4, 6, 4, 4, 7), 'F': (7, 4, 6, 4, 4, 4),
    'G': (7, 4, 4, 5, 5, 7), 'H': (5, 5, 7, 5, 5, 5),
    'L': (4, 4, 4, 4, 4, 7), 'M': (5, 7, 7, 5, 5, 5),
    'N': (5, 7, 7, 7, 5, 5), 'O': (7, 5, 5, 5, 5, 7),
    'P': (6, 5, 5, 6, 4, 4), 'Q': (7, 5, 5, 5, 7, 1),
    'S': (7, 4, 7, 1, 1, 7), 'U': (5, 5, 5, 5, 5, 7),
    'V': (5, 5, 5, 5, 5, 2), 'W': (5, 5, 5, 7, 7, 5),
    'X': (5, 5, 2, 2, 5, 5), 'Z': (7, 1, 2, 2, 4, 7),
    '0': (7, 5, 5, 5, 5, 7), '2': (7, 1, 7, 4, 4, 7),
    '3': (7, 1, 7, 1, 1, 7), '4': (5, 5, 7, 1, 1, 1),
    '5': (7, 4, 7, 1, 1, 7), '6': (7, 4, 7, 5, 5, 7),
    '7': (7, 1, 2, 2, 4, 4), '8': (7, 5, 7, 5, 5, 7),
    '9': (7, 5, 7, 1, 1, 7),
}


def unpack(data, width, height):
    packed = np.frombuffer(data, dtype=np.uint8).reshape(height, width // 2)
    return np.stack((packed & 15, packed >> 4), axis=-1).reshape(height, width)


def pack(pixels):
    return (pixels[:, ::2] | pixels[:, 1::2] << 4).tobytes()


def compress(data):
    encoded = lzbs.compress(data, max_chain=96)
    if lzbs.decompress(encoded) != data:
        raise ValueError('Battle texture failed its compression round trip')
    return encoded


def fit(mask, width, height):
    scale = min(1, height / mask.height)
    size = (min(width, max(1, round(mask.width * scale))), min(height, mask.height))
    if mask.size != size:
        mask = mask.resize(size, Image.Resampling.LANCZOS)
    return mask


def fusion(text, glyphs, width, height):
    return fit(save_prompts.bitmap(text, glyphs), width, height)


def display(text, size):
    font = ImageFont.truetype(str(prologue_card.FONT), size)
    if prologue_card.FONT.name.casefold() == 'bahnschrift.ttf':
        font.set_variation_by_name('Bold')
    left, top, right, bottom = font.getbbox(text)
    mask = Image.new('L', (right - left, bottom - top))
    ImageDraw.Draw(mask).text((-left, -top), text, fill=255, font=font)
    return mask.crop(mask.getbbox())


def paint(region, mask, x, y, fill, shade=None, direction='outline'):
    height, width = region.shape
    if x < 0 or y < 0 or x + mask.width > width or y + mask.height > height:
        raise ValueError('Battle label exceeds its native sprite')
    layer = Image.new('L', (width, height))
    layer.paste(mask, (x, y))
    if shade is not None:
        if direction == 'outline':
            shadow = layer.filter(ImageFilter.MaxFilter(3))
        else:
            shadow = Image.new('L', layer.size)
            shadow.paste(layer, (1, 1))
        region[np.asarray(shadow) >= 115] = shade
    region[np.asarray(layer) >= 115] = fill


def draw_hud_label(region, label, fill, outline, spacing=1):
    word = label.upper()
    stride = 3 + spacing
    width = stride * len(word) - spacing
    bitmap = np.zeros((6, width), dtype=np.uint8)
    for i, char in enumerate(word):
        rows = np.array(HUD_LETTERS[char], dtype=np.uint8)
        bitmap[:, i * stride:i * stride + 3] = ((rows[:, None] & [4, 2, 1]) != 0) * 255
    region[:] = 0
    paint(region, Image.fromarray(bitmap), (region.shape[1] - width) // 2, 1, fill, outline)


def draw_affinity(region, label):
    region[:] = 0
    mask = np.zeros((5, 7), dtype=np.uint8)
    for i, char in enumerate(label):
        rows = np.array(AFFINITY_LETTERS[char])
        mask[:, i * 4:i * 4 + 3] = ((rows[:, None] & [4, 2, 1]) != 0) * 255
    paint(region, Image.fromarray(mask), 0, 1, 1, 2, 'offset')


def plate(region, text, glyphs, centered=True, *, align_baseline=False):
    if not np.isin(region, range(1, 10)).all():
        raise ValueError('Unexpected command panel palette')
    region[region < 8] = 8
    if align_baseline:
        mask = fit(save_prompts.bitmap(text, glyphs, keep_rows=True), region.shape[1] - 4, 12)
    else:
        mask = fusion(text, glyphs, region.shape[1] - 6, region.shape[0] - 6)
    x = (region.shape[1] - mask.width) // 2 if centered else 3
    paint(region, mask, x, (region.shape[0] - mask.height) // 2, 1, 7)


def render_commands(data, text, glyphs):
    raw = lzbs.decompress(data)
    pixels = unpack(raw[0x200:], 256, 256)
    for i, label in enumerate(text['map_commands']):
        top = 72 + i * 16
        plate(pixels[top:top + 16, :48], label, glyphs, align_baseline=True)
    for i, label in enumerate(text['status_commands']):
        top = 32 + i * 16
        plate(pixels[top:top + 16, 104:160], label, glyphs, align_baseline=True)
    plate(pixels[112:128, 176:232], text['combine_transform'], glyphs)

    # The map HUD uses CLUT 1, where color 2 is bright and color 1 is dark.
    draw_hud_label(pixels[56:64, :24], text['hud_affinity'], 2, 1, spacing=2)

    remaining = pixels[232:256, :48]
    remaining[:] = 0
    mask = fit(display(text['remaining'], 31), 43, 19)
    x = (48 - mask.width) // 2
    paint(remaining, mask, x + 1, 3, 2, 2)
    paint(remaining, mask, x, 2, 15, 4)
    for i, value in enumerate(np.linspace(15, 8, mask.height, dtype=np.uint8), 2):
        remaining[i, remaining[i] == 15] = value
    return compress(raw[:0x200] + pack(pixels))


def turn_name_mask(name, *, narrow=False):
    letters = NARROW_TURN_LETTERS if narrow else TURN_LETTERS
    glyphs = [letters[char] for char in name]
    widths = [max(2, max(rows).bit_length()) for rows in glyphs]
    width = sum(widths) + len(widths) - 1
    pixels = np.zeros((6, width), dtype=np.uint8)
    x = 0
    for rows, w in zip(glyphs, widths):
        bits = 1 << np.arange(w - 1, -1, -1)
        pixels[:, x:x + w] = ((np.array(rows)[:, None] & bits) != 0) * 255
        x += w + 1
    return Image.fromarray(pixels)


def turn_plates(raw, text):
    names = json.loads(Path(uitext.GLOSS).read_text(encoding='utf-8'))['units']
    if len(names) * 256 != len(raw):
        raise ValueError('Unexpected turn-gauge nameplate count')
    pixels = unpack(raw, 64, len(names) * 8)
    for slot in names:
        index = slot['id']
        entry = names[text['turn_name_aliases'].get(str(index), index)]
        if not entry['en'] or unicodedata.normalize('NFKC', entry['ja']).casefold() == entry['en'].casefold():
            continue
        name = entry['en'].upper().replace('’', "'")
        mask = turn_name_mask(name)
        if mask.width > 51:
            mask = turn_name_mask(name, narrow=True)
        if mask.width > 51:
            mask = turn_name_mask(uitext.ABBR.get(entry['id'], name), narrow=True)
        if mask.width > 51:
            raise ValueError(f'Turn-gauge name for unit {index} exceeds its texture cell')
        tile = pixels[index * 8:index * 8 + 8]
        ink = np.unique(tile[tile > 2])
        if len(ink) != 1 or ink[0] not in (4, 5) or not np.all(np.any(tile, axis=1)):
            raise ValueError(f'Unexpected turn-gauge palette for unit {index}')
        right = 64 - np.argmax(tile[:, ::-1] != 0, axis=1)
        left = 52 - mask.width
        tile[:] = 0
        for y, stop in enumerate(right):
            tile[y, left:stop] = 2
        paint(tile, mask, left + 2, 1, ink[0])
    return pack(pixels)


def render_stats(data, text, glyphs):
    raw = lzbs.decompress(data)
    if struct.unpack_from('<4I', raw) != (0x10, 0x150, 0x2950, 0x4950):
        raise ValueError('Unexpected battle status atlas layout')
    pixels = unpack(raw[0x150:0x2950], 256, 80)
    for x, y, width, label in text['stats']:
        region = pixels[y:y + 8, x:x + width]
        if (x, y) in ((176, 0), (24, 8)):
            draw_hud_label(region, label, 1, 2)
            continue
        region[:] = 0
        mask = fusion(label, glyphs, width - 1, 7)
        paint(region, mask, 0, 0, 1, 2, 'offset')
    for i, label in enumerate(text['affinities']):
        x = 120 + i * 8
        draw_affinity(pixels[8:16, x:x + 8], label)
    return compress(raw[:0x150] + pack(pixels) + raw[0x2950:0x4950]
                    + turn_plates(raw[0x4950:], text))


def render_deployment(data, text, glyphs):
    raw = lzbs.decompress(data)
    names = 0x2c
    page = names + TURN_SIZE + 0x200
    if struct.unpack_from('<3I', raw) != (0xc, names, names + TURN_SIZE):
        raise ValueError('Unexpected unit deployment atlas layout')
    pixels = unpack(raw[page:], 256, 32)
    for x, y, width, label in zip((48, 112, 160, 160, 192, 192, 0, 80),
                                  (0, 0, 0, 8, 0, 8, 16, 16),
                                  (48, 40, 24, 24, 40, 40, 80, 152),
                                  (*text['deploy'][:5], *text['deploy'][4:])):
        height = 16 if y == 16 else 8
        region = pixels[y:y + height, x:x + width]
        region[:] = 0
        mask = fusion(label, glyphs, width - 2, height - 1)
        if x == 0:
            mask = fit(display(label, 18), width - 4, height - 3)
        paint(region, mask, 0 if x else 1, (height - mask.height) // 2,
              1, (12 if x == 0 else 4) if x != 80 else None, 'offset')
    return compress(raw[:names] + turn_plates(raw[names:names + TURN_SIZE], text)
                    + raw[names + TURN_SIZE:page] + pack(pixels))


def render_system(data, text, glyphs):
    pixels = unpack(data[32:], 240, 128)
    for y, width, label in zip((8, 24, 40, 56), (48, RUMBLE_WIDTH, 64, 96), text['system'][:4]):
        plate(pixels[y:y + 16, 8:8 + width], label, glyphs, centered=False, align_baseline=True)
    for y in (24, 40):
        for x, label in zip((104, 144), text['system_toggles']):
            plate(pixels[y:y + 16, x:x + 32], label, glyphs, align_baseline=True)
    plate(pixels[80:104, :], text['system'][4], glyphs)
    return data[:32] + pack(pixels)


def patch_exe(exe):
    start = RUMBLE_SPRITE
    if exe[start:start + 4] != bytes((8, 24, 32, 16)):
        raise ValueError('Unexpected System menu Rumble sprite rectangle')
    width = start + 2
    return exe[:width] + bytes((RUMBLE_WIDTH,)) + exe[width + 1:]


def render_rewards(data, text, glyphs):
    raw = lzbs.decompress(data)
    pixels = unpack(raw[0x200:], 256, 256)
    exp, gained, *stats = text['rewards']
    region = pixels[96:120, :72]
    region[:] = 0
    mask = fit(display(exp, 24), 68, 20)
    paint(region, mask, 2, (24 - mask.height) // 2, 1, 6)

    mask = fit(display(gained, 24), 44, 20)
    for x, y in ((120, 96), (96, 120)):
        region = pixels[y:y + 24, x:x + 48]
        region[:] = 0
        paint(region, mask, 2, (24 - mask.height) // 2, 1, 6)
    for y, label in zip((192, 208, 224, 240), stats):
        region = pixels[y:y + 16, :48]
        region[:] = 0
        mask = fusion(label, glyphs, 45, 12)
        paint(region, mask, 2, (16 - mask.height) // 2, 1, 6)
    return compress(raw[:0x200] + pack(pixels))


def render_objective(data, heading, lines, glyphs):
    if struct.unpack_from('<3I', data) != (12, 16, 48):
        raise ValueError('Unexpected victory card layout')
    width_words, height = struct.unpack_from('<2H', data, 12)
    width = width_words * 4
    if width != 256 or height not in (80, 112) or len(lzbs.decompress(data[48:])) != width * height // 2:
        raise ValueError('Unexpected victory card dimensions')
    pixels = np.zeros((height, width), dtype=np.uint8)
    paint(pixels, fusion(heading, glyphs, 150, 12), 6, 4, 1, 13, 'offset')

    size = {1: 43, 2: 32, 3: 28}[len(lines)]
    pitch = {1: 42, 2: 26, 3: 24}[len(lines)]
    masks = [fit(display(line, size), width - 14, pitch - 3) for line in lines]
    for row, mask in enumerate(masks):
        x = (width - mask.width) // 2
        y = 18 + (height - 20 - len(lines) * pitch) // 2 + row * pitch + (pitch - mask.height) // 2
        paint(pixels, mask, x + 1, y + 2, 12, 14)
        paint(pixels, mask, x, y, 1, 11)
        for dy, value in enumerate(np.linspace(1, 4, mask.height, dtype=np.uint8), y):
            pixels[dy, pixels[dy] == 1] = value
    return data[:48] + compress(pack(pixels))


def patch_disc(disc):
    text = json.loads(TRANSLATION.read_text(encoding='utf-8'))
    glyphs = vwf.load_font()
    edits = {
        'TMAP.BIN': {'TICON.Z32': render_commands, 'SYSPLATE.STD': render_system},
        'SYSDATA.BIN': {'TSUBICON.Z32': render_stats, 'SSUICON.Z32': render_deployment},
        'BTLBG.BIN': {'BICON.Z32': render_rewards},
    }
    report = {}
    for archive, members in edits.items():
        original = disc.read_file(archive)
        result = original
        for member, render in members.items():
            result = grp.edit_member(result, member, lambda data: render(data, text, glyphs))
        if archive == 'SYSDATA.BIN':
            for index, lines in text['objectives'].items():
                result = grp.edit_member(result, f'TSM{index}.GRP',
                                         lambda data: render_objective(data, text['objective_heading'], lines, glyphs))
        sectors = {offset // 2048: result[offset:offset + 2048] for offset in range(0, len(original), 2048)
                   if result[offset:offset + 2048] != original[offset:offset + 2048]}
        disc.write_file_sectors(archive, sectors)
        report[archive] = len(sectors)
    return report
