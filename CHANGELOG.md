# Changelog

## 0.8.0 (2026-12-05, first public release)

- Published two full Xdelta patches for the original Japanese PlayStation discs.
- Included the dialogue, subtitles, menus, Library profiles, and battle and movie skip features from the v0.1.26 local build.
- Updated the title credit on both discs to `github.com/retro-trans v0.8.0`.
- Registered both discs in the Retro Trans Automatic catalog. Verified both public downloads, patched BINs, and generated CUE sheets with the v0.5.24 patcher.

## 0.1.26 (2026-12-05, local build)

- Translated all four Data Room views, including unit names and stats,
  weapon cards, Guts skills, special abilities, and navigation legends.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.26`.

## 0.1.25 (2026-12-05, local build)

- Translated the Custom Weapon room's unit headers, stat cards, elemental
  labels, controls, upgrade confirmations, and results into English.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.25`.

## 0.1.24 (2026-12-05, local build)

- Translated all 168 Library Unit List biographies, including locked entries.
  The compact Fusion Pixel text wraps beside the unit artwork and continues
  beneath it where the page has room.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.24`.

## 0.1.23 (2026-12-05, local build)

- Translated all 104 Character List biographies, including locked entries.
  The English uses the Library's compact Fusion Pixel text at the original
  page sizes and row counts.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.23`.

## 0.1.22 (2026-12-05, local build)

- Translated the full Library catalogs in Fusion Pixel, including 83 Movie
  List titles, 294 Gallery captions, and 38 Eyecatch titles.
- Localized all 168 Unit List names and 104 Character List names, including
  the copies used by the alternate menu layouts.
- Translated the disc-swap prompts and the shared Swap Disc, Text Off, Prev,
  and Next controls. Updated the title credit to `github.com/retro-trans v0.1.22`.
- Checked the four catalog screens and the disc prompt in DuckStation.
  Both Xdelta patches reproduce the rebuilt discs byte for byte.

## 0.1.21 (2026-12-05, local build)

- Gave the Laboratory and Library command labels one native-size Fusion Pixel
  type treatment with a shared baseline, shading, and shadow.
- Repacked the Laboratory textures so Command Room and Launch Bay fit at the
  same width per glyph as the other commands. Applied the same face to the
  Library's sort labels and counter headings.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.21`.
  Both Xdelta patches reproduce the rebuilt discs byte for byte.

## 0.1.20 (2026-12-05, local build)

- Translated all 41 save-slot location entries, including Shinjuku, and the
  matching world-map labels.
- Localized the native file selection screens' loading, saving, formatting,
  clear-data, and memory-card messages.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.20`.
  Both Xdelta patches reproduce the rebuilt discs byte for byte.

## 0.1.19 (2026-12-05, local build)

- Matched the battle map's System command to the surrounding Fusion Pixel
  labels. Set both Gained labels in the same bold face as EXP.
- Sped up Start in battle by omitting hidden 3D geometry and new sound effect
  bank loads, and advancing the damage and destruction animations in the
  same fast-forward pass. In the scripted DuckStation test, the result wait
  fell from 569 to 279 VBlanks with matching final HP.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.19`.
  Both Xdelta patches reproduce the rebuilt discs byte for byte.

## 0.1.18 (2026-12-04, local build)

- Translated the ten numbered chapter title cards and the Final Chapter card,
  completing the set alongside the existing English Prologue.
- Restored the artwork under the Japanese lettering and used the Prologue's
  gradient, outline, and drop-shadow treatment for the new titles.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.18`.
  Both Xdelta patches reproduce the rebuilt discs byte for byte.

## 0.1.17 (2026-12-04, local build)

- Translated all 12 Works Digest entries and all 68 Sound List titles.
- Added a compact Fusion Pixel font for the Library's prose and track names.
- Localized Character List sorting and its kana groups, the Laboratory's
  Rumble and Messages settings, and the world-map controller legend.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.17`.
  Both Xdelta patches reproduce the rebuilt discs byte for byte.

## 0.1.16 (2026-12-04, local build)

- Translated the Laboratory and Library command menus, their controller
  legends, and the GaoGaiGar tab shared by Data Room and Custom Weapon.
