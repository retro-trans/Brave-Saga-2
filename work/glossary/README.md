# Brave Saga 2 glossary

`names.json` is the glossary every translator and tool uses:

| key | entries | source file | conventions |
| --- | --- | --- | --- |
| `speakers` | 548 | `speakers_bs2.json` | `README_bs2.md` |
| `units` | 251 | `units_terms_bs2.json` | `README_units_terms.md` |
| `terms` | 212 | `units_terms_bs2.json` | `README_units_terms.md` |

`names.json` is generated: `python tools/glossary_merge.py`. Edit the source files (or the
`FIX` table in that script), never `names.json` directly. `speakers[].en` is what the build
writes into the name box (ASCII, 16 characters max).

## Merge decisions (orchestrator)

The two research passes disagreed on some spellings. One form is used everywhere
(speakers, units, terms and dialogue):

| Japanese | Used | Rejected | Why |
| --- | --- | --- | --- |
| 超竜神 / 撃龍神 / 天竜神 | ChoRyuJin / GekiRyuJin / TenRyuJin | ChouRyuuJin ... | en.wikipedia GaoGaiGar glossary style, also used for units |
| 氷竜 炎竜 風龍 雷龍 光竜 闇竜 | HyoRyu EnRyu FuuRyu RaiRyu KouRyu AnRyu | HyouRyuu ... | same |
| ゴルディーマーグ | Goldymarg | GoldyMarg | same |
| ソルダートＪ | Soldat J | Soldato J | same (unverified against the dub) |
| 空影 | Sorakage | Kuuei | Brave Wiki; Kuuei was a BS1 literal reading |
| ブレア / ゴーデス / バルドー | Brea / Godeath / Bardot | Blair / Godes / Baldo | Brave Wiki forms (from search snippets; verify in a browser) |
| 魔王バルドー | Dark Lord Bardot | Demon King Baldo | fits the 16-character name box |
| ブッチョ大王 | King Butcho | Great King Butcho | name box form used in dialogue too |
| 腸原種 / 合体原種 | Bowel Primeval / Fusion Primeval | Intest. / Combined | fits the name box |
| どれをやりますか？ (speaker slot of a choice prompt, 50 rows) | What to do? | (empty) | it is shown in the name box |

## Open questions (for a human check)

- Brave Wiki and gaogaigar.fandom refused automated fetches; spellings taken from search
  snippets are listed in `README_bs2.md` (item 13) and `README_units_terms.md`.
- ジョルジュ (Dougram): Giorgio (en.wikipedia) vs Georges.
- Hikaru and Long-Long are `unknown` gender in the BS1 data although sources say female;
  fix in both projects together.
- Fake Braves (units 192-199) are pun renderings.
