# Prologue title card

The English copy is **Prologue — The Birth of the King of Braves**. It uses a
small label at the upper left and a two-line centered title, with a gradient,
outline, and drop shadow over the original artwork.

- Edit the English text in `work/translation/en/titlecards/prologue.en.json`.
- `prologue-background.png` in the same folder contains a masked reconstruction
  of the pixels covered by the original lettering. It was assembled from
  matching artwork in EMAP289 through EMAP299, with small gaps filled from
  neighboring pixels.
- `tools/prologue_card.py` draws and quantizes the lettering to the native
  8-bit color palette. It updates only the prologue member of `EMAP.BIN`,
  `EMAP288.GRP`, at the original archive offset and within the original sector
  allocation. The EXE, palette, other chapter cards, and movie files keep their
  original layout.
- The default rendering font is Bahnschrift Bold on Windows. Set
  `BRAVE_TITLE_CARD_FONT` to select another font file for the build.

The asset uses the game's existing texture dimensions, decompressor, and disc
sector format. The game loaded both texture pages from the rebuilt disc and
displayed the full card in DuckStation during `EVENT050`. The native-resolution
capture is in `work/ui/title/v0.1.8-prologue.png`. Physical PlayStation playback
remains untested.

## Numbered chapters and Final Chapter

The same event-card layout is used by `EMAP289.GRP` through `EMAP299.GRP`.
`work/translation/en/titlecards/chapters.en.json` contains the English labels
and titles. `chapter-backgrounds.png` stacks the eleven 320×240 restoration
masks in archive order. The restorations reuse the common artwork from the
other cards and use neighboring colors where the original lettering overlaps.

`tools/chapter_cards.py` uses the stock palettes, tilemaps, and texture
dimensions. Each compressed replacement fits inside its original archive
allocation. The chapter display events and disc file extents are preserved.
The chapter label begins at `(36, 67)` in native pixels. Titles are centered
at `x = 160`, with lines starting at `y = 113` for one line and `y = 100`
and `134` for two lines.

[All twelve chapter cards](../work/ui/title/v0.1.18-chapter-cards.png)

DuckStation loaded both Chapter 1 texture pages from the rebuilt disc and
displayed the English card during `EVENT002`.
[Chapter 1 in DuckStation](../work/ui/title/v0.1.18-chapter-one.png)