- Translated the Maintenance Room's empty-unit message, the Main Computer's
  Save Data and Load Data tabs, and its file confirmation prompts.
- Localized the Library's progress heading and collection counters.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.16`.
  Both Xdelta patches reproduce the rebuilt discs byte for byte.

## 0.1.15 (2026-12-04, local build)

- Redrew GaoGaiGar and 233 other localized turn-order and deployment nameplates
  with six-pixel uppercase lettering designed for the original 64×8 sprites.
- Used narrower glyphs for longer names and kept the original blue and red
  palettes and slanted nameplate borders.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.15`.
- Matched the GaoGaiGar nameplate pixels on the battle map in DuckStation.
  Both Xdelta patches reproduce the rebuilt discs byte for byte.

## 0.1.14 (2026-12-04, local build)

- Pressing Start during combat requests an immediate stop for the current
  battle voice. The game can advance as soon as the CD drive acknowledges
  the stop.
- Skipping suppresses later battle voice and sound effect starts. The original
  music, dialogue, and battle result handling remain in use.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.14`.
- In the same DuckStation battle, the XA busy flag cleared 15 frames after
  Start, down from 176. Results appeared after 569 frames, down from 1,190,
  with matching HP and EP. Both Xdelta patches verified byte for byte.

## 0.1.13 (2026-12-04, local build)

- Set the battle System menu options and ON/OFF switches in Fusion Pixel on a
  shared baseline. Widened the Rumble label to fit its full glyph widths.
- Translated the existing-save confirmation as **Overwrite this save?**
- Aligned Dodge and Sp. Guard with Normal Atk and Defend in the counterattack
  menu, preserving full-height letters and descenders.
- Changed Gained to Fusion Pixel on both the EXP and CP reward lines.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.13`.
- Checked the System menu, overwrite confirmation, counterattack menu, and EXP
  reward in DuckStation. Both Xdelta patches reproduce the discs byte for byte.

## 0.1.12 (2026-12-04, local build)

- Redrew the battle map's **ATTACK** and **ATTR** labels with six-pixel capitals
  and dark outlines, including **ATTR** in the unit and weapon stat panels.
- Corrected the affinity HUD palette so the face is bright and the outline is
  dark. The labels use their original sprite sizes and positions.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.12`.
- Matched the label pixels in the Attack Command and Unit Status screens in
  DuckStation. Both Xdelta patches reproduce the rebuilt discs byte for byte.

## 0.1.11 (2026-12-04, local build)

- Translated all 15 Japanese victory-condition cards, including timed goals,
  rescue objectives and the exception for Satan J-Decker.
- Localized the map and counter command menus, unit and weapon stats, turn
  gauge nameplates, deployment prompts, battle System menu and post-combat
  rewards. The smallest stat cells use abbreviations to fit the original sprites.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.11`.
- Checked the turn gauge, unit and weapon status screens, and battle System
  menu in DuckStation. Both Xdelta patches reproduce the rebuilt images byte
  for byte.
- Kept the original CD sector allocations and texture layouts. Physical
  PlayStation playback remains unverified.

## 0.1.10 (2026-12-04, local build)

- Translated the empty save list as **No save data.** in both menu scripts.
- Translated the title-screen loading warning in Fusion Pixel, using the
  existing panel and palette.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.10`.
- Verified the empty list through **Load Game** and the loading warning through
  **Continue** in DuckStation. Both Xdelta patches reproduced the rebuilt disc
  images byte for byte.

## 0.1.9 (2026-12-04, local build)

- Translated the save confirmation and the warning displayed while saving.
  The prompts use Fusion Pixel and keep the original panel geometry, palette,
  and Yes/No controls.
- Localized the baked-in wordmark on the GaoGaiGar save backdrop as
  **The King of Braves GaoGaiGar**.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.9`.
- Verified both prompts on the original save screen in DuckStation and
  checked that the game wrote a valid save to an isolated test memory card.
  Both Xdelta patches reproduced their rebuilt disc images byte for byte.

## 0.1.8 (2026-12-04, local build)

- Translated the prologue card as **Prologue — The Birth of the King of
  Braves**. Reconstructed the artwork under the lettering from matching
  chapter cards and set the English title over it in two lines.
- Repacked `EMAP288.GRP` inside its original sector allocation. The card uses
  the original palettes and game loader.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.8`.
