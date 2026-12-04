"""Localize all four Laboratory Data Room views."""
import json
from hashlib import sha256
from pathlib import Path

import battle_ui
import custom_weapon
import grp
import lab_menu
import uitext
from menu_font import compact_text


TRANSLATION = lab_menu.TRANSLATION.with_name('data_room.en.json')
SCRIPT_SHA = '69b1829c3088c870f2990156013440001671f23af73c0a7d03263a4c6564f6ff'
LENGTHS = 0x5FCC
STRINGS = 0x612B
UNIT_NAMES = 19
UNIT_COUNT = 137
GUTS_HELP = 347
UNIT_STATS = {
    'attack': (208, 64, 24, 8), 'defense': (208, 72, 24, 8),
    'hit': (208, 80, 24, 8), 'evade': (208, 88, 24, 8),
    'move': (232, 104, 24, 8), 'move_mode': (192, 112, 32, 8),
    'affinity': (216, 128, 16, 8),
}
ALTERNATE_CARD = {
    'attack': (0, 240, 24, 8), 'hit': (0, 248, 24, 8),
    'range': (56, 240, 16, 8), 'elevation': (56, 248, 16, 8),
    'area': (104, 240, 32, 8), 'terrain': (104, 248, 16, 8),
    'penetration': (168, 240, 16, 8), 'effect': (168, 248, 32, 8),
}
CONTROLS = {'view': (128, 64, 48, 8), 'weapons': (168, 72, 40, 8), 'guts': (144, 120, 64, 8)}


def draw_data(page, text, weapon_text, elements):
    custom_weapon.draw_cards(page, weapon_text, elements, stat_rows=(0,))
    stats = {**weapon_text['stats'], **text['stats']}
    for key, rect in (*UNIT_STATS.items(), *ALTERNATE_CARD.items()):
        lab_menu.draw_small(page, rect, stats[key])


def draw_controls(page, controls):
    for key, rect in CONTROLS.items():
        lab_menu.draw_small(page, rect, controls[key])


def patch_script(raw, text, units, affinities):
    if sha256(raw).hexdigest() != SCRIPT_SHA:
        raise ValueError('Unexpected stock Data Room script')
    slots = lab_menu.read_indexed_strings(raw, LENGTHS, STRINGS)
    ability_start, ability_end = 7, 12
    stat_budget = sum(len(value) for value in slots[:ability_end])
    # The stats page uses the stock renderer for affinity. The weapon cards
    # use compact pairs. Share room with the right-padded ability labels.
    for i, affinity in enumerate(affinities[1:] + affinities[:1]):
        slots[i] = lab_menu.mnd_text(affinity, 2)
    ability_names = [entry[1] for entry in uitext.ABILITIES.values()]
    widths = [(len(name) + 1) // 2 * 2 for name in ability_names]
    spare = stat_budget - sum(len(value) for value in slots[:ability_start]) - sum(widths)
    if spare < 0:
        raise ValueError('Data Room affinities and abilities exceeded their original space')
    widths[-1] += spare
    slots[ability_start:ability_end] = [
        compact_text(name, width) for name, width in zip(ability_names, widths)
    ]
    for i, affinity in enumerate(affinities[1:], start=12):
        slots[i] = compact_text(affinity, len(slots[i]))
    for unit in units[:UNIT_COUNT]:
        slot = UNIT_NAMES + unit['id']
        if slots[slot]:
            label = unit['en'].replace('’', "'")
            slots[slot] = compact_text(label, len(slots[slot]), right=True)
    slots[GUTS_HELP] = compact_text(text['messages']['guts_help'], len(slots[GUTS_HELP]))
    payload = b'\0'.join(slots) + b'\0'
    if len(payload) != len(raw) - STRINGS:
        raise ValueError('Data Room strings exceeded their original space')
    lengths = bytes(len(value) + 1 for value in slots)
    return raw[:LENGTHS] + lengths + payload


def patch_archive(original):
    text = json.loads(TRANSLATION.read_text(encoding='utf-8'))
    weapon_text = json.loads(custom_weapon.TRANSLATION.read_text(encoding='utf-8'))
    units = json.loads(Path(uitext.GLOSS).read_text(encoding='utf-8'))['units']
    affinities = json.loads(battle_ui.TRANSLATION.read_text(encoding='utf-8'))['affinities']
    updated = grp.edit_member(original, '002.MND', lambda raw: patch_script(raw, text, units, affinities))
    updated = grp.edit_member(updated, 'DATAROOM.MFD', lambda raw: lab_menu.patch_texture(
        raw, 0x0C, 0, lambda page: draw_data(page, text, weapon_text, affinities[1:])))
    return grp.edit_member(updated, 'MAINMENU.MFD', lambda raw: lab_menu.patch_texture(
        raw, 0x10, 256, lambda page: draw_controls(page, text['controls'])))


def patch_disc(disc):
    original = disc.read_file(lab_menu.ARCHIVE)
    updated = patch_archive(original)
    sectors = {i // 2048: updated[i:i + 2048] for i in range(0, len(original), 2048)
               if original[i:i + 2048] != updated[i:i + 2048]}
    disc.write_file_sectors(lab_menu.ARCHIVE, sectors)
    return len(sectors)
