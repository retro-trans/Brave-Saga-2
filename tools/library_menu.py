"""Localize the Library's Digest, catalogs, and menu graphics."""
from hashlib import sha256
import json
import struct
import textwrap
from pathlib import Path

import battle_ui
import grp
import lab_menu
import tim
import vwf
from menu_font import compact_text

TRANSLATION = Path(__file__).resolve().parents[1] / 'work/translation/en/laboratory/library.en.json'
CATALOG_TRANSLATION = TRANSLATION.with_name('catalog.en.json')
PROFILE_TRANSLATION = TRANSLATION.with_name('profiles.en.json')
UNIT_PROFILE_TRANSLATION = TRANSLATION.with_name('unit_profiles.en.json')

DIGEST = 0x119FA
DIGEST_ROWS = (6, 7, 7, 8, 7, 8, 7, 7, 10, 4, 4, 5)
SERIES_NAMES = 0x118CE
SERIES_LABELS = ('Exkaiser', 'Fighbird', 'Da-Garn', 'Might Gaine', 'J-Decker', 'Goldran',
                 'Dagwon', 'GaoGaiGar', 'Baan Gaan', 'VOTOMS', 'Dougram', 'Galient')
SOUND_TITLES = 0x24CD2
SOUND_RIGHT = 0x256A6
SOUND_RIGHT_END = 0x25FE6
ROSTER_END = SOUND_TITLES
MEDIA_END = 0x29F0F
ROSTERS = (
    ('units', 0x217AE, 0x22818, 0x23882, 168),
    ('characters', 0x23882, 0x242AA, ROSTER_END, 104),
)
PROFILE_COUNT_TABLE = 0xA02A
PROFILE_COUNT = 104
PROFILE_START = 0x1B001
PROFILE_END = 0x20B36
PROFILE_SOURCE_SHA = '7e1daffe5c01308a25459d98de83284af7f238daa895ff6d21a7a6ee549c4834'
UNIT_PROFILE_COUNT_TABLE = 0x9ED8
UNIT_PROFILE_COUNT = 168
UNIT_PROFILE_LENGTH_TABLE = 0x10A8C
UNIT_PROFILE_START = 0x1294A
UNIT_PROFILE_END = PROFILE_START
UNIT_PROFILE_SOURCE_SHA = 'f6fb6331c3c17e83d7bb7dcf4001711d7f899910e6649908a1803289690ebfc5'
MEDIA_CATALOGS = (
    ('movies', SOUND_RIGHT_END, 0x26F13, 105),
    ('gallery', 0x26F13, 0x29991, 294),
    ('eyecatches', 0x29991, MEDIA_END, 38),
)
DISC_PROMPTS = {
    'insert_prefix': ('ブレイブサーガ２のＤＩＳＣ　', (0x2C010, 0x2C07F, 0x2C0CB, 0x2C0FE, 0x2C16D, 0x2C1B9)),
    'insert_suffix': ('を%N入れてください。', (0x2C02E, 0x2C09D, 0x2C0E9, 0x2C11C, 0x2C18B, 0x2C1D7)),
    'checking': ('ＤＩＳＣをチェックしています。', (0x2C043, 0x2C131)),
    'missing': ('ＤＩＳＣが入っていません。%N', (0x2C062, 0x2C150)),
    'wrong': ('ＤＩＳＣがちがいます。%N', (0x2C0B2, 0x2C1A0)),
}
CATALOG_CONTROLS = {
    'swap_disc': (16, 56, 48, 8), 'hide_text': (64, 56, 32, 8),
    'previous': (240, 72, 16, 8), 'next': (240, 80, 16, 8),
}

SORT_RECTS = {'series': (72, 64, 56, 16), 'kana': (128, 64, 56, 16)}
KANA_RECTS = ((184, 64, 32, 16), (216, 64, 32, 16),
              *((x, 80, 32, 16) for x in range(0, 256, 32)))


def put_rows(data, offset, rows, width, *, right=False):
    for i, line in enumerate(rows):
        at = offset + i * (width + 1)
        original = data[at:at + width]
        if len(original) != width or 0 in original:
            raise ValueError(f'Unexpected MND row at {at:#x}')
        lab_menu.replace_string(data, at, original, compact_text(line, width, right=right))
    return offset + len(rows) * (width + 1)


