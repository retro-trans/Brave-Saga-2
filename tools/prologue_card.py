"""Translate the baked-in prologue title in EMAP.BIN/EMAP288.GRP."""
import hashlib
import json
import os
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import grp
import lzbs

ROOT = Path(__file__).resolve().parent.parent
TRANSLATION = ROOT / 'work' / 'translation' / 'en' / 'titlecards'
FONT = Path(os.environ.get('BRAVE_TITLE_CARD_FONT',
                           Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / 'bahnschrift.ttf'))
ARCHIVE = 'EMAP.BIN'
MEMBER = 'EMAP288.GRP'
RETAIL_SHA256 = 'ebd9caab68b8be1797ad601d8cb90788144c0d0fa31ac76853840ca6795bc951'

SCREEN = (320, 240)
ATLAS_START = 0x34
PALETTE_START = 0x5584


def split_card(data):
    offsets = struct.unpack_from('<4I', data)
    if offsets[0] != 16 or sorted(set(offsets)) != list(offsets) or offsets[-1] >= len(data):
        raise ValueError('Unexpected EMAP poster layout')
    return [data[start:end] for start, end in zip(offsets, (*offsets[1:], len(data)))]


def join_card(parts):
    card = bytearray(16)
    for i, part in enumerate(parts):
        card.extend(bytes(-len(card) % 4))
        struct.pack_into('<I', card, i * 4, len(card))
        card.extend(part)
    return bytes(card)


def screen_indices(atlas):
    return np.concatenate((atlas[0, :240], atlas[1, :240, :64]), axis=1)


def title_font(size):
    font = ImageFont.truetype(str(FONT), size)
    if FONT.name.casefold() == 'bahnschrift.ttf':
        font.set_variation_by_name('Bold')
    return font


def text_mask(text, size, x, top, centered=False):
    font = title_font(size)
    left, first, right, last = font.getbbox(text)
    start = x - (right - left) // 2 if centered else x
    if start < 2 or start + right - left > SCREEN[0] - 2 or top + last - first > SCREEN[1] - 4:
        raise ValueError(f'Title text exceeds the visible card: {text!r}')
    mask = Image.new('L', SCREEN)
    ImageDraw.Draw(mask).text((start - left, top - first), text, fill=255, font=font)
    return mask


def shade_text(image, mask):
    left, top, right, bottom = mask.getbbox()
    outline = mask.filter(ImageFilter.MaxFilter(3))
    shadow = Image.new('L', SCREEN)
    shadow.paste(outline, (2, 2))
    image.paste((16, 16, 24), mask=shadow.point(lambda value: value * 208 // 255))
    image.paste((27, 35, 45), mask=outline)
    shade = np.linspace(255, 204, bottom - top, dtype=np.uint8)
    gradient = Image.fromarray(np.repeat(shade[:, None], right - left, axis=1)).convert('RGB')
    image.paste(gradient, (left, top), mask.crop((left, top, right, bottom)))
    return np.asarray(outline).astype(bool) | np.asarray(shadow).astype(bool)


def rewrite_poster(original, artwork, draw):
    with Image.open(artwork) as restoration:
        return repaint_poster(original, restoration, draw)


def repaint_poster(original, restoration, draw):
    """Repaint a 320×240 EMAP image within its retail texture and palette layout."""
    parts = split_card(original)
    raw = lzbs.decompress(parts[0])
    tilemap = lzbs.decompress(parts[1])
    atlas = np.frombuffer(raw, dtype=np.uint8, offset=ATLAS_START).reshape(2, 256, 256).copy()
    words = np.frombuffer(tilemap, dtype='<u2', count=256, offset=PALETTE_START).astype(np.int32)
    palette = np.stack([(words >> shift & 31) * 8 for shift in (0, 5, 10)], axis=-1)
    indices = screen_indices(atlas)
    image = Image.fromarray(palette[indices].astype(np.uint8))
    if restoration.size != SCREEN or restoration.mode != 'RGBA':
        raise ValueError('Unexpected title card restoration mask')
    mask = restoration.getchannel('A')
    image.paste(restoration, mask=mask)
    affected = np.asarray(mask).astype(bool)

    affected |= draw(image)

    # Use the original CLUT and leave every texel outside the replacement masks intact.
    colors = np.asarray(image, dtype=np.int32)[affected]
    unique, inverse = np.unique(colors, axis=0, return_inverse=True)
    distance = ((unique[:, None] - palette[None]) ** 2).sum(axis=-1)
    indices[affected] = distance.argmin(axis=1)[inverse]
    atlas[0, :240] = indices[:, :256]
    atlas[1, :240, :64] = indices[:, 256:]
    background = raw[:ATLAS_START] + atlas.tobytes()
    parts[0] = lzbs.compress(background, max_chain=96)
    if lzbs.decompress(parts[0]) != background:
        raise ValueError('EMAP texture failed its compression round trip')
    preview = Image.fromarray(palette[indices].astype(np.uint8))
    return join_card(parts), preview


def render_card(original):
    if hashlib.sha256(original).hexdigest() != RETAIL_SHA256:
        raise ValueError('Unexpected source for the prologue title card')
    with (TRANSLATION / 'prologue.en.json').open(encoding='utf-8') as file:
        text = json.load(file)

    def draw(image):
        first, second = text['title']
        affected = shade_text(image, text_mask(text['label'], 18, 39, 68))
        affected |= shade_text(image, text_mask(first, 32, 160, 101, centered=True))
        affected |= shade_text(image, text_mask(second, 32, 160, 135, centered=True))
        return affected

    return rewrite_poster(original, TRANSLATION / 'prologue-background.png', draw)


def patch_archive(raw, outdir=None):
    """Replace the title inside its retail sector allocation and keep all other members."""
    def edit(data):
        card, preview = render_card(data)
        if outdir:
            folder = Path(outdir)
            folder.mkdir(parents=True, exist_ok=True)
            preview.save(folder / 'prologue-card.png')
            (folder / MEMBER).write_bytes(card)
        return card

    return grp.edit_member(raw, MEMBER, edit)


def patch_disc(disc, outdir=None):
    """Write only the changed EMAP Form 1 sectors with the stock subheaders."""
    retail = disc.read_file(ARCHIVE)
    patched = patch_archive(retail, outdir)
    if len(patched) != len(retail) or len(retail) % 2048:
        raise ValueError('Unexpected EMAP archive size')
    sectors = {}
    for start in range(0, len(retail), 2048):
        end = start + 2048
        if retail[start:end] != patched[start:end]:
            sectors[start // 2048] = patched[start:end]
    disc.write_file_sectors(ARCHIVE, sectors)
    return {'bytes': len(patched), 'rewritten_sectors': len(sectors)}
