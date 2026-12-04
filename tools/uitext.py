"""EXE UI text: unit names and weapon/attack/item names in the fixed Shift-JIS tables.

Unit names: 251 x 24-byte fields at EXE file 0x22A64 (RAM 0x80032264), 12 full-width chars,
padded with U+3000. Drawn by 0x800284D0 (fixed count, one glyph per 2 bytes); glyph ids
< 256 of the dialogue glyph table are drawn 8 px wide, which includes full-width digits,
A-Z and a few marks, so English goes in as full-width CAPITALS, no code change.
Source: work/glossary/names.json units[].en; names over 12 chars use ABBR below.
Weapon names: 653 x 22-byte fields at EXE file 0x24A3C (11 chars), same renderer;
source work/translation/en/ui_weapons.json (empty en = left Japanese).

    python tools/uitext.py check      list every unit name as it will appear
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bscodec   # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLOSS = os.path.join(ROOT, 'work', 'glossary', 'names.json')
UNIT_OFF, UNIT_N, UNIT_W = 0x22A64, 251, 12
WEAP_OFF, WEAP_N, WEAP_W = 0x24A3C, 653, 11          # RAM 0x8003423C, getter 0x80031DE8
WEAPONS = os.path.join(ROOT, 'work', 'translation', 'en', 'ui_weapons.json')
ABIL_OFF, ABIL_W = 0x2825C, 11                         # 5 ability names after the weapon table
ABILITIES = {0: ('回復', 'REPAIR'), 1: ('ドリル', 'DRILL'), 2: ('消火', 'DOUSE'),
             3: ('合体（変形）', 'COMB/MORPH'), 4: ('特殊防御', 'SP.GUARD')}

ABBR = {
    0: 'K.EXKAISER', 1: 'DRAGONKAISER', 2: 'G.EXKAISER', 5: 'A.FIGHBIRD', 7: 'G.FIGHBIRD',
    9: 'S.GUARDION', 10: 'THUNDERBARON', 13: 'G.DA-GARN GX', 14: 'PEGASUSSABER',
    16: 'SEVENCHANGER', 19: 'G.MIGHTGAINE', 20: 'BATTLEBOMBER', 24: 'B.MIGHTGAINE',
    29: 'F.J-DECKER', 34: 'S.BUILDTIGER', 41: 'G.GOLDRAN', 42: 'G.SILVERION',
    44: 'CAPT. SHARK', 49: 'S.F.DAGWON', 54: 'S.L.DAGWON', 56: 'SHADOWDAGWON',
    58: 'T.DAGWON', 59: 'SWORD. RYAN', 64: 'M.SPHERION', 65: 'G.BAAN GAAN',
    75: 'H.BAAN GAAN', 81: 'MIC SOUNDERS', 82: 'S.GAOGAIGAR', 97: 'Y. KATORI',
    106: 'R. CARDIFF', 118: 'GUY(HYPER)', 121: 'DET. ROBO', 157: 'FUG. ZONDER',
    159: 'BOWEL PRIM.', 162: 'HEART PRIM.', 164: 'S.J-DECKER', 168: 'DESERTGUNNER',
    170: 'EVIL SOLDIER', 181: 'B.TYPHOON', 184: 'S.MIFUNE', 188: 'B.FLYFISH',
    205: 'T.GEIST', 229: 'D.MALEFIC', 241: 'D.GUILDION', 249: 'TRIOGESS',
}


def fullwidth(text):
    out = ''
    for c in text.upper():
        if c == ' ':
            out += '　'
        elif '!' <= c <= '~':
            out += chr(ord(c) + 0xFEE0)
        else:
            raise ValueError('char %r' % c)
    return out


def narrow_ok(fw):
    t = bscodec.table()
    return all(c in t and t.index(c) < 256 for c in fw)


def unit_names():
    g = json.load(open(GLOSS, encoding='utf-8'))
    out = {}
    for e in g['units']:
        if not e['en']:
            continue
        en = ABBR.get(e['id'], e['en'])
        en = en.replace('’', "'")
        fw = fullwidth(en)
        assert len(fw) <= UNIT_W, (e['id'], en)
        assert narrow_ok(fw), (e['id'], en, [c for c in fw if not narrow_ok(c)])
        out[e['id']] = fw
    return out


def weapon_names():
    rows = json.load(open(WEAPONS, encoding='utf-8'))['rows']
    assert len(rows) == WEAP_N
    out = {}
    for r in rows:
        if not r['en']:
            continue
        fw = fullwidth(r['en'])
        assert len(fw) <= WEAP_W, (r['id'], r['en'])
        assert narrow_ok(fw), (r['id'], r['en'], [c for c in fw if not narrow_ok(c)])
        out[r['id']] = fw
    return out


def put_table(exe, off0, width, names, check_ja=None):
    for i, fw in names.items():
        off = off0 + i * 2 * width
        if check_ja is not None:
            old = bytes(exe[off:off + 2 * width]).decode('cp932').rstrip('　\x00')
            assert old == check_ja[i], (i, old, check_ja[i])
        b = fw.ljust(width, '　').encode('cp932')
        assert len(b) == 2 * width
        exe[off:off + len(b)] = b
    return len(names)


def patch_exe(exe):
    exe = bytearray(exe)
    n_u = put_table(exe, UNIT_OFF, UNIT_W, unit_names())
    ja = {r['id']: r['ja'] for r in json.load(open(WEAPONS, encoding='utf-8'))['rows']}
    n_w = put_table(exe, WEAP_OFF, WEAP_W, weapon_names(), ja)
    n_a = put_table(exe, ABIL_OFF, ABIL_W, {i: fullwidth(e) for i, (j, e) in ABILITIES.items()},
                    {i: j for i, (j, e) in ABILITIES.items()})
    return bytes(exe), [(0x80032264, 'unit names', n_u), (0x8003423C, 'weapon names', n_w),
                        (0x80037A5C, 'ability names', n_a)]


if __name__ == '__main__':
    def plain(fw):
        return ''.join(chr(ord(c) - 0xFEE0) if c != '　' else ' ' for c in fw)
    if sys.argv[1] == 'check':
        for uid, fw in sorted(unit_names().items()):
            print('unit', uid, plain(fw))
        for wid, fw in sorted(weapon_names().items()):
            print('weapon', wid, plain(fw))