def patch_entries(raw, text):
    data = bytearray(raw)
    offset = DIGEST
    if len(text['digest']) != len(DIGEST_ROWS):
        raise ValueError('Unexpected Digest entry count')
    for entry, slots in zip(text['digest'], DIGEST_ROWS):
        prose = textwrap.wrap(entry['text'], width=48, break_long_words=False, break_on_hyphens=False)
        lines = ([entry['date']] if entry['date'] else []) + prose
        if len(lines) > slots:
            raise ValueError(f'{entry["series"]} exceeds its {slots}-line Digest page')
        offset = put_rows(data, offset, lines + [''] * (slots - len(lines)), 48)
    if offset != UNIT_PROFILE_START:
        raise ValueError('Digest records no longer end at the unit profiles')
    for i, name in enumerate(SERIES_LABELS):
        offset = SERIES_NAMES + 25 * i
        lab_menu.replace_string(data, offset, data[offset:offset + 24], lab_menu.mnd_text(name, 12))
    if put_rows(data, SOUND_TITLES, text['sound'], 36) != SOUND_RIGHT:
        raise ValueError('Unexpected Sound List entry count')
    mirrored = (SOUND_RIGHT_END - SOUND_RIGHT) // 37
    put_rows(data, SOUND_RIGHT, text['sound'][:mirrored], 36, right=True)
    return bytes(data)


def wrap_profile(text, widths):
    """Reflow biography prose without changing the game's page or row allocations."""
    rows = []

    def width():
        if len(rows) >= len(widths):
            raise ValueError('biography needs more rows than its original page')
        return widths[len(rows)]

    for paragraph in text.split('\n'):
        line = ''
        for word in paragraph.split():
            combined = f'{line} {word}' if line else word
            if line and len(combined) > width():
                rows.append(line)
                combined = word
            if len(combined) > width():
                raise ValueError(f'word exceeds its biography row: {word}')
            line = combined
        width()
        rows.append(line)
    return rows + [''] * (len(widths) - len(rows))


def patch_profiles(raw, entries):
    if sha256(raw[PROFILE_START:PROFILE_END]).hexdigest() != PROFILE_SOURCE_SHA:
        raise ValueError('Unexpected Library character biography table')
    counts = struct.unpack_from(f'<{PROFILE_COUNT}H', raw, PROFILE_COUNT_TABLE)
    if len(entries) != PROFILE_COUNT:
        raise ValueError('Unexpected number of character biographies')
    output = bytearray(raw)
    offset = PROFILE_START
    for i, (count, entry) in enumerate(zip(counts, entries)):
        if entry['id'] != i or not entry['text'].strip():
            raise ValueError(f'Missing or misordered biography {i}')
        spans = []
        for _ in range(count):
            end = raw.index(0, offset, PROFILE_END)
            spans.append((offset, end))
            offset = end + 1
        try:
            lines = wrap_profile(entry['text'], [end - start for start, end in spans])
            for line, (start, end) in zip(lines, spans):
                lab_menu.replace_string(output, start, raw[start:end], compact_text(line, end - start))
        except ValueError as err:
            raise ValueError(f'Biography {i}: {err}') from err
    if offset != PROFILE_END:
        raise ValueError('Character biographies did not fill the original table')
    return bytes(output)


def patch_profile_archive(original):
    profiles = json.loads(PROFILE_TRANSLATION.read_text(encoding='utf-8'))
    return grp.edit_member(original, '008.MND', lambda raw: patch_profiles(raw, profiles))


def unit_profile_limits(count):
    side_rows = min(7, count)
    return [26] * side_rows + [50] * (count - side_rows)


