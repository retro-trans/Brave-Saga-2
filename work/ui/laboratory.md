# Laboratory and Library screens

`PACK_M.BIN` contains the graphics and menu scripts for these screens.
`tools/lab_menu.py` records each texture rectangle in native pixels as
`(u, v, width, height)`. The English labels and messages are in
`work/translation/en/laboratory/menu.en.json`.

| Resource | Location | Contents |
| --- | --- | --- |
| `MAINMENU.MFD` | TIM at `0x10` | Laboratory options, shared controller legends, Save and Load tabs, and the GaoGaiGar series tab |
| `LIBRARY.MFD` | TIM at `0x08` | The eight Library options |
| `004.MND` | `0x1F38` | Maintenance Room empty-unit message |
| `005.MND` | `0x4319`, `0x43CD` | Main Computer save and load confirmation |
| `008.MND` | `0x11836`, `0x2BF7B` | Library collection counters and story progress heading |
| `009.MND` | `0x4986` | Title-screen load confirmation |
| `010.MND` | `0x84F5` | Clear-data save confirmation |

These edits use the original TIM palettes, controller graphics, and native
menu string encoding. The patched menu members keep their sizes and sector
locations. The game still supplies the file slot numbers, collection totals,
and story completion percentage.

DuckStation captures

- [Laboratory Command](shots/laboratory_0.1.16.png)
- [Maintenance Room](shots/maintenance_0.1.16.png)
- [Main Computer tabs](shots/main_computer_0.1.16.png)
- [Save File 1 confirmation](shots/main_computer_save_0.1.16.png)
- [Library Command with Exit selected](shots/library_0.1.16.png)

## Works Digest, Sound List, and related menus

| Resource | Location | Contents |
| --- | --- | --- |
| `008.MND` | `0x118CE`, `0x119FA` | Twelve series names and complete Digest pages |
| `008.MND` | `0x24CD2`, `0x256A6` | 68 Sound List titles and the right-aligned copy |
| `LIBRARY.MFD` | TIM at `0x08`, rows 64–95 | Character List sort modes and the ten kana groups |
| `SISTMCOM.TIM` | Rows 8–39 | Laboratory Rumble and Messages options |
| `MAINMENU.MFD` | TIM at `0x10`, row 88 | World-map Select and Confirm legends |

The Digest and Sound List pack two six-pixel Fusion Pixel glyphs into the
original 12-pixel cells. The hook at `0x8004561C` detects these pairs and
uses the game's LoadImage path. It waits for any pending GPU upload before
reusing its 72-byte buffer at `0x8000F600`. The build keeps the EXE and disc
file extents, text row counts, glyph cell size, and menu selections intact.
Real PlayStation hardware has not been tested.

DuckStation captures

- [Works Digest](shots/digest_0.1.17.png)
- [Sound List](shots/sound_list_0.1.17.png)
- [Character List sort modes](shots/character_list_sort_0.1.17.png)
- [Kana groups](shots/character_list_kana_0.1.17.png)
- [Laboratory System options](shots/laboratory_system_0.1.17.png)
- [World map](shots/world_map_0.1.17.png)

## Command typography

v0.1.21 draws the nine Laboratory and eight Library commands on a shared
12-pixel Fusion Pixel baseline. The Library's Character List sort labels use
the same atlas treatment. Collection and completion headings use the compact
Fusion Pixel cells already used elsewhere in the Library.

The Laboratory command sprites are repacked within their original texture
area. Six `000.MND` records update the texture coordinates and widths while
keeping the native screen positions, colours, and selections.

| Command | `000.MND` record | Texture rectangle |
| --- | --- | --- |
| Command Room | `0x42E0` | `(16, 176, 80, 16)` |
| Data Room | `0x42F0` | `(196, 192, 56, 16)` |
| Maintenance Room | `0x4310` | `(16, 192, 100, 16)` |
| Training Room | `0x4320` | `(116, 192, 80, 16)` |
| Main Computer | `0x4330` | `(16, 208, 104, 16)` |
| Launch Bay | `0x4340` | `(120, 208, 64, 16)` |

