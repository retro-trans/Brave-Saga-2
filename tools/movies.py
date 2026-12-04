"""Render and insert transparent English subtitles into Brave Saga 2's STR movies."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import struct
import subprocess

from PIL import Image, ImageDraw, ImageFont

from build_disc import Disc, SECTOR


ROOT = Path(__file__).resolve().parent.parent
RETAIL = tuple(ROOT / f'Brave Saga 2 (Japan) (Disc {n}).bin' for n in (1, 2))
WORK = ROOT / 'work' / 'build' / 'movies'
TRANSLATIONS = ROOT / 'work' / 'translation' / 'en' / 'movies.en.json'
SOURCE = ROOT / 'tools' / 'MovieOverlay.java'
WIDTH, HEIGHT = 320, 240
FPS = 15
SCALE = 4
MAX_WIDTH = 284
FONT_PATH = Path(os.environ.get('BRAVE_SUBTITLE_FONT',
                               Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / 'arialbd.ttf'))


def checked_run(args):
    result = subprocess.run([str(arg) for arg in args], capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr or result.stdout)
    return result.stdout.strip()


def compile_encoder():
    lib = os.environ.get('JPSXDEC_JAR')
    jar = Path(lib).resolve() if lib else next((WORK / 'vendor').rglob('jpsxdec.jar'), None)
    if not jar or not jar.is_file():
        raise FileNotFoundError('Set JPSXDEC_JAR to the jPSXdec 2.1 beta jar. See docs/MOVIES.md.')
    classes = WORK / 'classes'
    classes.mkdir(parents=True, exist_ok=True)
    checked_run(['javac', '--release', '8', '-cp', jar, '-d', classes, SOURCE])
    return os.pathsep.join(map(str, (classes, jar)))


@lru_cache(maxsize=None)
def subtitle_font():
    return ImageFont.truetype(str(FONT_PATH), 16 * SCALE)


def width(text):
    return subtitle_font().getlength(text) / SCALE


def lines_for(text):
    if '\n' in text:
        lines = text.split('\n')
    elif width(text) <= MAX_WIDTH:
        lines = [text]
    else:
        words = text.split()
        splits = [(' '.join(words[:i]), ' '.join(words[i:])) for i in range(1, len(words))]
        if not splits:
            raise ValueError('Subtitle has an oversized word: ' + text)
        # Give the eye a reasonably balanced pair of lines, keeping the original wording.
        lines = min(splits, key=lambda pair: max(map(width, pair)))
    if not 1 <= len(lines) <= 2 or any(not line or width(line) > MAX_WIDTH for line in lines):
        raise ValueError('Subtitle exceeds two lines at 320 px: ' + text)
    return lines


def render(cues, image_path):
    img = Image.new('RGBA', (WIDTH * SCALE, HEIGHT * SCALE))
    draw = ImageDraw.Draw(img)
    occupied = set()
    for kind, position, text in cues:
        if position in occupied:
            raise ValueError('Two simultaneous subtitles at ' + position)
        occupied.add(position)
        if kind == 'lyric':
            text = '♪ ' + text + ' ♪'
        lines = lines_for(text)
        baseline = 33 if position == 'top' else 219 - 18 * (len(lines) - 1)
        for line in lines:
            draw.text((WIDTH * SCALE // 2, baseline * SCALE), line, anchor='ms',
                      font=subtitle_font(), fill='white', stroke_width=round(1.6 * SCALE),
                      stroke_fill=(8, 8, 8, 255))
            baseline += 18
    img.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS).save(image_path)


def raw_movie(disc, entry):
    disc.f.seek(entry.lba * SECTOR)
    return disc.f.read(((entry.size + 2047) // 2048) * SECTOR)


def video_sector(raw, offset=0):
    return raw[offset + 18] & 0x6e == 0x48 and raw[offset + 24:offset + 28] == b'\x60\x01\x01\x80'


def clock(raw):
    video = []
    first_audio = None
    for offset in range(0, len(raw), SECTOR):
        if raw[offset + 18] & 4 and first_audio is None:
            first_audio = offset // SECTOR
        if video_sector(raw, offset) and raw[offset + 28:offset + 30] == b'\0\0':
            _, frame = struct.unpack_from('<HI', raw, offset + 30)
            video.append(frame)
    if not video or video != list(range(1, len(video) + 1)) or first_audio is None:
        raise ValueError('Unexpected movie timing or incomplete source')
    return len(video), first_audio


def plan_clip(data, frames, folder):
    active = [[] for _ in range(frames)]
    for cue in data['cues']:
        start, end = cue['start'], cue['end']
        text = cue['en']
        kind = cue.get('kind', 'dialogue')
        position = cue.get('position', 'bottom')
        if kind not in ('dialogue', 'lyric', 'sign') or position not in ('top', 'bottom'):
            raise ValueError('Unexpected subtitle style: ' + str(cue))
        if not text or text != text.strip() or not 0 <= start < end <= frames / FPS:
            raise ValueError('Invalid subtitle cue: ' + str(cue))
        first = math.ceil(start * FPS - 1e-6)
        last = math.ceil(end * FPS - 1e-6)
        if last <= first:
            raise ValueError('Subtitle spans zero frames: ' + str(cue))
        for frame in range(first, last):
            active[frame].append((kind, position, text))

    plans = []
    overlays = {}
    i = 0
    while i < frames:
        j = i + 1
        while j < frames and active[i] == active[j]:
            j += 1
        if active[i]:
            key = tuple(active[i])
            if key not in overlays:
                name = 'overlay-%03d.png' % len(overlays)
                render(key, folder / name)
                overlays[key] = name
            plans.append('%d\t%d\t%s\n' % (i + 1, j, overlays[key]))
        i = j
    plan = folder / 'plan.tsv'
    plan.write_text(''.join(plans), encoding='utf-8')
    return plan


def encode_clip(name, data, source_path, entry, classpath):
    folder = WORK / 'rendered' / name
    folder.mkdir(parents=True, exist_ok=True)
    with open(source_path, 'rb') as stream:
        stream.seek(entry.lba * SECTOR)
        raw = stream.read(((entry.size + 2047) // 2048) * SECTOR)
    frames, start_audio = clock(raw)
    report = {'video_frames': frames, 'first_xa_sector': start_audio, 'cues': len(data['cues'])}
    if not data['cues']:
        if not data.get('note'):
            raise ValueError(name + ' needs a reason for having no cues')
        return None, report
    plan = plan_clip(data, frames, folder)
    source, output = folder / 'retail.mov', folder / 'english.mov'
    # Include everything that changes frame encoding, including the overlay font.
    digest = sha256(raw)
    for dependency in (plan, FONT_PATH, Path(__file__), SOURCE, Path(classpath.split(os.pathsep)[-1])):
        digest.update(dependency.read_bytes())
    support_jar = Path(classpath.split(os.pathsep)[-1]).with_name('jpsxdec-lib.jar')
    if support_jar.is_file():
        digest.update(support_jar.read_bytes())
    for filename in sorted({row.split('\t')[-1] for row in plan.read_text(encoding='utf-8').splitlines()}):
        digest.update((folder / filename).read_bytes())
    fingerprint = digest.hexdigest()
    cache = folder / 'encoding.json'
    if cache.is_file() and output.is_file():
        cached = json.loads(cache.read_text(encoding='utf-8'))
        if cached['input'] == fingerprint and cached['output'] == sha256(output.read_bytes()).hexdigest():
            report.update(cached['frames'])
            return output, report
    source.write_bytes(raw)
    result = checked_run(['java', '-Xmx512m', '-Djava.awt.headless=true', '-cp', classpath,
                          'MovieOverlay', source, plan, output])
    decoded, modified, recompressed = map(int, result.split())
    if decoded != frames or not modified:
        raise ValueError('Encoder did not process the expected frames')
    stats = {'edited_frames': modified, 'fully_reencoded_frames': recompressed}
    cache.write_text(json.dumps({'input': fingerprint, 'output': sha256(output.read_bytes()).hexdigest(),
                                 'frames': stats}), encoding='utf-8')
    report.update(stats)
    return output, report


def manifest():
    return json.loads(TRANSLATIONS.read_text(encoding='utf-8'))


def patch(disc, payloads):
    report = {}
    for name, (output, stats) in payloads.items():
        path = name + '.MOV'
        if path not in disc.entries:
            continue
        report[name] = stats.copy()
        if output:
            report[name]['rewritten_sectors'] = disc.write_raw_sectors(path, output.read_bytes())
    return report


def movie_entries(source_paths):
    entries = {}
    for source_path in source_paths:
        source = Disc(source_path, 'rb')
        try:
            for entry in source.entries.values():
                if not entry.path.endswith('.MOV'):
                    continue
                name = entry.path[:-4]
                if name in entries:
                    first_path, first_entry = entries[name]
                    first = Disc(first_path, 'rb')
                    try:
                        a, b = raw_movie(first, first_entry), raw_movie(source, entry)
                    finally:
                        first.close()
                    # Sector addresses can differ between discs. The XA subheaders and payloads match.
                    if len(a) != len(b) or any(a[i + 16:i + SECTOR] != b[i + 16:i + SECTOR]
                                                for i in range(0, len(a), SECTOR)):
                        raise ValueError(f'Different movie data for {name} on both discs')
                else:
                    entries[name] = (source_path, entry)
        finally:
            source.close()
    return entries


def stage(source_paths, data, selected=None):
    entries = movie_entries(source_paths)
    if selected is None and set(data) != set(entries):
        raise ValueError('Movie manifest does not match retail: ' + str(sorted(set(data) ^ set(entries))))
    pending = sorted(entries if selected is None else set(selected))
    classpath = compile_encoder() if any(data[name]['cues'] for name in pending) else None
    payloads = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        tasks = {name: pool.submit(encode_clip, name, data[name], *entries[name], classpath)
                 for name in pending}
        for name, task in tasks.items():
            try:
                payloads[name] = task.result()
            except Exception as exc:
                raise RuntimeError('Could not subtitle ' + name) from exc
            print(name, payloads[name][1], flush=True)
    return payloads


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('clip', nargs='*', help='Optional movie IDs, such as VBS096')
    parser.add_argument('--manifest', type=Path, default=TRANSLATIONS, help='Cue JSON to use for preview')
    args = parser.parse_args()
    stage(RETAIL, json.loads(args.manifest.read_text(encoding='utf-8')), args.clip or None)