- Verified the rewritten disc sectors, native decompression, and the displayed
  card in DuckStation.
  Both Xdelta patches reproduced the rebuilt disc images byte for byte.

## 0.1.7 (2026-12-04, local build)

- Switched the main English font, battle skip hint, and title credit to
  Fusion Pixel 12px Proportional, the same font used by Brave Saga.
- Kept the dialogue and battle hint's gradient and shadow. The title credit
  stays white with a dark shadow.
- Adjusted line breaks in 34 messages to fit the new glyph widths. All 12,478
  translated messages fit the dialogue window with their wording and control
  codes preserved.
- Updated the bottom-right title credit to `github.com/retro-trans v0.1.7`.
- Verified the main font, title credit, and battle hint in DuckStation. Both
  retail Xdelta patches reproduce their rebuilt disc images byte for byte.

## 0.1.6 (2026-12-03, local build)

- Redrew the bottom-right `github.com/retro-trans v0.1.6` title credit in the
  larger proportional font, with white lettering and a one-pixel dark shadow.
  The original copyright uses its original colors and position.
- Verified the full credit and unchanged copyright pixels at 320×240 in
  DuckStation. Both Xdelta patches reproduce the rebuilt disc images byte for
  byte. Physical console display has yet to be checked.

## 0.1.5 (2026-12-03, local build)

- Ported Brave Saga's light-to-dark gradient and one-pixel drop shadow to
  proportional English dialogue and the **Press START to skip** hint.
  Dialogue shading follows the game's current text color. Descenders have an
  extra texture row for their shadows.
- Updated the title credit to `github.com/retro-trans v0.1.5`.
- Checked the dialogue palettes and the styled battle hint in DuckStation.
  Both Xdelta patches reproduced the rebuilt disc images byte for byte.

## 0.1.4 (2026-12-03, local build)

- Ported the upper-left “Press START to skip” battle hint from Brave Saga
  v0.10.14. It uses the sequel's proportional font with a one-pixel shadow
  and clears when the results appear.
- Checked both opening movies for the stray starfield lettering fixed in
  Brave Saga. Both show a clean centered title card and starfield.
- Updated the title credit to `github.com/retro-trans v0.1.4`.
- Verified the hint and its disappearance at results in DuckStation. Both
  Xdelta patches reproduced the built disc images byte for byte.

## 0.1.3 (2026-12-02, local build)

- Press Start on controller 1 during a battle animation to skip to the result.
  The game still resolves the attack, counterattack, and damage through its
  original battle engine.
- Updated the title credit to `github.com/retro-trans v0.1.3`.
- Verified the skip through the result and return to the story in DuckStation.
  Both Xdelta patches reproduced the built disc images byte for byte.
- Hardware details and test coverage are in [BATTLE_SKIP.md](docs/BATTLE_SKIP.md).

## 0.1.2 (2026-12-02, local build)

- Press Start on controller 1 to skip a movie, including its first viewing.
  The game uses its original CD, audio, and display cleanup when a movie skips.
- Updated the title credit to `github.com/retro-trans v0.1.2`.
- Verified movie skipping on both discs in DuckStation. All 82 movie entries
  matched v0.1.1 byte for byte and both new Xdelta patches reproduced their builds.

## 0.1.1 (2026-12-02, local build)

- Added English subtitles to the STR movies on both discs, including both edits
  of the opening song and the two Might Gaine insert songs. The 80-clip cue sheet
  documents movies with music and effects only.
- Used outlined Arial Bold lettering with transparent space around the text.
- Updated the title credit to `github.com/retro-trans v0.1.1`.
- Re-encoded edited video frames in place and preserved the original XA audio.
  Build and verification commands are in [MOVIES.md](docs/MOVIES.md).
- Decoded all 82 movie entries and checked EDC and ECC for 49,255 edited sectors.
  Both Xdelta patches reproduced their built images byte for byte.

## 0.1.0 (2026-12-02, local build, not released)

First full English build of both discs (`python tools/build.py 0.1.0`).
- Story: all 12478 event messages in English (175 translation chunks, then a three-stage
  review in 57 units: accuracy, editorial, proofreading; 723 lines changed by the review).
  Repeated lines unified (`tools/consistency.py`), stutter case normalised
  (`tools/finalize.py`), 0 window-fit problems.
