"""Localize the shared Laboratory menu textures and their matching MND prompts."""
import json
import struct
from pathlib import Path

import numpy as np

import battle_ui
import grp
import save_prompts
import tim
import uitext
import vwf
from menu_font import compact_text

ARCHIVE = 'PACK_M.BIN'
TRANSLATION = Path(__file__).resolve().parents[1] / 'work/translation/en/laboratory/menu.en.json'

# Texture page coordinates (u, v, width, height), measured against the stock sprites.
LAB_LABELS = {
    'command': (16, 176, 56, 16), 'data': (72, 176, 64, 16),
    'weapons': (136, 176, 88, 16), 'maintenance': (16, 192, 120, 16),
    'training': (136, 192, 120, 16), 'computer': (16, 208, 112, 16),
    'launch': (128, 208, 56, 16), 'library': (184, 208, 64, 16),
    'system': (176, 144, 56, 16),
}
# Widen two English labels within the old label area. The MND records keep
# their original screen positions, texture page, height, and colour.
LAB_SPRITE_REPACK = {
    'command': (0x42E0, (16, 176, 80, 16)),
    'data': (0x42F0, (196, 192, 56, 16)),
    'maintenance': (0x4310, (16, 192, 100, 16)),
    'training': (0x4320, (116, 192, 80, 16)),
    'computer': (0x4330, (16, 208, 104, 16)),
    'launch': (0x4340, (120, 208, 64, 16)),
}
LAB_COMMAND_CELLS = {**LAB_LABELS, **{key: rect for key, (_, rect) in LAB_SPRITE_REPACK.items()}}
LIBRARY_LABELS = {
    'series': (0, 0, 112, 16), 'characters': (112, 0, 112, 16),
    'units': (0, 16, 88, 16), 'sound': (88, 16, 88, 16),
    'eyecatches': (176, 16, 80, 16), 'movies': (0, 32, 96, 16),
    'art': (96, 32, 112, 16), 'exit': (208, 32, 40, 16),
}
CONTROLS = {
    'select': (16, 64, 32, 8), 'ok': (48, 64, 16, 8), 'back': (64, 64, 16, 8),
    'allocate': (16, 80, 64, 8), 'stat': (80, 80, 48, 8), 'unit': (128, 80, 48, 8),
    'move': (176, 80, 32, 8), 'confirm': (16, 88, 32, 8), 'exit': (184, 88, 24, 8),
}
TABS = {'save': ((64, 96, 48, 8), (144, 248, 48, 8)),
        'load': ((112, 96, 48, 8), (200, 248, 48, 8))}
GAOGAIGAR_TAB = (192, 232, 64, 8)

FILE_PROMPTS = {
    '005.MND': ((0x4319, 'save'), (0x43CD, 'load')),
    '009.MND': ((0x4986, 'load'),),
    '010.MND': ((0x84F5, 'save'),),
}
LIBRARY_COUNTERS = (
    ('series', '作品ダイジェスト'), ('characters', 'キャラクターリスト'),
    ('units', 'ユニットリスト'), ('sound', 'サウンドリスト'),
    ('movies', 'ムービーリスト'), ('art', 'イラストギャラリー'), ('eyecatches', 'アイキャッチ'),
)


def cell(page, rect):
    x, y, width, height = rect
    return page[y:y + height, x:x + width]


def patch_texture(raw, offset, y, draw):
    atlas = tim.parse(raw, offset)
    if not atlas or (atlas['bpp'], atlas['w'], atlas['h'], atlas['x'], atlas['y']) != (4, 256, 256, 768, y):
        raise ValueError('Unexpected Laboratory texture layout')
    page = battle_ui.unpack(atlas['data'], 256, 256)
    draw(page)
    return raw[:atlas['data_off']] + battle_ui.pack(page) + raw[atlas['end']:]


def read_indexed_strings(raw, lengths_offset, strings_offset):
    start = strings_offset
    strings = []
    for length in raw[lengths_offset:strings_offset]:
        end = start + length
        if length < 1 or raw[end - 1:end] != b'\0' or b'\0' in raw[start:end - 1]:
            raise ValueError(f'Invalid indexed Laboratory string at {start:#x}')
        strings.append(raw[start:end - 1])
        start = end
    if any(raw[start:]):
        raise ValueError('Unexpected data after indexed Laboratory strings')
    return strings


def draw_large(page, rect, label, glyphs):
    region = cell(page, rect)
    mask = save_prompts.bitmap(label, glyphs, keep_rows=True)
    if mask.width + 2 > region.shape[1] or mask.height + 3 > region.shape[0]:
        raise ValueError(f'Menu label exceeds its sprite rectangle: {label}')
    region[:] = 0
    battle_ui.paint(region, mask, 1, 2, 1, 9, 'offset')
    # Keep the shade and baseline on the same rows across the menu.
    face = region == 1
    for y, tone in ((3, 3), (4, 2), (10, 2), (11, 3), (12, 3), (13, 3)):
        region[y, face[y]] = tone


def draw_small(page, rect, label, *, tab=False):
    region = cell(page, rect)
    width = region.shape[1]
    mask = battle_ui.turn_name_mask(label.upper())
    if mask.width > width - 1:
        mask = battle_ui.turn_name_mask(label.upper(), narrow=True)
    if mask.width > width - 1:
        raise ValueError(f'Menu label exceeds its {width}-pixel cell: {label}')
    region[:] = 2 if tab else 0
    battle_ui.paint(region, mask, 1 if tab else 0, 1, 1, None if tab else 2, 'offset')


