"""Localize the empty save list and title-screen loading warning."""
import json
from pathlib import Path

import numpy as np

import file_menu
import grp
import lzbs
import save_prompts
import tim
import uitext
import vwf

TRANSLATION = Path(__file__).resolve().parents[1] / 'work/translation/en/load-screen/prompts.en.json'
ARCHIVE = 'PACK_M.BIN'
EMPTY_SLOTS = {'005.MND': 0x3EBE, '009.MND': 0x44F7}
EMPTY_ORIGINAL = bytes.fromhex('8d83 5b81 6883 c582 ab82 e982 6683 5b81 5e83 aa82 a082 e882 dc82 b982 f182 4281')
LOADING_MEMBER = 'TITLE_C.LZ'
LOADING_TIM = 0xC2BC


def replace_empty(data, offset, text):
    """Keep the original string slot and use the MND renderer's native Latin glyphs."""
    length = len(EMPTY_ORIGINAL)
    end = offset + length
    if data[offset:end + 1] != EMPTY_ORIGINAL + b'\0':
        raise ValueError('Unexpected empty-save string or terminator')
    slots = length // 2
    if len(text) > slots:
        raise ValueError('Empty-save message exceeds its native string slot')
    sjis = uitext.fullwidth(text.ljust(slots)).encode('cp932')
    little_endian = bytearray(sjis)
    little_endian[::2], little_endian[1::2] = sjis[1::2], sjis[::2]
    return data[:offset] + bytes(little_endian) + data[end:]


def replace_loading(data, lines):
    decoded = lzbs.decompress(data)
    item = tim.parse(decoded, LOADING_TIM)
    if not item or (item['bpp'], item['w'], item['h']) != (4, 304, 32):
        raise ValueError('Unexpected title-screen loading panel dimensions')
    packed = np.frombuffer(item['data'], dtype=np.uint8).reshape(32, 152)
    pixels = np.stack((packed & 15, packed >> 4), axis=-1).reshape(32, 304)
    save_prompts.draw_prompt(pixels, lines, vwf.load_font())
    start = item['data_off']
    replacement = (pixels[:, 0::2] | pixels[:, 1::2] << 4).tobytes()
    decoded = decoded[:start] + replacement + decoded[start + len(replacement):]
    compressed = lzbs.compress(decoded, max_chain=96)
    if lzbs.decompress(compressed) != decoded:
        raise ValueError('Title-screen warning failed its compression round trip')
    return compressed


def patch_disc(disc, outdir=None):
    with TRANSLATION.open(encoding='utf-8') as file:
        text = json.load(file)
    original = disc.read_file(ARCHIVE)
    replacement = original
    for name, offset in EMPTY_SLOTS.items():
        replacement = grp.edit_member(replacement, name, lambda data: replace_empty(data, offset, text['empty']))
    replacement = grp.edit_member(replacement, LOADING_MEMBER, lambda data: replace_loading(data, text['loading']))
    replacement = file_menu.patch_archive(replacement)
    sectors = {i // 2048: replacement[i:i + 2048] for i in range(0, len(original), 2048)
               if original[i:i + 2048] != replacement[i:i + 2048]}
    disc.write_file_sectors(ARCHIVE, sectors)
    if outdir:
        folder = Path(outdir)
        folder.mkdir(exist_ok=True, parents=True)
        (folder / ARCHIVE).write_bytes(replacement)
    return len(sectors)
