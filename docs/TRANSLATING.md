# Translating the event script (agent brief) — Brave Saga 2

Read `BASE_RULES.md` first: its rules on dialogue, pro-drop, direction, gender,
one-row-in-one-row-out and review stages all apply. This file adds the game-specific facts.

## Data

- Source rows: `work/translation/en/events/EVENTnnn.json` (`rows[]`: `id`, `speaker`
  (Japanese), `ja` (lines separated by `\n`), `indent`, `en`, optional `head`, `note`).
  Do **not** edit these files directly; other agents may be merging into them.
- Your slice: `python tools/slice.py show EVENTnnn <start> <count>` writes
  `work/translation/slices/EVENTnnn_<start>.src.txt` (rows plus 8 rows of context on each
  side, marked `~`). The speaker is shown already in English (from the glossary).
- Write your result to `work/translation/slices/EVENTnnn_<start>.json`:
  `{"rows": {"<id>": "<English>", ...}, "notes": {"<id>": "<decision or doubt>"}}`
  Use `\n` for line breaks. Every id of the slice must be present.
- Check it: `python tools/slice.py check work/translation/slices/EVENTnnn_<start>.json`.
  Fix every width problem it reports before you finish (or leave the row out and flag it).
- Set `PYTHONIOENCODING=utf-8` when running the tools; do not print long Japanese
  passages to the console (read the .src.txt files with your file-reading tool).

## The message window

- One message = a name line plus up to **3 text lines**. Each text line may be at most
  **276 px** in the proportional font, roughly 45-55 characters (`check` measures it).
  The name line is filled in automatically from `work/glossary/names.json`; do not write
  the name.
- Keep the same number of lines as the Japanese where you can; you may use fewer or more
  lines (max 3) when the English reads better. Break lines at natural phrase boundaries.
- `head: true` rows have no name: the first line is text too (narration, chapter
  captions, choice menus). They may use up to 4 lines in total.
- **Choice menus** (a `head` row whose later lines are short options, e.g.
  `拠点を選択してください。\n次へ\n竜の谷`): translate the prompt and each option on its own
  line, options short.
- Thoughts in `（...）`: render with `(...)`.
- Characters allowed: printable ASCII only. `……` -> `...`, each `…` = 1.5 dots
  (`…` -> `..`, `…………` -> `......`). 「」 -> `"` (inner `'`), 『』 -> `"`, `－`/`―` -> `-`.
  `＃` after an exclamation is a decorative mark: render it as `!` (`ぶっ壊してやるゥ＃` ->
  `I'll smash it!`); `＄` is a surprise/question mark: render as `?!` (alone in a row: `?!`).
  `＠` is a heart glyph: render it as `~`. `～` (long wavy vowel) -> stretch the word
  (`ホォ～！` -> `Hoh~!` is fine; `~` draws a plain tilde).
- Control code `{F6}` (short pause) in the Japanese must be kept at the matching point
  in the English (e.g. `だ・{F6}け・{F6}ど` -> `B-{F6}but{F6}...`).

## Names and terms

- Use `work/glossary/names.json` spellings exactly (`speakers[].en`, `units[].en`,
  `terms[].en`). `work/glossary/README*.md` explain the conventions.
- Characters with `gender: unknown` get no he/she unless the scene settles it.
- Follow the Japanese form of address (family name vs given name). Honorifics are dropped
  (`ちゃん`, `くん`, `さん`); family terms stay English ("big brother", "Sis");
  `隊長` -> "Captain", `博士` -> "Doctor"/"Dr." + name, `長官` -> "Commander".
- Attack names shouted in dialogue: use the unit/weapon glossary meaning; katakana English
  stays English (カイザーソード -> Kaiser Sword).

## Conventions carried over from Brave Saga 1

- Gust: crude lazy slang, no pronouns (gender unknown). Sharanla's `シャラ` -> "-shara".
- `先輩` -> "senpai" only where BS1 used it (Rai). `トレジア` -> "Treasure".
- Defeat / retreat quotes at the end of battle events: short and punchy.

## Report

Rows examined vs rows in slice, every non-obvious decision (referent you inferred,
kept ambiguity, tone call) in the slice `notes`, and rows you could not settle.

## Conventions set during the run

(Decisions from agent reports, added by the orchestrator. Newer agents must follow them;
reviewers fix older slices to match.)
- Battle commands: 応戦 = "Counter", 合体 = "Combine", ガッツ = "Guts" (same words in the UI).
- EVENT000 is a debug menu (base names etc.); translate plainly.
- ガイ兄ちゃん = "Big Bro Guy" (also "Big Bro Katori" etc.); HyoRyu/EnRyu's 護殿 = "Master Mamoru".
- Swan's デス accent: plain English, no "desu".
- Zonder moan: "Zooonderrr~~~."
- Forms of address: ダンナ (Shadow-Maru to Deckerd) = "Mister"; Sharanla's ワルター様 = "Lord Walter",
  イーター様 = "Lord Eta"; シード様 = "Master Seed"; 兄上 (Serious to Walter) = "Brother";
  Hiromi's お姉様 = "Big Sister"; Masaru's 姉御 = "Boss Sis"; Liger's ボクちゃん = "yours truly";
  マモル隊員 = "Member Mamoru"; ガイ機動隊長 = "Captain Guy"; the Colonel's じい = "Jii".
- Dialects (Butcho's and Masaru's Kansai, Giorgio's Bonar): light folksy English (dropped g's,
  "ya", "ain't") in casual lines; Butcho's kingly/battle lines stay plain.
- Roll-call lines: "<Name>, of <group>."
- Gender fixed during the run: Flash, Seed, Gouma (Shizuma's body), the Colonel = male;
  Primarda = female. Polonaise stays unknown.
- Lines the script repeats or quotes (branches, flashbacks) must match word for word.
- 学 = "Manabu" everywhere (he signs himself マナブ, EVENT006:2D68); the script's ガクくん
  readings are rendered "Manabu" too.
- 冴島 (male): 冴島のダンナ / 冴島さん = "Mr. Saejima"; 冴島総監 = "Chief Saejima".
- Leo's ボクちゃん = "yours truly" (as Liger). ニッポン from a foreign speaker = "Nippon".
- Debug menus: 話 = "Ep."; e.g. "Main Ep. 3", "Sub Ep. 2".
- Gender fixed after the run: the Mysterious Robot / Secret Detective (謎のロボット, ひみつ探偵) = male
  (Long-Long: 彼, EVENT140:2483); Phantom Lady = female (she is Fyana, EVENT118).
- Named lines that recur across slices (reviewers align to the first occurrence):
  EVENT115 "Oh, Shizuma." / "Oh, Shunpei!" intros (all occurrences, both EVENT115 slices);
  EVENT118 Mysterious Robot scene (0ECA-125A = 1544-18D2, 12C3-14CB = 193A-1B42);
  EVENT121:1118 = EVENT124:0A17 (光の戦士 "Warrior of Light"); EVENT146:0DF7 = EVENT146:2372
  (roll call); Gold Brave roll call in EVENT148 (first occurrence = 24ED's source).
- New terms from the last chunks are in names.json (Usshi, CB Armor, Kanayago, Sea Prison
  No. 6, Hoi Kow Lou, the 合体 calls ...).
- Review decisions: 冴島総監 = "Chief Saejima" (never "Superintendent General"); 藤堂主任 =
  "Chief Designer Todo"; 星史 (Seiji) = male. Identical lines (same speaker, same Japanese)
  are unified to their first occurrence by `tools/consistency.py --apply` after the review.
