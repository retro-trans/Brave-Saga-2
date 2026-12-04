"""Localize save-slot labels, the world map, and memory-card file menus."""
from hashlib import sha256
import json
from pathlib import Path

import grp
from lab_menu import mnd_glyphs, replace_string
from menu_font import compact_text

ARCHIVE = 'PACK_M.BIN'
TRANSLATION = Path(__file__).resolve().parents[1] / 'work/translation/en/load-screen/file-selection.en.json'
LOCATION_WIDTH = 24
LOCATION_COUNT = 41
MAP_LOCATION_COUNT = 33
LOCATION_OFFSETS = {'005.MND': 0x3EF2, '006.MND': 0x37F0, '009.MND': 0x4518, '010.MND': 0x3524}
FILE_LOCATIONS_SHA = 'fb554529b387ee7b73bc561567417312d57657d1fd9aa03ab01a213cd42d26d1'
MAP_LOCATIONS_SHA = 'cde77407e4a640da2d8785c270267ea67f4e7a3baadbd6585e96e7a88eb27de2'

# Native string offsets for the Main Computer, title Load Game, and clear-data flow.
CARD_WARNING = 'メモリーカードをぬかないでください。'
PROMPTS = {
    'card_missing': ('メモリーカードがささっていません。', (0x3E50,), (0x44D4,), (0x8357,)),
    'card_full': ('メモリーカードの空きブロックがたりません。%Nセーブには２ブロック必要です。',
                  (0x3E73,), (), (0x837A,)),
    'invalid_location': ('拠点番号がヘンです', (0x3EDF,), (), ()),
    'saving': ('セーブしています。%N' + CARD_WARNING, (0x4346,), (), (0x853F,)),
    'save_unavailable': ('セーブできませんでした。', (0x437F, 0x4562), (), (0x843F, 0x8578)),
    'saved': ('セーブしました。', (0x4398, 0x457B), (), (0x8458, 0x8591)),
    'save_failed': ('セーブに失敗しました。', (0x43A9, 0x458C), (), (0x8469, 0x85A2)),
    'loading': ('ロードしています。%N' + CARD_WARNING, (0x43FA,), (0x49B3,), ()),
    'load_unavailable': ('ロードできませんでした。', (0x4433,), (0x49EC,), ()),
    'loaded': ('ロードしました。', (0x444C,), (0x4A05,), ()),
    'load_failed': ('ロードに失敗しました。', (0x445D,), (0x4A16,), ()),
    'extra_choices': ('はい%Nいいえ', (0x4474,), (0x4A2D,), (0x85D6,)),
    'extra_event': ('エクストライベントを見ますか？', (0x4481,), (0x4A3A,), ()),
    'formatting': ('フォーマットしています。%N' + CARD_WARNING, (0x44A0,), (0x4AB6,), (0x83E2,)),
    'format_failed': ('フォーマットに失敗しました。', (0x44DF,), (0x4AF5,), (0x8421,)),
    'formatted': ('フォーマットしました。', (0x44FC,), (0x4B12,), ()),
    'formatted_saving': ('フォーマットしました、セーブしています。%N' + CARD_WARNING, (0x4513,), (), ()),
    'format_confirm': ('メモリーカードがフォーマットされていません。%Nフォーマットしますか？',
                       (0x45A4,), (0x4B29,), (0x82ED,)),
    'format_choices': ('フォーマットする%Nフォーマットしない', (0x45E9,), (0x4B6E,), (0x8332,)),
    'other_game': ('ほかのソフトのデータです', (0x461B, 0x4676), (0x4A66,), (0x8669,)),
    'no_data': ('データがありません', (0x468F,), (0x4A7F,), ()),
    'suspended': ('中断データ', (0x4645, 0x46A2), (0x4A92,), (0x8693,)),
    'formatted_saving_clear': ('フォーマットしました、クリアデータのセーブ中%Nです。　' + CARD_WARNING,
                              (), (), (0x34C9,)),
    'save_clear': ('クリアデータをセーブします。', (), (), (0x83C5, 0x8480, 0x8522, 0x85B9, 0x85E3)),
    'checking': ('メモリーカードのチェックをしています。%Nメモリーカードをぬかないで下さい。',
                 (), (), (0x849D, 0x8611)),
    'save_clear_confirm': ('よろしいですか？', (), (), (0x8600,)),
}
PROMPT_MEMBERS = ('005.MND', '009.MND', '010.MND')


def encode_prompt(lines, size, key):
    if any(len(line) > 46 for line in lines):
        raise ValueError(f'{key} exceeds the width of the file menu dialog')
    encoded = b'%N'.join(compact_text(line, (len(line) + 1) & ~1) for line in lines)
    if len(encoded) > size:
        raise ValueError(f'{key} exceeds its native MND string slot')
    return encoded + compact_text('', size - len(encoded))


def edit_member(raw, member, translation):
    data = bytearray(raw)
    on_world_map = member == '006.MND'
    count = MAP_LOCATION_COUNT if on_world_map else LOCATION_COUNT
    start = LOCATION_OFFSETS[member]
    stride = LOCATION_WIDTH + 1
    expected_sha = MAP_LOCATIONS_SHA if on_world_map else FILE_LOCATIONS_SHA
    if sha256(raw[start:start + count * stride]).hexdigest() != expected_sha:
        raise ValueError(f'Unexpected location table in {member}')
    locations = translation['locations']
    if len(locations) != LOCATION_COUNT:
        raise ValueError('Unexpected number of file menu locations')
    for i, name in enumerate(locations[:count]):
        offset = start + i * stride
        if on_world_map:
            # The globe keeps its unused opening row blank and centers the location labels.
            name = (name if i else '').center(LOCATION_WIDTH)
        replace_string(data, offset, raw[offset:offset + LOCATION_WIDTH], compact_text(name, LOCATION_WIDTH))

    if member in PROMPT_MEMBERS:
        index = PROMPT_MEMBERS.index(member)
        for key, (source, *copies) in PROMPTS.items():
            if not copies[index]:
                continue
            original = b'%N'.join(mnd_glyphs(line) for line in source.split('%N'))
            lines = translation['messages'][key]
            if len(lines) != len(source.split('%N')):
                raise ValueError(f'{key} no longer has its native line count')
            encoded = encode_prompt(lines, len(original), key)
            for offset in copies[index]:
                replace_string(data, offset, original, encoded)
    return bytes(data)


def patch_archive(original):
    translation = json.loads(TRANSLATION.read_text(encoding='utf-8'))
    for member in LOCATION_OFFSETS:
        original = grp.edit_member(original, member, lambda data: edit_member(data, member, translation))
    return original