def patch_unit_profiles(raw, entries):
    source = raw[UNIT_PROFILE_START:UNIT_PROFILE_END]
    if sha256(source).hexdigest() != UNIT_PROFILE_SOURCE_SHA:
        raise ValueError('Unexpected Library unit profile table')
    counts = struct.unpack_from(f'<{UNIT_PROFILE_COUNT}H', raw, UNIT_PROFILE_COUNT_TABLE)
    if len(entries) != len(counts):
        raise ValueError(f'Expected {len(counts)} Library unit profiles')

    pages = []
    original_widths = []
    original_lengths = bytearray()
    offset = 0
    for i, (count, entry) in enumerate(zip(counts, entries)):
        if entry['id'] != i or not entry['text'].strip():
            raise ValueError(f'Missing or misordered unit profile {i}')
        start = offset
        for _ in range(count):
            end = source.index(0, offset) + 1
            original_lengths.append(end - offset)
            offset = end
        original_widths.append(offset - start - count)
        limits = unit_profile_limits(count)
        try:
            rows = wrap_profile(entry['text'], limits)
        except ValueError as err:
            raise ValueError(f'Unit profile {i}: {err}') from err
        widths = [max(2, (len(row) + 1) // 2 * 2) for row in rows]
        pages.append((rows, widths, limits))

    # The game indexes the terminated rows by their stored byte lengths.
    # Share spare bytes between nearby pages within the original table.
    needed = [sum(widths) for _, widths, _ in pages]
    budgets = [max(used, minimum) for used, minimum in zip(original_widths, needed)]
    for i, (original, minimum) in enumerate(zip(original_widths, needed)):
        shortage = minimum - original
        if shortage <= 0:
            continue
        for donor in sorted(range(len(pages)), key=lambda j: abs(i - j)):
            extra = min(shortage, budgets[donor] - needed[donor])
            budgets[donor] -= extra
            shortage -= extra
            if shortage == 0:
                break
        if shortage:
            raise ValueError(f'Library unit profile table needs {shortage} more bytes')

    updated = bytearray()
    lengths = bytearray()
    for budget, (rows, widths, limits) in zip(budgets, pages):
        spare = budget - sum(widths)
        # Keep excess blank cells at the bottom so they do not delay the prose.
        for j in reversed(range(len(rows))):
            extra = min(spare, limits[j] - widths[j])
            widths[j] += extra
            spare -= extra
        if spare:
            raise ValueError('Unit profile padding exceeds the display bounds')
        for row, width in zip(rows, widths):
            updated.extend(compact_text(row, width))
            updated.append(0)
            lengths.append(width + 1)

    if offset != len(source) or len(updated) != len(source):
        raise ValueError('Unit profiles did not fill the original table')
    end = UNIT_PROFILE_LENGTH_TABLE + len(lengths)
    if raw[UNIT_PROFILE_LENGTH_TABLE:end] != original_lengths:
        raise ValueError('Unexpected Library unit profile length table')
    output = bytearray(raw)
    output[UNIT_PROFILE_LENGTH_TABLE:end] = lengths
    output[UNIT_PROFILE_START:UNIT_PROFILE_END] = updated
    return bytes(output)


def patch_unit_profile_archive(original):
    profiles = json.loads(UNIT_PROFILE_TRANSLATION.read_text(encoding='utf-8'))
    return grp.edit_member(original, '008.MND', lambda raw: patch_unit_profiles(raw, profiles))


def put_roster(data, start, end, names, *, right):
    offset = start
    for name in names:
        terminator = data.index(0, offset, end)
        width = terminator - offset
        if width not in (24, 26):
            raise ValueError(f'Unexpected roster field at {offset:#x}')
        lab_menu.replace_string(data, offset, data[offset:terminator], compact_text(name, width, right=right))
        offset = terminator + 1
    if offset != end:
        raise ValueError(f'Roster at {start:#x} did not fill its table')


def patch_catalog(raw, text):
    checks = (
        (0x217AE, ROSTER_END, 'c3e3b9bd9e3f3ef9b2b82ce12ed9d13694218a164e05714df50dc2b7dad191cd'),
        (SOUND_RIGHT_END, MEDIA_END, 'db9dc6bad3a4ac59b983c77d31605d0940ac7d0dac5809c8dcb1107eed3402e1'),
    )
    for start, end, expected in checks:
        if sha256(raw[start:end]).hexdigest() != expected:
            raise ValueError(f'Unexpected Library catalog at {start:#x}')

    data = bytearray(raw)
    for key, left, right, end, count in ROSTERS:
        names = text[key]
        if len(names) != count or not all(names):
            raise ValueError(f'Unexpected {key} roster length')
        put_roster(data, left, right, names, right=False)
        put_roster(data, right, end, names, right=True)
    for key, start, end, count in MEDIA_CATALOGS:
        names = text[key]
        if len(names) != count:
            raise ValueError(f'Unexpected {key} catalog length')
        blank = compact_text('', 36)
        for i, label in enumerate(names):
            at = start + i * 37
            if bool(label) == (raw[at:at + 36] == blank):
                raise ValueError(f'{key} entry {i} does not match the retail slot')
        if put_rows(data, start, names, 36) != end:
            raise ValueError(f'{key} catalog did not fill its table')

    for key, (source, offsets) in DISC_PROMPTS.items():
        original = [lab_menu.mnd_glyphs(line) for line in source.split('%N')]
        translated = text['disc_messages'][key]
        if len(translated) != len(original):
            raise ValueError(f'{key} changed its disc prompt control layout')
        # The disc number immediately follows the prefix as a separate native field.
        encoded = b'%N'.join(compact_text(line, len(slot), right=key == 'insert_prefix')
                             for line, slot in zip(translated, original))
        for offset in offsets:
            lab_menu.replace_string(data, offset, b'%N'.join(original), encoded)
    return bytes(data)


def patch_catalog_archive(original):
    text = json.loads(CATALOG_TRANSLATION.read_text(encoding='utf-8'))
    updated = grp.edit_member(original, '008.MND', lambda raw: patch_catalog(raw, text))

    def draw_controls(page):
        for key, rect in CATALOG_CONTROLS.items():
            lab_menu.draw_small(page, rect, text[key])

    return grp.edit_member(updated, 'MAINMENU.MFD', lambda raw: patch_atlas(raw, 16, draw_controls))


def patch_atlas(raw, offset, draw):
    atlas = tim.parse(raw, offset)
    if not atlas or (atlas['bpp'], atlas['w']) != (4, 256):
        raise ValueError('Unexpected Library texture layout')
    page = battle_ui.unpack(atlas['data'], atlas['w'], atlas['h'])
    draw(page)
    return raw[:atlas['data_off']] + battle_ui.pack(page) + raw[atlas['end']:]


def draw_sort(page, text, glyphs):
    for key, rect in SORT_RECTS.items():
        lab_menu.draw_large(page, rect, text[key], glyphs)
    if len(text['rows']) != len(KANA_RECTS):
        raise ValueError('Unexpected kana row count')
    for rect, label in zip(KANA_RECTS, text['rows']):
        lab_menu.draw_large(page, rect, label, glyphs)


def draw_system(page, text, glyphs):
    for y, width, key in ((8, 30, 'rumble'), (24, 65, 'messages')):
        region = page[y:y + 16, 10:10 + width]
        region[:] = 8
        mask = battle_ui.fusion(text[key], glyphs, width - 3, 12)
        battle_ui.paint(region, mask, 2, (16 - mask.height) // 2, 1, 6, 'offset')


def draw_world_map(page, text):
    for label, x in (('select', 120), ('confirm', 152)):
        lab_menu.draw_small(page, (x, 88, 32, 8), text[label])


def patch_archive(original):
    text = json.loads(TRANSLATION.read_text(encoding='utf-8'))
    glyphs = vwf.load_font()
    updated = grp.edit_member(original, '008.MND', lambda raw: patch_entries(raw, text))
    updated = grp.edit_member(updated, 'LIBRARY.MFD', lambda raw: patch_atlas(
        raw, 8, lambda page: draw_sort(page, text['sort'], glyphs)))
    updated = grp.edit_member(updated, 'SISTMCOM.TIM', lambda raw: patch_atlas(
        raw, 0, lambda page: draw_system(page, text['system'], glyphs)))
    updated = grp.edit_member(updated, 'MAINMENU.MFD', lambda raw: patch_atlas(
        raw, 16, lambda page: draw_world_map(page, text['world_map'])))
    return patch_unit_profile_archive(patch_profile_archive(patch_catalog_archive(updated)))


def patch_disc(disc):
    original = disc.read_file(lab_menu.ARCHIVE)
    replacement = patch_archive(original)
    sectors = {i // 2048: replacement[i:i + 2048] for i in range(0, len(original), 2048)
               if original[i:i + 2048] != replacement[i:i + 2048]}
    disc.write_file_sectors(lab_menu.ARCHIVE, sectors)
    return len(sectors)
