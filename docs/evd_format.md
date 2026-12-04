# EVD event-script format — Brave Saga 2 (SLPS-02580 / SLPS-02581)

Both discs carry identical data files (EVENTGRP, BEVTGRP, SYSDATA, PACK_*, ...) and an
identical EXE body; only SYSTEM.CNF, the EXE name and the MOV/XAD files differ.

Parser / validator: `tools/evd.py` (`python tools/evd.py check`, `dump <file> [out]`).
Handler analysis aid: `tools/opscan.py` (operand reads / PC stores / jump fields per handler).

## Files

| Group | Files | Notes |
|---|---|---|
| `EVENTGRP.BIN` | 141 `EVENTnnn.EVD` | all dialogue: 12478 messages (op 1C) |
| `BEVTGRP.BIN` | 246 `BCHARnnn.EVD` etc. | battle animation scripts, same interpreter, no messages |

Archive format = Brave Saga 1 (`tools/grp.py`).

## Interpreter

- Dispatch 0x8001CDE4, jump table 0x8001CE1C (150 ops, 0x00-0x95), context 0x801F7B18
  (+0x14 = PC; dispatcher stores PC = op+1 before jumping to the handler).
- Same conventions as BS1: handler `j 0x8001CDE4` continues; storing `PC-1` + `jr ra`
  re-runs the op (wait ops); 0x90 b,n runs the following op immediately and skips it.
- Operand lengths: `evd.LEN`; relative fields: `evd.JUMPS` = (field, base),
  target = op + 1 + base + s16(field).  0x7B is a 2-way switch (fields 0 and 2).
- Linear walk from offset 0 covers every file exactly; all jump targets land on op
  boundaries (387 files, 0 errors). Op 83/84 s16 pairs are coordinates, not pointers.

## Messages (op 1C)

`1C <speaker> F8 1C <indent>line1 F8 1C <indent>line2 ... F9`

| bytes | meaning |
|---|---|
| `FA`-`FF xx` | 2-byte glyph: g = (0x100-b0)<<8 | b1 (FA = 0x6xx) |
| `F9` | end of message |
| `F8 1C` | newline (renderer skips the 1C) |
| `F7` | wait for key |
| `F6` | short pause (207 uses) |
| `00`-`F1` | 1-byte glyph (`F0` = 私, `F1` = 何) |

Glyph table: EXE file offset 0x285AC, 1573 SJIS codes (index = FONT12 glyph); `tools/bscodec.py`.
Window: speaker line + up to 3 text lines, 24 cells x 12 px. Text lines start with the
indent glyph 0x00 (full-width space) except narration/choices (`head` rows) and the
continuation lines of `（...）` thoughts. Choice menus: op 1D before the 1C, then 1E jumps.
`EVENT000` = debug base-select menu (jumps to 049 = prologue).

Op 6A plays the STR movie numbered by its one-byte operand. Its handler at
`0x8001EB9C` calls the movie player at `0x8002307C` with the ID in `a0`.