def redraw_menu(data, offset, labels, strings, glyphs, shared=None, *, clear=()):
    atlas = tim.parse(data, offset)
    if not atlas or (atlas['bpp'], atlas['w'], atlas['h'], atlas['x'], atlas['y']) != (4, 256, 256, 768, 256):
        raise ValueError('Unexpected Laboratory menu texture layout')
    page = battle_ui.unpack(atlas['data'], 256, 256)
    for rect in clear:
        cell(page, rect)[:] = 0
    for key, rect in labels.items():
        draw_large(page, rect, strings[key], glyphs)
    if shared is not None:
        for key, rect in CONTROLS.items():
            draw_small(page, rect, shared['controls'][key])
        for key, rects in TABS.items():
            for rect in rects:
                draw_small(page, rect, shared['computer'][key])
        draw_small(page, GAOGAIGAR_TAB, shared['gaogaigar'], tab=True)
    return data[:atlas['data_off']] + battle_ui.pack(page) + data[atlas['end']:]


def repack_laboratory_sprites(raw):
    data = bytearray(raw)
    for key, (offset, (u, v, width, _)) in LAB_SPRITE_REPACK.items():
        old_u, old_v, old_width, old_height = LAB_LABELS[key]
        original = struct.pack('<BBHHH', old_u, old_v, 0, old_width, old_height)
        if data[offset:offset + len(original)] != original:
            raise ValueError(f'Unexpected Laboratory sprite record for {key}')
        struct.pack_into('<BB', data, offset, u, v)
        struct.pack_into('<H', data, offset + 4, width)
    return bytes(data)


def mnd_glyphs(text):
    sjis = text.encode('cp932')
    if len(sjis) != 2 * len(text):
        raise ValueError(f'MND text was not encoded as double-byte characters: {text}')
    swapped = bytearray(sjis)
    swapped[::2], swapped[1::2] = sjis[1::2], sjis[::2]
    return bytes(swapped)


def replace_string(data, at, original, english):
    if data[at:at + len(original) + 1] != original + b'\0' or len(english) != len(original):
        raise ValueError(f'Unexpected MND text or bounds at {at:#x}')
    data[at:at + len(original)] = english


def mnd_text(text, slots):
    if len(text) > slots:
        raise ValueError(f'MND text exceeds its {slots}-character field: {text}')
    return mnd_glyphs(uitext.fullwidth(text.ljust(slots)))


def patch_prompts(raw, name, messages):
    data = bytearray(raw)
    if name == '004.MND':
        source = 'メンテナンスできるユニットがいません'
        replace_string(data, 0x1F38, mnd_glyphs(source), mnd_text(messages['maintenance_empty'], len(source)))
    elif name == '008.MND':
        for index, (key, source) in enumerate(LIBRARY_COUNTERS):
            original = mnd_glyphs(source.ljust(9, '　'))
            replace_string(data, 0x11836 + 19 * index, original, compact_text(messages[key].center(18), 18))
        original = mnd_glyphs('シナリオ達成率') + b'%n' + mnd_glyphs('　　')
        # The percentage itself is drawn separately by the menu.
        translated = compact_text(messages['progress'].center(14), 14) + b'%n' + compact_text('', 4)
        replace_string(data, 0x2BF7B, original, translated)
    else:
        for at, action in FILE_PROMPTS[name]:
            original = mnd_glyphs('はい') + b'%N' + mnd_glyphs('いいえ')
            yes_no = mnd_text(messages['yes'], 3) + b'%N' + mnd_text(messages['no'], 2)
            replace_string(data, at, original, yes_no)
            suffix = 'にセーブします' if action == 'save' else 'をロードします'
            replace_string(data, at + 13, mnd_glyphs(suffix), mnd_text('', 7))
            replace_string(data, at + 28, mnd_glyphs('よろしいですか？'),
                           mnd_text(messages[f'{action}_confirm'], 8))
    return bytes(data)


def patch_command_menus(original, text, glyphs, *, shared=None):
    replacement = grp.edit_member(original, 'MAINMENU.MFD', lambda data: redraw_menu(
        data, 0x10, LAB_COMMAND_CELLS, text['laboratory'], glyphs, shared, clear=LAB_LABELS.values()))
    replacement = grp.edit_member(replacement, 'LIBRARY.MFD', lambda data: redraw_menu(
        data, 0x08, LIBRARY_LABELS, text['library'], glyphs))
    return grp.edit_member(replacement, '000.MND', repack_laboratory_sprites)


def patch_archive(original):
    with TRANSLATION.open(encoding='utf-8') as file:
        text = json.load(file)
    glyphs = vwf.load_font()
    replacement = patch_command_menus(original, text, glyphs, shared=text)
    for name in ('004.MND', '008.MND', *FILE_PROMPTS):
        replacement = grp.edit_member(replacement, name, lambda data: patch_prompts(data, name, text['messages']))
    return replacement


def patch_disc(disc):
    original = disc.read_file(ARCHIVE)
    replacement = patch_archive(original)
    sectors = {i // 2048: replacement[i:i + 2048] for i in range(0, len(original), 2048)
               if original[i:i + 2048] != replacement[i:i + 2048]}
    disc.write_file_sectors(ARCHIVE, sectors)
    return len(sectors)
