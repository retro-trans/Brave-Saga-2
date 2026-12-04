"""Check every movie in both built discs against the retail sectors and cue plan."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
import struct
import subprocess

from build import OUT, out_base
from build_disc import Disc, SECTOR
from cdsector import make_form1
from movies import FPS, RETAIL, manifest, raw_movie, video_sector


def decode(raw, expected):
    result = subprocess.run(
        ['ffmpeg', '-v', 'error', '-xerror', '-f', 'psxstr', '-i', 'pipe:0',
         '-map', '0:v:0', '-fps_mode', 'passthrough', '-progress', 'pipe:1', '-f', 'null', '-'],
        input=raw, capture_output=True, check=True,
    )
    counts = [int(line.split(b'=')[1]) for line in result.stdout.splitlines()
              if line.startswith(b'frame=')]
    if not counts or counts[-1] != expected:
        raise ValueError(f'Decoded {counts[-1:]}, expected {expected} frames')


def check_clip(retail, patched, start_lba, data):
    expected_frames = set()
    for cue in data['cues']:
        first = math.ceil(cue['start'] * FPS - 1e-6) + 1
        last = math.ceil(cue['end'] * FPS - 1e-6)
        expected_frames.update(range(first, last + 1))

    video_frames = 0
    changed_frames = set()
    changed_sectors = 0
    for i in range(0, len(retail), SECTOR):
        old = retail[i:i + SECTOR]
        new = patched[i:i + SECTOR]
        video = video_sector(old)
        if video and old[28:30] == b'\0\0':
            video_frames += 1
        if new == old:
            continue
        sector = start_lba + i // SECTOR
        if (not video or new[:36] != old[:36] or new[40:44] != old[40:44]
                or new[46:48] != old[46:48] or new[50:56] != old[50:56]):
            raise ValueError(f'Retail STR layout or audio changed at LBA {sector}')
        if make_form1(sector, new[16:20], new[24:2072]) != new:
            raise ValueError(f'Invalid sector EDC/ECC at LBA {sector}')
        frame = struct.unpack_from('<I', new, 32)[0]
        changed_frames.add(frame)
        changed_sectors += 1
    if changed_frames != expected_frames:
        raise ValueError(f'Edited frames differ from cues: {sorted(changed_frames ^ expected_frames)[:20]}')
    decode(patched, video_frames)
    return video_frames, changed_sectors


def check_disc(n, version, translations):
    original = Disc(RETAIL[n - 1], 'rb')
    patched = Disc(Path(OUT) / (out_base(version, n) + '.bin'), 'rb')
    report = {}
    try:
        for path, entry in sorted(original.entries.items()):
            if not path.endswith('.MOV'):
                continue
            edited = patched.entries[path]
            if (entry.lba, entry.size) != (edited.lba, edited.size):
                raise ValueError(f'Disc {n} {path}: movie moved or changed size')
            try:
                frames, sectors = check_clip(raw_movie(original, entry), raw_movie(patched, edited),
                                             entry.lba, translations[Path(path).stem])
            except (ValueError, subprocess.CalledProcessError) as error:
                raise RuntimeError(f'Disc {n} {path}: {getattr(error, "stderr", None) or error}') from error
            report[path] = {'decoded_frames': frames, 'checked_sectors': sectors}
            print(f'Disc {n} {path}: {frames} decoded frames, {sectors} edited sectors', flush=True)
    finally:
        original.close()
        patched.close()
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version', help='English build version, such as 0.1.1')
    args = parser.parse_args()
    translations = manifest()
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda n: check_disc(n, args.version, translations), (1, 2)))
    path = Path(OUT) / f'build_{args.version}.json'
    log = json.loads(path.read_text(encoding='utf-8'))
    log['movie_verification'] = dict(zip(('1', '2'), results))
    path.write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
