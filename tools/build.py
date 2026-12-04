"""Build the English disc images.

    python tools/build.py <version>        e.g. 0.1.10

Output: work/output/Brave Saga 2 (English v<version>) (Disc 1).bin/.cue and (Disc 2)
Steps:
  1. SLPS_025.80 / SLPS_025.81 <- dialogue VWF and battle animation skip (tools/vwf.py)
  2. EVENTGRP.BIN <- event scripts rebuilt from work/translation/en/events (tools/script.py)
  1b. unit names in the EXE table (tools/uitext.py)
  3. PACK_M.BIN   <- title credit, load prompts, and Laboratory menus
  4. VBS*.MOV     <- English movie subtitles (tools/movies.py)
  4b. EMAP.BIN   <- English prologue and chapter title cards
  4c. SYSDATA.BIN / EMAP.BIN <- English save prompts and GaoGaiGar wordmark (tools/save_prompts.py)
  4d. TMAP.BIN / SYSDATA.BIN / BTLBG.BIN <- English tactical battle interface (tools/battle_ui.py)
  5. SLPS_025.80 / SLPS_025.81 <- Start skip for STR movies (tools/movie_skip.py)
Writes work/output/build_<version>.json (patch records, fit report, file sizes).
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import battle_ui    # noqa: E402
import chapter_cards # noqa: E402
import grp           # noqa: E402
import lab_menu      # noqa: E402
import custom_weapon  # noqa: E402
import data_room      # noqa: E402
import library_menu  # noqa: E402
import load_prompts  # noqa: E402
import movie_skip    # noqa: E402
import movies        # noqa: E402
import prologue_card # noqa: E402
import save_prompts  # noqa: E402
import script        # noqa: E402
import title_credit  # noqa: E402
import uitext        # noqa: E402
import vwf           # noqa: E402
from build_disc import Disc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISCS = [
    (1, os.path.join(ROOT, 'Brave Saga 2 (Japan) (Disc 1).bin'), 'SLPS_025.80', 'disc1'),
    (2, os.path.join(ROOT, 'Brave Saga 2 (Japan) (Disc 2).bin'), 'SLPS_025.81', 'disc2'),
]
GRP = os.path.join(ROOT, 'work', 'source', 'grp')
BUILD = os.path.join(ROOT, 'work', 'build')
OUT = os.path.join(ROOT, 'work', 'output')


def stage_group(name, replacements):
    """Copy work/source/grp/<name> to work/build/grp/<name>, overwrite files, return archive bytes."""
    src = os.path.join(GRP, name)
    dst = os.path.join(BUILD, 'grp', name)
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    for fn, data in replacements.items():
        assert os.path.exists(os.path.join(dst, fn)), fn
        open(os.path.join(dst, fn), 'wb').write(data)
    out = os.path.join(BUILD, name + '.BIN')
    grp.build(dst, out)
    return open(out, 'rb').read()


def out_base(version, n):
    return 'Brave Saga 2 (English v%s) (Disc %d)' % (version, n)


def main(version, only=None):
    os.makedirs(BUILD, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    log = {'version': version}
    movie_payloads = movies.stage(movies.RETAIL, movies.manifest())

    exes = {}
    for n, _, exe_name, sub in DISCS:
        exe, rec = vwf.patch_exe(open(os.path.join(ROOT, 'work', 'source', sub, exe_name), 'rb').read())
        exe, rec2 = title_credit.patch_exe(exe)
        exe, rec3 = uitext.patch_exe(exe)
        exe, rec4 = movie_skip.patch_exe(exe)
        exe = battle_ui.patch_exe(exe)
        log['exe_patches'] = [('%08X' % a, k, w) for a, k, w in rec + rec2 + rec3 + rec4]
        log['exe_patches'].append(('80033E0E', 'Rumble sprite width', battle_ui.RUMBLE_WIDTH))
        open(os.path.join(BUILD, exe_name), 'wb').write(exe)
        exes[n] = exe

    evdir = os.path.join(BUILD, 'events')
    report = script.build(evdir)
    log['fit_problems'] = report
    evts = {fn: open(os.path.join(evdir, fn), 'rb').read() for fn in os.listdir(evdir)}
    orig = {fn: os.path.getsize(os.path.join(GRP, 'EVENTGRP', fn)) for fn in evts}
    changed = {fn: d for fn, d in evts.items() if d != open(os.path.join(GRP, 'EVENTGRP', fn), 'rb').read()}
    log['events_changed'] = {fn: [orig[fn], len(d)] for fn, d in sorted(changed.items())}
    eventgrp = stage_group('EVENTGRP', changed)

    replace = {'EVENTGRP.BIN': eventgrp}
    replace['PACK_M.BIN'] = title_credit.build_pack_m(version, os.path.join(BUILD, 'title'))
    log['title_credit'] = 'github.com/retro-trans v%s' % version

    log['sizes'] = {k: len(v) for k, v in replace.items()}
    for n, src_bin, exe_name, _ in DISCS:
        if only and n not in only:
            continue
        base = out_base(version, n)
        out_bin = os.path.join(OUT, base + '.bin')
        d = Disc.open_copy(src_bin, out_bin)
        try:
            d.replace(exe_name, exes[n])
            for k, v in replace.items():
                d.replace(k, v)
            load = load_prompts.patch_disc(d)
            log.setdefault('load_prompts', {})[str(n)] = load
            log.setdefault('laboratory_menu', {})[str(n)] = lab_menu.patch_disc(d)
            log.setdefault('custom_weapon', {})[str(n)] = custom_weapon.patch_disc(d)
            log.setdefault('data_room', {})[str(n)] = data_room.patch_disc(d)
            log.setdefault('library_menu', {})[str(n)] = library_menu.patch_disc(d)
            card = prologue_card.patch_disc(d, os.path.join(BUILD, 'prologue-card'))
            log.setdefault('prologue_card', {})[str(n)] = card
            log['sizes'][prologue_card.ARCHIVE] = card['bytes']
            log.setdefault('chapter_cards', {})[str(n)] = chapter_cards.patch_disc(
                d, os.path.join(BUILD, 'chapter-cards'))
            save = save_prompts.patch_disc(d, os.path.join(BUILD, 'save-prompts'))
            log.setdefault('save_prompts', {})[str(n)] = save
            log.setdefault('battle_ui', {})[str(n)] = battle_ui.patch_disc(d)
            log.setdefault('movies', {})[str(n)] = movies.patch(d, movie_payloads)
        finally:
            d.close()
        with open(os.path.join(OUT, base + '.cue'), 'w', newline='\r\n') as fh:
            fh.write('FILE "%s.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n' % base)
        log['sizes']['disc%d' % n] = os.path.getsize(out_bin)
        print('built', out_bin)
    json.dump(log, open(os.path.join(OUT, 'build_%s.json' % version), 'w'), indent=1)
    print('%d event files changed, %d fit problems' % (len(changed), len(report)))


if __name__ == '__main__':
    only = [int(a) for a in sys.argv[2:]] or None
    main(sys.argv[1], only)