DuckStation captures show the [Laboratory commands](shots/laboratory_0.1.21.png),
[Library commands and counters](shots/library_0.1.21.png), and
[Character List sort options](shots/character_list_sort_0.1.21.png).

## Library catalogs

v0.1.22 translates the following entries with the Library's existing compact
Fusion Pixel renderer. The English source is in
[`catalog.en.json`](../translation/en/laboratory/catalog.en.json).

| List | `008.MND` offset | Translated entries |
| --- | --- | --- |
| Unit List | `0x217AE`, `0x22818` | 168 unit names in both alignments |
| Character List | `0x23882`, `0x242AA` | 104 character names in both alignments |
| Movie List | `0x25FE6` | 83 titles across 105 slots |
| Gallery | `0x26F13` | 294 captions |
| Eyecatches | `0x29991` | 38 titles |
| Disc swap | `0x2C010` through `0x2C1D7` | 18 message fragments |

`MAINMENU.MFD` supplies the Swap Disc and Text Off legends from texture row
56 and the Gallery's Prev and Next legends from `(240, 72)` and `(240, 80)`.
The patch keeps the original string sizes, record order, empty movie slots,
and disc-number fields. Profile biographies are outside these catalog tables.

The artwork labels follow the project's spellings, with Kotomi Tsukiyama's
name checked against the [official Brave Exkaiser character guide](https://www.yusha.net/exkizer/character.html).
The two Purification titles refer to [the power named in the official GaoGaiGar character guide](https://www.gaogaigar.net/FINAL/chara/03.php).

DuckStation captures show the [Movie List](shots/library_movies_0.1.22.png),
[Gallery](shots/library_gallery_0.1.22.png),
[Eyecatches](shots/library_eyecatch_0.1.22.png),
[Unit List](shots/library_units_0.1.22.png), and
[disc swap prompt](shots/library_swap_disc_0.1.22.png).

## Character biographies

v0.1.23 translates all 104 Character List profiles. The English text in
[`profiles.en.json`](../translation/en/laboratory/profiles.en.json) follows
the native Character List IDs and keeps the developer commentary and jokes.
Kouta's name and Mario's role were checked against the
[official Brave Exkaiser character guide](https://www.yusha.net/exkizer/character.html).
The profiles follow the dialogue glossary for recurring terms, including
Rite of Rebirth and Final Blade. Rocky's profile uses **True Clan** as a
literal rendering of the faction name.

`PACK_M.BIN/008.MND` stores the 104 profile row counts at `0xA02A` and their
477 text rows at `0x1B001` through `0x20B35`. Each English page wraps within
the original row widths and uses the compact Fusion Pixel renderer. The
patch preserves each terminator, page size, and archive allocation. Both
discs use their existing renderer and executable.

All 477 rows decode to the expected English on both discs. The Xdelta
patches reproduce both disc images byte for byte. DuckStation captures show
the full profiles for [Kouta](shots/character_profile_kouta_0.1.23.png) and
[Mario](shots/character_profile_mario_0.1.23.png).

## Unit biographies

v0.1.24 translates all 168 Unit List profiles, including pages still locked
in the Library. The [English biographies](../translation/en/laboratory/unit_profiles.en.json)
follow the game's internal unit IDs. The translation keeps the developers'
comments, jokes, move names, and comparisons to the TV shows and earlier game.

In `PACK_M.BIN/008.MND` the row counts start at `0x9ED8` and the row byte
lengths start at `0x10A8C`. The profiles use 1,351 terminated rows from
`0x1294A` through `0x1B000`. The first seven rows fit 26 compact Fusion Pixel
characters each beside the art. Later rows fit up to 50 each below it. The
English lengths include the terminator so that the game computes the correct
row and page offsets. The page counts, row counts, and disc allocations keep
their original sizes.

The terminology follows v0.1.23's catalog and the project glossaries.
Galient's profile calls its pilot Jordy, as in the
[official Galient guide](https://www.sunrise-world.net/titles/pickup_047.php).
Big Volfogg's TV and toy fusion calls use English renderings that retain
the joke about how they sound. The unglossed names Mechage and Gaizonite
use provisional spellings.

Both disc images decode all 1,351 rows to the expected English, and both
Xdelta patches reproduce their disc images byte for byte. DuckStation
resolved all 1,351 row pointers correctly and displayed the full
[GaoGaiGar](shots/unit_profile_gaogaigar_0.1.24.png) and
[GaiGar](shots/unit_profile_gaigar_0.1.24.png) biographies.

## Custom Weapon

v0.1.25 localizes the Custom Weapon room. The [English labels and messages](../translation/en/laboratory/custom_weapon.en.json)
cover the weapon cards and their upgrade previews, unit headers, controller
legends, and all eight upgrade messages. The 651 populated weapon names come
from the same English table used during battle.

| Resource | Location | Contents |
| --- | --- | --- |
| `003.MND` | String lengths at `0x5420`, text at `0x55E3` | Six elemental labels, 130 right-aligned unit headers, 131 unit names for messages, and upgrade confirmations and results |
| `CUSTAM.MFD` | TIM at `0x0C`, label rows 0–15 and 112–183 | Standard cards, three upgrade card variants, elements, movement and ability labels |
| `MAINMENU.MFD` | TIM at `0x10`, `(208, 72, 32, 8)` and `(64, 88, 40, 8)` | Weapon selection and Cancel legends |

The cards use **RNG** for range, **ELEV** for elevation and **PEN** for
penetration. The elemental abbreviations match the battle interface.
The patch updates the byte lengths for the Custom Weapon text and keeps the
member size fixed. Resource paths, runtime CP and stat fields, upgrade prices,
and the original textures outside the translated rectangles are preserved.

Both disc images passed the string and texture checks, and applying either
Xdelta recreated its disc image byte for byte. DuckStation resolved all 451
string pointers and displayed the [weapon cards](shots/custom_weapon_weapons_0.1.25.png),
[upgrade confirmation](shots/custom_weapon_upgrade_0.1.25.png),
[upgrade result](shots/custom_weapon_completed_0.1.25.png), and
[insufficient-CP message](shots/custom_weapon_insufficient_0.1.25.png).
The test used a copy of the Continue save. Cancel kept Drill Knee at level 1
and left 60 CP available. Confirm raised it to level 2 and left 20 CP.

## Data Room

v0.1.26 localizes the four Data Room views for unit stats, weapons, Guts
skills, and special abilities. [Data Room text](../translation/en/laboratory/data_room.en.json)
uses the same weapon labels as Custom Weapon and the same element
abbreviations and ability names as battle.

| Resource | Location | Contents |
| --- | --- | --- |
| `002.MND` | Lengths at `0x5FCC`, strings at `0x612B` | 131 unit names, element markers, five ability names, and the Guts help line |
| `DATAROOM.MFD` | TIM at `0x0C`, label rows 0–15, 64–135, and 240–255 | Unit stats, weapon cards, movement, elements, and Guts and ability headings |
| `MAINMENU.MFD` | TIM at `0x10`, `(128, 64, 48, 8)`, `(168, 72, 40, 8)`, and `(144, 120, 64, 8)` | Change View, Weapons, and Guts Skill controller legends |

The unit stats view and the weapon cards use the same affinity abbreviations
in their respective native encodings. The affinity and ability text shares
its original space, so the rest of the strings keep their original offsets.
The patch preserves the game-supplied stats, resources and layout.
**TERR** abbreviates terrain on the alternate weapon card.

Both disc builds passed all string and texture checks and both Xdelta
patches reproduced their disc images byte for byte. DuckStation resolved
all 351 string pointers and displayed [unit stats](shots/data_room_stats_0.1.26.png),
[weapons](shots/data_room_weapons_0.1.26.png), a
[Guts attack card](shots/data_room_guts-attack_0.1.26.png), and
[special abilities](shots/data_room_abilities_0.1.26.png).
