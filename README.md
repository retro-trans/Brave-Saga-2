# Brave Saga 2 English translation

![Brave Saga 2 English translation patch](work/ui/social-preview/brave-saga-2-github-social-preview.png)

An unofficial English translation patch for **Brave Saga 2** on PlayStation.
It supports the two-disc Japanese release, **SLPS-02580** and **SLPS-02581**.

## Contribute

For bug reports, proofreading and playtesting, include the patch version,
disc, chapter or screen, and a screenshot or in-game save if available.
[GitHub Issues](https://github.com/retro-trans/Brave-Saga-2/issues) ·
[Retro Trans Discord](https://discord.gg/MssepShjmB)

## Play it

The first public release is **[v0.8.0](https://github.com/retro-trans/Brave-Saga-2/releases/tag/v0.8.0)**.
It includes English event dialogue, movie subtitles and song lyrics, menus,
battle text, and Library profiles. Press **Start** during a movie or battle
animation to skip it.

### Apply

In Retro Trans, open **Automatic**, click **Refresh catalog**, and select
the BIN for Disc 1 from your Japanese dump. Choose **Latest** and patch it,
then repeat for Disc 2. Keep each Japanese CUE beside its BIN so Automatic
can write a matching English CUE. [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest)

For manual patching, use DeltaPatcher or xdelta3 with raw 2352-byte-sector
BINs. Extract CHD dumps to BIN/CUE first.
[DeltaPatcher](https://github.com/marco-calautti/DeltaPatcher)

| Japanese source | Release patch |
| --- | --- |
| Disc 1, SLPS-02580 | `Brave-Saga-2-EN-v0.8.0-Disc-1.xdelta` |
| Disc 2, SLPS-02581 | `Brave-Saga-2-EN-v0.8.0-Disc-2.xdelta` |

```sh
xdelta3 -d -s "Brave Saga 2 (Japan) (Disc 1).bin" "Brave-Saga-2-EN-v0.8.0-Disc-1.xdelta" "Brave Saga 2 (English v0.8.0) (Disc 1).bin"
xdelta3 -d -s "Brave Saga 2 (Japan) (Disc 2).bin" "Brave-Saga-2-EN-v0.8.0-Disc-2.xdelta" "Brave Saga 2 (English v0.8.0) (Disc 2).bin"
```

Keep source checksum verification enabled. Save each matching English CUE
from the release beside its patched BIN. Boot Disc 1 from its CUE and use
Disc 2 when the game requests it. Start from a fresh boot before loading an
in-game memory-card save because emulator save states can retain older game
code and graphics. The release includes the expected source and output
hashes in `DISC-SHA256SUMS.txt`.

## Translate it

The repository contains the English working snapshots, glossary, and local
build tools. Use your own discs for extraction. The tools expect a local
working tree with the extracted assets and source-bearing work files.
[Translation workflow](docs/TRANSLATING.md) · [Event-script format](docs/evd_format.md)

## What is here

| Path | Contents |
| --- | --- |
| [Releases](https://github.com/retro-trans/Brave-Saga-2/releases) | Xdelta patches, CUE sheets, checksums, and validation |
| [Changelog](CHANGELOG.md) | Development and public release history |
| [Tools](tools/) | Disc builders, archive tools, text renderers, and DuckStation debugging |
| [English text](work/translation/en/) | Event dialogue, movie cues, menus, and Library text |
| [Glossary](work/glossary/) | Character, unit, and terminology references |
| [Movie subtitles](docs/MOVIES.md) | Subtitle layout and timing |
| [Laboratory and Library](work/ui/laboratory.md) | Menu and profile notes |

## Status

Both release patches passed byte-for-byte Xdelta verification. DuckStation
checks cover sampled screens and behavior. A full playthrough and physical
PlayStation testing remain pending.

## Do not sell this

The patch is free. Please keep pre-patched discs and downloads out of paid
listings. Game images are excluded from the project.

## Credits

Retro Trans used language models for the English draft and reviewed the
translation for accuracy, dialogue, and text fit. The English interface uses
Fusion Pixel Font by TakWolf and contributors. [Font notice](docs/fusion-pixel-font-license.md)

The social preview uses the Japanese box cover. [Cover scan](https://gamesdb.launchbox-app.com/games/images/108055-brave-saga-2)
