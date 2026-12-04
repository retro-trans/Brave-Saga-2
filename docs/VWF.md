# VWF — Brave Saga 2 dialogue window

`tools/build.py` calls `tools/vwf.py` to install Fusion Pixel 12px Proportional
Latin, the same strike used by Brave Saga. The [font license](fusion-pixel-font-license.md)
accompanies `tools/fonts/fusion-pixel-12px.json`. Dialogue, the battle skip hint,
and the title credit share this bitmap data. The sequel uses F9 to end a
message and F8 to start a new line.

- Hook: `j vwf_dlg` at 0x80021E78 (the `bltz` prefix test; delay slot harmless). Bytes
  0x20..0x7E are English: packed into 16 px cells, sprite moved to a pixel cursor
  (0x8000EBF0). Other bytes take the original path (2-byte prefix test is `a0 >= 0xFA`).
  Return 0x80021EA8.
- Because the original 1-byte glyphs 0x20..0x7E (kana) are now English, every event
  message must be English (untranslated Japanese would show as Latin letters).
- Resident code starts at 0x8000E800. The code and palette tables end at
  0x8000F5FB. From v0.1.7 the wider glyphs use 16-bit rows at
  0x8000C000–0x8000C8FF, below the debugger scratch area. Compatibility with
  other BIOS revisions and physical consoles remains unverified.
- Boot stub: the EXE has only 0x430 bytes of BSS inside the file, so the build **appends**
  the stub (0x8007A800) and payload (0x8007A900) to the EXE and raises t_size. They load
  inside BSS and are wiped by the game's BSS clear after the stub copies the
  code and glyphs to their resident addresses and calls FlushCache.
  Entry 0x80019C38 -> `j stub`.
- The grown EXE no longer fits its slot and is relocated to the end of the disc image
  (ISO directory updated; SYSTEM.CNF unchanged).
  From v0.1.7 the larger glyph table adds one sector to each executable.
  Both discs still resolve the executable by the original filename.
- `tools/script.py fit` checks each line's encoded width, indentation, and
  usage of the 24 texture cells. The window allows three lines under the
  speaker, or four lines when the script uses the speaker row for narration.
- `tools/font_style.py` adds seven shades of each of the five dialogue ink
  colors and a dark shadow in entries 8–15 of the native 4bpp dialogue palettes.
  The native sprite upload and height are 13 pixels, using one additional
  row of the existing 16-pixel texture slot and cell buffer. Pixel positions
  and advances are preserved. Original glyphs use the retail rasterizer and
  clear the added row. The battle hint uses the same shade levels in its GPU
  rectangles.

Verified in DuckStation (v0.0.1 test build): prologue narration in English.
In v0.1.5, checked the shaded prologue dialogue and all five uploaded palettes
in DuckStation. Native MIPS rasterizer checks covered all Latin glyphs and all
adjacent glyph pairs, including shadows under descenders.
In v0.1.7, verified the Fusion Pixel glyph table in emulator RAM and checked
the shaded prologue dialogue, title credit, and battle hint at 320×240.
