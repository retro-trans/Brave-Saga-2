# Brave Saga 2 movie subtitles

Press **Start** on controller 1 during a movie to skip it. This works from the
first viewing in v0.1.2. If Start is already held as the movie begins, release
it and press it again.

The two discs contain 82 STR movie entries with 80 distinct clips. VBS099 and VBS104
are each present on both discs. The cue sheet is
`work/translation/en/movies.en.json`. Edit `movies.json` and regenerate the English
copy with `python tools/strip_jp.py`. Cue times are seconds from the first video
frame at 15 fps. Use `kind: lyric` for sung lines and `position: top` when a lyric
overlaps spoken dialogue.

Subtitles use 16-pixel Arial Bold in the original 320 × 240 picture. White glyphs
have a narrow black outline. The space between and around glyphs is transparent.
The renderer measures each line, allows up to two lines per cue, and keeps text
inside a CRT-safe margin.

## Build and verify

Use Python with Pillow, a JDK 9 or later, and the unpacked jPSXdec 2.1 beta release.
Place `jpsxdec.jar` and `jpsxdec-lib.jar` together in `work/build/movies/vendor/`
or set `JPSXDEC_JAR` to the path of the first jar. Set `BRAVE_SUBTITLE_FONT` if
Arial Bold is outside the Windows font folder. [jPSXdec 2.1 beta](https://github.com/m35/jpsxdec/releases/tag/v2.1)

- `python tools/movies.py VBS096 VBS097` stages the two opening clips under
  `work/build/movies/rendered/`. FFmpeg can read a staged clip with
  `ffmpeg -f psxstr -i english.mov -c:v libx264 -c:a aac preview.mp4`.
- `python tools/build.py 0.1.4` builds both local disc images.
- `python tools/check_movies.py 0.1.4` decodes every output clip with FFmpeg and
  checks the movie extents, timed frame sets, unchanged XA and other non-video
  sectors, and the EDC and ECC of each edited sector. The build report records
  the per-disc counts.

## Translation review

The accuracy pass inventoried the audio and picture for all 80 distinct movies.
It compared Japanese speech-recognition results with targeted windows, isolated
vocals where needed, the game's event dialogue, and its glossary. Five clips
have matching audio edits in the first Brave Saga project. Their captions were
aligned to the second game's recordings.

- **VBS096 and VBS097** use the two verses and choruses of Naoko Shirakami's
  “CROSSOVER (Because You're Not Alone).” Each movie has its own timed lyrics.
  [Sunrise World](https://www.sunrise-world.net/news/news_ttl.php?offset=20&title_id=161)
  [JOYSOUND song credits](https://www.joysound.com/web/search/song/35991)
- **VBS022 and VBS031** use “Let's Go, Might Gaine!” and “Great Dash!!”
  [Sunrise's Might Gaine music credits](https://www.mightgaine.net/news/?id=19294)
- **VBS006, VBS015, VBS020, VBS083, and VBS094** gained combination calls or
  names after a second audio pass. Music and effects make some boundaries
  approximate. VBS001 and VBS010 use the transformation reveal and matching
  franchise calls to resolve words obscured by effects.
- **VBS002, VBS019, VBS040, and VBS060** contain music and effects. No intelligible
  speech was found in the audio review.

The editorial pass checked line breaks, character names, command wording, and
lyric flow. Proofreading checked punctuation, cue order, overlaps, and measured
line fit. VBS090 and VBS091 retain their spoken Latin incantations.

Version 0.1.1 has 170 dialogue cues and 48 lyric cues. The disc check decoded
41,713 frames across all 82 movie entries and verified EDC and ECC in 49,255
edited sectors. Applying each Xdelta patch to its Japanese disc reproduced
the corresponding English build's SHA-256. DuckStation displayed the version
credit on the Disc 1 title screen and returned normally after playing the
subtitled VBS103 through the game's movie player.

In v0.1.2, the movie player returned normally after a first-view skip on
each disc and a repeat-view skip on Disc 1. The Disc 1 checks also covered
holding Start before a fresh press and letting VBS103 play to completion.
The disc check revalidated all 82 movie entries.

## PlayStation hardware

The centered “For The 21st Century” card and its moving starfield are baked into
both opening movies. They were checked for the stray lettering that the first
Brave Saga fixed in v0.10.14. Both openings were clean.

The movie patch edits Form 1 STRv2 video sectors in place. Each movie keeps its
original LBA, size, audio interleave, video dimensions, frame numbers, sector
counts, and end markers. The encoder uses the original quantizer on subtitle
macroblocks where possible. A whole-frame recompression can be needed to fit
the original chunk count and the movie's highest retail MDEC command size.
The disc builder regenerates the EDC and ECC for edited sectors.

The skip patch changes the input check in the retail STR VBlank callback at
`0x8001C568`. It reads pad 1's newly pressed buttons and uses the existing
stop flag. The original streaming timeout, teardown, and return code are
preserved. The patch uses ordinary PlayStation pad polling and adds no runtime
code or memory allocation.

The replacement video can change the distribution of decoding work within the
retail size limits. Physical PlayStation playback remains unverified.
