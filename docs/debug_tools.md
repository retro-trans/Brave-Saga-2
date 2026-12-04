# In-game debug tools (DuckStation + GDB) — Brave Saga 2

Method: `debug_tools_guide.md`. Tools ported from the Brave Saga 1 project. Emulator:
`work/emulator/duckstation` (portable, audio muted, `[Debug] GDBServerPort = 2362`,
env `BS_GDB_PORT=2362`). `tools/emu.ps1 start <cue>` / `stop` controls only this copy.

| Tool | What it does |
| --- | --- |
| `tools/emu.ps1 start <cue>` / `stop` | start / stop the project emulator |
| `tools/gdbdbg.py run "press circle 4; wait 60; shot x.png"` | virtual pad + framebuffer grabs (no focus needed); `shot` writes `x.png` (y 0) and `x_b.png` (y 240); `vram`, `until <addr> [frames]`, `dump` |
| `tools/gdbmem.py read/dumpram/regs` | memory access |
| `tools/gdbreset.py` | clear stale breakpoints and resume |
| `tools/gdbhits.py`, `gdbwatch.py`, `gdbtrace.py`, `gdbrects.py` | breakpoint counters, write watch, tracer, LoadImage rect log (BS1 ports; check addresses before use) |
| `tools/opscan.py` | EVD handler operand analysis |

## Addresses (EXE SLPS_025.80, identical code in SLPS_025.81)

| addr | meaning |
| --- | --- |
| 0x80019C38 | entry; clears BSS 0x8007A3D0..0x801F8DAB |
| 0x8001A6BC | pad_update(a0 = pad struct, a1 = ~raw word). **Pad hook 0x8001A704** (branch target): a1 high half = held bits (raw PS order, Circle 0x2000, Cross 0x4000, Start 0x8 ...). Called for pad 1 (a0 = 0x8008E924) and pad 2 (+0x80) once per frame. Pad 1 struct: +0 held, +2 pressed |
| 0x8005D324 / 0x8005D384 | LoadImage / StoreImage |
| 0x8005D078 | DrawSync |
| 0x8005862C | BIOS A(44h) FlushCache stub |
| 0x8001CDE4 | event dispatch, table 0x8001CE1C, context 0x801F7B18 (+0x14 PC) |
| 0x8001D7E8 | op 1C message handler -> renderer 0x80021D0C |
| 0x80021D0C | message renderer, window 0x801F7DE4 (+8 line, +9 col, +0xA speed, +0x1C text ptr), sprites 0x801F7E04 (4 x 24 SPRT, 0x14 each), cell buffer 0x801F7D60 (16x13 4bpp in v0.1.5) |
| 0x80022320 | rasterise glyph a0 (32-byte 1bpp, font ptr *0x801F7DE0) into cell a1, ink a2 |
| 0x80021E78 | VWF hook site (`bltz t2` = prefix test) |

## Scratch / resident memory

| range | use |
| --- | --- |
| 0x8000C000-0x8000C8FF | Fusion Pixel bitmap table, copied at boot in v0.1.7 |
| 0x8000D000-0x8000DF80 | debugger scratch, with the stub at 0x8000DC00 |
| 0x8000E800-0x8000F5FC | VWF, battle skip, prompt and font styling (copied at boot) |
| 0x8000DF80-0x8000E500 | BIOS data, do not touch |

## Notes

- Breakpoints fire reliably only at basic-block starts (DuckStation build from BS1).
- Display 320x240, double-buffered at VRAM y=0 / y=240.
- ROTENTRY.BIN (the only file name in the EXE) lists the archive names; their LBA slots
  are zero on disc, files are resolved through the ISO directory, so relocated files load
  (verified: relocated EXE + rebuilt EVENTGRP in v0.0.1 test).
- Title: PUSH START → menu (NEW GAME first). New game starts EVENT049 (prologue).
