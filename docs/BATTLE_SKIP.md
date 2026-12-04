# Battle animation skip

Press **Start** on controller 1 during an attack or counterattack animation.
This applies to the current exchange. In v0.1.14, Start also cuts the current
battle voice and skips later voice and sound effect cues during fast-forward.
Results, confirmation prompts, and scripted battle dialogue run at their
normal pace.

The upper-left **Press START to skip** hint appears during skippable combat
animation. It uses the proportional English font with a one-pixel dark
shadow and a light-to-dark gradient over the arena. The hint clears at the results.

## Implementation

Both discs use the same battle loop. The frame-end hook at `0x8003EA44` reads the
phase at `0x801F8D50` and the newly pressed pad 1 buttons at `0x8008E926`.
Phases 0–6, 8–9, and 11–12 are eligible. Normal screen updates resume when the
exchange reaches a result, an input wait, or scripted dialogue.

The game still runs its battle update on every tick. During fast-forward, the
hook skips building the 3D model ordering table at `0x8003D4D8` and sending
the draw lists at `0x8003D4F0` and `0x8003EA2C`. It groups up to 32 updates
between explicit VBlank waits. The console's normal interrupts continue, and
the game still calculates damage and rewards. The skip uses the gap at
`0x8000EA00` in the existing resident font block. In v0.1.5 the hint starts
at `0x8000F100`. It submits a
temporary DMA list of untextured rectangles
with the original GPU routines and waits for the GPU before releasing the list.

The battle setup and cleanup initialize and clear the skip flags. The two XA
playback call sites record whether the current voice began during a skippable
battle phase. Start calls the native XA stop request at `0x8001BDF8` for that
voice. The CD callback mutes and pauses the stream, waits for the drive to
acknowledge, and clears the busy flag used by the battle scripts. During the
skip, the same battle phases suppress new XA and sound effect starts. The
hook at `0x8001EA18` also avoids starting new battle sound effect bank reads
while fast-forwarding. The script continues to poll the native loader, so
any in-flight load can finish normally. Music and the original sound effect
key-off calls stay in use.

## Verification

The hook's input, drawing, and VBlank paths were checked across all 15 battle
phases. In DuckStation, Start activated during the prologue's scripted
exchange, fast-forwarded the attack and counterattack, and returned to normal
rendering at the result. The original battle cleanup then resumed the story.
Replaying the same exchange at normal speed produced the same phase sequence
and recorded HP totals. The measured wait to the result was 1,331 VBlanks
with Start and 1,906 at normal speed.
Both disc images contain the same hook and resident code.

In v0.1.4, DuckStation captured the upper-left hint during combat and the
same screen region during the results. All 249 white lettering pixels were
present during combat. The results capture had zero white pixels at those
positions. Both executable extents match v0.1.3.

In v0.1.5, DuckStation's battle capture matched all 249 shaded ink pixels and
214 shadow pixels. No hint pixels appeared at the results. Confirming the
result resumed story dispatch. The native GPU packet and Start paths were
checked across all 15 battle phases.

The v0.1.14 check pressed Start during the same active voice in `EVENT049` on
both builds. In DuckStation, the XA busy flag cleared 15 VBlanks after Start,
down from 176 in v0.1.13. The result appeared after 569 VBlanks, down from
1,190. Two later voice cues were skipped. Both combatants finished with the
same HP and EP in each run, and the native story dispatch resumed after the
result. The audio guards were checked across all 15 battle phases.

In v0.1.19, the same scripted exchange reached its result 279 VBlanks after
Start, down from 569 with the previous skip code. Start was pressed at the
same point during an active voice and the XA busy flag cleared after 15
VBlanks. The game preserved both fighters' final HP and resumed native story
dispatch after confirmation. The skip omitted the counterattack's sound
effect bank load. Combat scripts still load the visual data they reference.

## Console timing

The shorter interval between animation updates changes how quickly the game
issues animation-related effects while CD and SPU activity still follows
hardware timing. The audio stop uses the original drive command and callback
sequence. Physical PlayStation playback remains unverified.
