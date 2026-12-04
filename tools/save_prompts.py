"""Localize the save confirmation, active-save warning, and GaoGaiGar backdrop."""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

import grp
import lzbs
import prologue_card
import vwf

TRANSLATION = prologue_card.ROOT / 'work' / 'translation' / 'en' / 'save-screen'
PLATE = 'SSLPLATE.Z32'
POSTER = 'EMAP331.GRP'
POSTER_SHA256 = 'bdcf7589ff2f8ae8df06aee2d600d593e48c9ccce2775f61e3fdec8d23946d69'
PAGE_START, PAGE_END = 0x20, 0x6C20
CONFIRM_Y, SAVING_Y, LOADING_Y = 24, 48, 88
OVERWRITE_Y = 224  # Row on the second 256-pixel-wide texture page.


def bitmap(text, glyphs, *, keep_rows=False):
    pen = 0
    out = np.zeros((12, vwf.text_width(text, glyphs)), np.uint8)
    for char in text:
        rows, width, advance = glyphs[char]
        for y, row in enumerate(rows):
            for x in range(width):
                if row & (0x8000 >> x):
                    out[y, pen + x] = 255
        pen += advance
    image = Image.fromarray(out)
    bounds = image.getbbox()
    if keep_rows and bounds is not None:
        bounds = (bounds[0], 0, bounds[2], image.height)
    return image.crop(bounds)


def draw_prompt(panel, lines, glyphs):
    """Use the game's foreground and outline palette indices inside the green panel."""
    masks = [bitmap(line, glyphs) for line in lines]
    if len(masks) == 1:
        line = masks[0]
        masks[0] = line.resize((line.width * 2, min(18, line.height * 2)), Image.Resampling.NEAREST)

    keep = (panel == 8) | (panel == 9)
    if not np.isin(panel, range(1, 10)).all() or not (panel[[0, -1]] == 9).all():
        raise ValueError('Unexpected save prompt border or palette')
    panel[~keep] = 8
    canvas = Image.new('L', (panel.shape[1], panel.shape[0]))
    pitch = 16
    height = max(mask.height + i * pitch for i, mask in enumerate(masks))
    top = (canvas.height - height) // 2
    for i, mask in enumerate(masks):
        if mask.width > canvas.width - 6 or top < 2 or top + height > canvas.height - 2:
            raise ValueError('English save prompt exceeds its native panel')
        canvas.paste(mask, ((canvas.width - mask.width) // 2, top + i * pitch))
    stroke = np.asarray(canvas.filter(ImageFilter.MaxFilter(3)), dtype=bool)
    panel[stroke & (panel != 9)] = 7
    panel[np.asarray(canvas, dtype=bool)] = 1


def render_plate(data, text):
    raw = lzbs.decompress(data)
    if len(raw) != 59424:
        raise ValueError('Unexpected save-menu texture dimensions')
    packed = np.frombuffer(raw[PAGE_START:PAGE_END], dtype=np.uint8).reshape(216, 128)
    atlas = np.stack((packed & 15, packed >> 4), axis=-1).reshape(216, 256)
    glyphs = vwf.load_font()
    draw_prompt(atlas[CONFIRM_Y:SAVING_Y], [text['confirm']], glyphs)
    draw_prompt(atlas[SAVING_Y:LOADING_Y], text['saving'], glyphs)
    replacement = (atlas[:, 0::2] | atlas[:, 1::2] << 4).tobytes()
    second = np.frombuffer(raw[PAGE_END:], dtype=np.uint8).reshape(248, 128)
    atlas = np.stack((second & 15, second >> 4), axis=-1).reshape(248, 256)
    draw_prompt(atlas[OVERWRITE_Y:OVERWRITE_Y + 24], [text['overwrite']], glyphs)
    more = (atlas[:, 0::2] | atlas[:, 1::2] << 4).tobytes()
    decoded = raw[:PAGE_START] + replacement + more
    compressed = lzbs.compress(decoded, max_chain=96)
    if lzbs.decompress(compressed) != decoded:
        raise ValueError('Save-menu texture failed its compression round trip')
    return compressed


def draw_poster_wordmark(image, text):
    tag = prologue_card.text_mask(text['series'].upper(), 8, 71, 185, centered=True)
    name = prologue_card.text_mask(text['wordmark'].upper(), 19, 71, 199, centered=True)
    left, top, right, bottom = name.getbbox()
    outline = name.filter(ImageFilter.MaxFilter(3))
    shadow = Image.new('L', image.size)
    shadow.paste(outline, (1, 2))
    image.paste((23, 10, 1), mask=shadow)
    image.paste((246, 207, 35), mask=outline)
    rows = np.linspace((240, 52, 26), (148, 10, 4), bottom - top, dtype=np.uint8)
    gradient = Image.fromarray(np.repeat(rows[:, None], right - left, axis=1))
    image.paste(gradient, (left, top), name.crop((left, top, right, bottom)))
    tag_outline = tag.filter(ImageFilter.MaxFilter(3))
    image.paste((29, 20, 5), mask=tag_outline)
    image.paste((255, 220, 56), mask=tag)
    return np.asarray(outline, dtype=bool) | np.asarray(shadow, dtype=bool) | np.asarray(tag_outline, dtype=bool)


def render_poster(data, text):
    if hashlib.sha256(data).hexdigest() != POSTER_SHA256:
        raise ValueError('Unexpected source for the GaoGaiGar poster')
    return prologue_card.rewrite_poster(data, TRANSLATION / 'gaogaigar-background.png',
                                        lambda image: draw_poster_wordmark(image, text))


def patch_disc(disc, outdir=None):
    with (TRANSLATION / 'prompts.en.json').open(encoding='utf-8') as file:
        text = json.load(file)
    if outdir:
        outdir = Path(outdir)
        outdir.mkdir(parents=True, exist_ok=True)

    def plate(data):
        replacement = render_plate(data, text)
        if outdir:
            (outdir / PLATE).write_bytes(replacement)
        return replacement

    def poster(data):
        replacement, preview = render_poster(data, text)
        if outdir:
            (outdir / POSTER).write_bytes(replacement)
            preview.save(outdir / 'gaogaigar-poster.png')
        return replacement

    counts = {}
    for archive, member, edit in (('SYSDATA.BIN', PLATE, plate), ('EMAP.BIN', POSTER, poster)):
        original = disc.read_file(archive)
        replacement = grp.edit_member(original, member, edit)
        sectors = {i // 2048: replacement[i:i+2048] for i in range(0, len(original), 2048)
                   if original[i:i+2048] != replacement[i:i+2048]}
        disc.write_file_sectors(archive, sectors)
        counts[archive] = len(sectors)
    return counts
