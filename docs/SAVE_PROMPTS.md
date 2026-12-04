# Save prompts

The save confirmation reads **Save your progress?** The active-save warning
reads **Saving… Do not remove the memory card or disconnect the controller.**
The battle save overwrite confirmation reads **Overwrite this save?**
The English copy is in `work/translation/en/save-screen/prompts.en.json`.

`tools/save_prompts.py` edits panels on the two native 4bpp texture pages in
`SYSDATA.BIN/SSLPLATE.Z32`. The confirmation occupies texture rows 24–47 and
the warning occupies rows 48–87 on the first page. The overwrite confirmation
occupies rows 224–247 on the second page. The renderer uses Fusion Pixel with the
stock foreground, outline, and green panel palette. The choice buttons and
memory card routines use the game's existing code and art.

The GaoGaiGar backdrop is `EMAP.BIN/EMAP331.GRP`. Its localized wordmark is
drawn over a masked reconstruction of the pixels under the Japanese lettering.
The edit uses the original 8-bit palette and keeps both texture pages at their
existing sizes. Both archive members fit their original sector allocations.

In DuckStation, `EVENT001` loaded both backdrop texture pages and the save
prompt page from the rebuilt disc. The original save flow displayed both
English prompts and wrote a valid save to the test memory card. Native-size
screenshots are in `work/ui/save-screen/`. Physical PlayStation playback
remains untested.

## Load prompts

`tools/load_prompts.py` updates the empty-list message in `005.MND` and
`009.MND`. The message uses the native uppercase Latin glyphs and fits the
original 16-character slots. The tool also redrew the 304 × 32 loading panel
in `TITLE_C.LZ` in Fusion Pixel. The English text is in
`work/translation/en/load-screen/prompts.en.json`.

Both discs retain the original executable, archive offsets, and title panel
palette. The changes use the existing PlayStation text and texture loaders.
DuckStation displayed the empty list through **Load Game** and the loading panel
through **Continue**. Native-resolution captures are in `work/ui/load-screen/`.
Physical PlayStation playback remains untested.

## Native file selection

v0.1.20 translates the 41 location entries that populate the file lists in
`005.MND`, `009.MND`, and `010.MND`. The 32 named locations on the world map
reuse the same labels through `006.MND`. The map's blank opening row and its
centered alignment are retained. The text is in
[`file-selection.en.json`](../work/translation/en/load-screen/file-selection.en.json).
The location list follows the project's dialogue spellings where available.
The longer Amano Peace Science Research Institute name uses **Amano Research
Institute** in the 24-character field. The geographic labels use the published
spellings for [Shinjuku](https://www.gotokyo.org/en/spot/373/),
[Aokigahara Forest](https://www.japan.travel/en/spot/1335/), and
[Mt. Asama](https://www.japan.travel/en/spot/2237/).

The loading warning in the file selection screen reads **Loading… Do not
remove the memory card.** The same files contain English save, load, format,
clear-data, and memory-card error messages. `tools/file_menu.py` uses the
existing compact Fusion Pixel cells and preserves each native string size,
line count, and terminator. Each file retains its original archive allocation.

DuckStation displayed Shinjuku on an existing save and on the world map. A
load from the first slot and a new save to the second slot both completed
on a test copy of the memory card. The native
[loading](../work/ui/load-screen/v0.1.20-file-loading.png),
[saving](../work/ui/save-screen/v0.1.20-file-saving.png), and
[world map](../work/ui/load-screen/v0.1.20-world-map.png) screens were captured.
