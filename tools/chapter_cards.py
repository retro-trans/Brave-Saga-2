"""Localize the numbered chapter and Final Chapter cards in EMAP.BIN."""
import json
from pathlib import Path

from PIL import Image

import grp
import prologue_card

MEMBERS = tuple(f'EMAP{i}.GRP' for i in range(289, 300))
TRANSLATION = prologue_card.TRANSLATION


def paint_title(image, text):
    lines = text['title']
    if len(lines) not in (1, 2):
        raise ValueError('A chapter title needs one or two lines')
    size = 37 if len(lines) == 1 else 32
    widths = [prologue_card.title_font(size).getbbox(line) for line in lines]
    widest = max(right - left for left, _, right, _ in widths)
    size = min(size, int(size * 288 / widest))
    affected = prologue_card.shade_text(
        image, prologue_card.text_mask(text['label'], 19, 36, 67))
    tops = (113,) if len(lines) == 1 else (100, 134)
    for top, line in zip(tops, lines):
        affected |= prologue_card.shade_text(
            image, prologue_card.text_mask(line, size, 160, top, centered=True))
    return affected


def patch_archive(original, outdir=None):
    captions = json.loads((TRANSLATION / 'chapters.en.json').read_text(encoding='utf-8'))
    if captions.keys() != set(MEMBERS):
        raise ValueError('Unexpected chapter card manifest')
    folder = Path(outdir) if outdir else None
    if folder:
        folder.mkdir(parents=True, exist_ok=True)
    width, height = prologue_card.SCREEN
    with Image.open(TRANSLATION / 'chapter-backgrounds.png') as backgrounds:
        if backgrounds.mode != 'RGBA' or backgrounds.size != (width, height * len(MEMBERS)):
            raise ValueError('Unexpected chapter card restorations')
        patched = original
        for index, name in enumerate(MEMBERS):
            restoration = backgrounds.crop((0, height * index, width, height * (index + 1)))

            def edit(data):
                card, preview = prologue_card.repaint_poster(
                    data, restoration, lambda image: paint_title(image, captions[name]))
                if folder:
                    preview.save(folder / f'{Path(name).stem}.png')
                    (folder / name).write_bytes(card)
                return card

            patched = grp.edit_member(patched, name, edit)
    return patched


def patch_disc(disc, outdir=None):
    archive = prologue_card.ARCHIVE
    original = disc.read_file(archive)
    replacement = patch_archive(original, outdir)
    if len(replacement) != len(original) or len(original) % 2048:
        raise ValueError('Unexpected EMAP archive size')
    sectors = {i // 2048: replacement[i:i + 2048] for i in range(0, len(original), 2048)
               if original[i:i + 2048] != replacement[i:i + 2048]}
    disc.write_file_sectors(archive, sectors)
    return {'cards': len(MEMBERS), 'rewritten_sectors': len(sectors)}
