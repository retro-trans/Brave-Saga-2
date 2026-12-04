"""Localize the Laboratory Custom Weapon cards and upgrade messages."""
import json
from hashlib import sha256
from pathlib import Path

import battle_ui
import grp
import lab_menu
import uitext
from lab_menu import patch_texture
from menu_font import compact_text


TRANSLATION = lab_menu.TRANSLATION.with_name('custom_weapon.en.json')
SCRIPT_SHA = '1f1af270cf2d320b5a7e4a1c20bf0140410aeb12d4451130b0c8ea63433fa281'
LENGTHS = 0x5420
STRINGS = 0x55E3
UNIT_COUNT = 137
HEADER_NAMES = 7
MESSAGE_NAMES = HEADER_NAMES + UNIT_COUNT
PROMPTS = {
    420: 'max_level', 422: 'insufficient_cp', 424: 'confirm', 425: 'complete',
    427: 'learned_move', 429: 'learned_guts', 430: 'upgrade_id_error', 432: 'check_move',
}
STAT_CELLS = {
    'attack': (0, 0, 24), 'hit': (0, 8, 24), 'range': (56, 0, 16),
    'elevation': (56, 8, 16), 'ep_cost': (104, 0, 32), 'area': (104, 8, 32),
    'penetration': (168, 0, 16), 'effect': (168, 8, 32),
}
CATEGORIES = {
    'guts': (136, 112, 48, 8), 'special_guard': (136, 120, 32, 8),
    'ability': (136, 128, 32, 8),
}
CONTROLS = {'weapon': (208, 72, 32, 8), 'cancel': (64, 88, 40, 8)}


def draw_cards(page, text, labels, *, stat_rows=(0, 136, 152, 168)):
    for top in stat_rows:
        for key, (x, y, width) in STAT_CELLS.items():
            lab_menu.draw_small(page, (x, y + top, width, 8), text['stats'][key])
    for i, label in enumerate(text['movement']):
        lab_menu.draw_small(page, (i * 16, 112, 16, 8), label)
    for i, label in enumerate(labels):
        battle_ui.draw_affinity(lab_menu.cell(page, (i * 8, 120, 8, 8)), label)
    for key, rect in CATEGORIES.items():
        lab_menu.draw_small(page, rect, text['categories'][key])


def draw_controls(page, controls):
    for key, rect in CONTROLS.items():
        lab_menu.draw_small(page, rect, controls[key])


def read_strings(raw):
    return lab_menu.read_indexed_strings(raw, LENGTHS, STRINGS)


def encode_message(text, width):
    first, control, second = text.partition('%N')
    if not control:
        return compact_text(first, width)
    first_width = (len(first) + 1) // 2 * 2
    return compact_text(first, first_width) + b'%N' + compact_text(second, width - first_width - 2)


def patch_script(raw, text, units, labels):
    if sha256(raw).hexdigest() != SCRIPT_SHA:
        raise ValueError('Unexpected stock Custom Weapon script')
    strings = read_strings(raw)
    for slot, label in enumerate(labels):
        strings[slot] = compact_text(label, 2)
    for unit in units[:UNIT_COUNT]:
        i = unit['id']
        label = unit['en'].replace('’', "'")
        header = HEADER_NAMES + i
        message = MESSAGE_NAMES + i
        if strings[header]:
            strings[header] = compact_text(label, len(strings[header]), right=True)
        if strings[message]:
            strings[message] = compact_text(label, (len(label) + 1) // 2 * 2)
    for slot, key in PROMPTS.items():
        strings[slot] = encode_message(text['messages'][key], len(strings[slot]))
    lengths = bytes(len(value) + 1 for value in strings)
    payload = b'\0'.join(strings) + b'\0'
    if STRINGS + len(payload) > len(raw):
        raise ValueError('Custom Weapon strings exceed their original member')
    return raw[:LENGTHS] + lengths + payload.ljust(len(raw) - STRINGS, b'\0')


def patch_archive(original):
    text = json.loads(TRANSLATION.read_text(encoding='utf-8'))
    units = json.loads(Path(uitext.GLOSS).read_text(encoding='utf-8'))['units']
    labels = json.loads(battle_ui.TRANSLATION.read_text(encoding='utf-8'))['affinities'][1:]
    updated = grp.edit_member(original, '003.MND', lambda raw: patch_script(raw, text, units, labels))
    updated = grp.edit_member(updated, 'CUSTAM.MFD', lambda raw: patch_texture(
        raw, 0x0C, 0, lambda page: draw_cards(page, text, labels)))
    return grp.edit_member(updated, 'MAINMENU.MFD', lambda raw: patch_texture(
        raw, 0x10, 256, lambda page: draw_controls(page, text['controls'])))


def patch_disc(disc):
    original = disc.read_file(lab_menu.ARCHIVE)
    updated = patch_archive(original)
    sectors = {i // 2048: updated[i:i + 2048] for i in range(0, len(original), 2048)
               if original[i:i + 2048] != updated[i:i + 2048]}
    disc.write_file_sectors(lab_menu.ARCHIVE, sectors)
    return len(sectors)