- Glossary: 547 speakers, 251 units, 308 terms (`work/glossary/names.json`).
- Battle UI: unit names (246), weapon / attack / item names (651) and ability names (5) in
  English capitals (`tools/uitext.py`).
- Title screen: `github.com/retro-trans v0.1.0` bottom right.
- Patches: `work/output/*.xdelta` (from the Japanese Redump images; disc 1 patch re-applied
  and compared byte for byte).
- Verified in DuckStation: title credit, opening narration and dialogue with English speaker
  names; English unit / weapon / ability tables present in RAM. The first battle itself was
  not replayed on this build (unit names were checked in battle on the RAM-patched test).

Known gaps (next versions):
- Battle command labels (攻撃 待機 ...), 残り, 属性 and the small stat font are images
  (VRAM sheet at 768,256, probably SYSDATA *.Z32, format not decoded yet; `work/ui/battle_ui.md`).
- Menus outside battle (main menu, base screens, data convert) not explored yet.
- 45 unit names abbreviated to 12 characters (e.g. K.EXKAISER, S.GAOGAIGAR).

Hardware note: data and EXE patches stay inside the original files' layout (VWF resident
code in RAM 0x8000E800-0x8000F100, documented in docs/VWF.md); nothing relies on emulator
behaviour, but the build has only been tested in DuckStation.

## Development log (before 0.1.0)

Engine / tools (2026-12-02)
- Discs extracted (`tools/extract_iso.py`); both discs share identical data files and EXE code.
- Archives (`tools/grp.py`, BS1 format) and event scripts decoded: 150-op interpreter mapped
  from the EXE (`tools/opscan.py`), all 387 EVENTGRP/BEVTGRP files parse (`tools/evd.py`,
  `docs/evd_format.md`). Text codec `tools/bscodec.py` (1573-glyph table at EXE 0x285AC).
- 12478 event messages extracted to `work/translation/en/events/` (`tools/script.py`);
  rebuild with relocated text verified (byte-identical when unchanged; grown messages re-link
  every jump).
- Dialogue VWF ported from Brave Saga 1 (`tools/vwf.py`, `docs/VWF.md`); boot stub + payload
  appended to the EXE.
- Debug kit: project DuckStation on GDB port 2362, virtual pad + framebuffer grabs
  (`tools/gdbdbg.py`, `docs/debug_tools.md`).
- Build: `tools/build.py <version>` writes both disc images to `work/output/`.
- v0.0.1 internal test (not kept): prologue narration in English verified in DuckStation.
- LZ codec for the *.LZ files (`tools/lzbs.py`, decoder at 0x800405B8); round-trips all PACK_M files.
- Title credit `github.com/retro-trans v<version>` bottom right (`tools/title_credit.py`):
  copyright TIM in TITLE.LZ made 8 rows taller (unused VRAM rows 162..169 at x 576..647)
  and 7 EXE immediates make its two polygons and their scroll-in 8 rows taller. Verified
  on the PUSH START and menu screens.
- Glossary `work/glossary/names.json` (547 speakers, 251 units, 212 terms) merged by
  `tools/glossary_merge.py`; spelling decisions in `work/glossary/README.md`.
- `tools/slice.py show` lists the glossary entries found in each slice.
- All 12478 event messages translated in 175 chunks by translation agents (`tools/chunks.py`,
  `docs/AGENT_SLICE.md`); glossary now 306 terms, late-run decisions in `docs/TRANSLATING.md`.
- EXE UI text (`tools/uitext.py`): 246 unit names, 651 weapon / attack / item names
  (`work/translation/en/ui_weapons.json`) and 5 ability names as full-width capitals (drawn
  8 px wide by the stock renderer, no code change). Unit names verified in the battle panel.
- Battle UI texture sheet located (VRAM 768,256; `work/ui/battle_ui.md`).
- Review pass (accuracy, editorial, proofreading) per `docs/AGENT_REVIEW.md` in 57 units
  (`work/translation/review_plan.json`, `chunks.py rstatus/rmerge`).
- `gdbdbg.py vram <file>.bin` writes raw VRAM.
