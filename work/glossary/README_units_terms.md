# Unit and term glossary (`units_terms_bs2.json`)

Glossary of robot/unit names and recurring terms for the English translation of *Brave Saga 2* (SLPS-02580/02581).
Character names (speaker boxes) are not in this file; they belong in `names.json`.

Built from:
- `work/source/scan/units.txt`: 251 unit names from the EXE table.
- `work/source/scan/weapons.txt`: used only to spot terms. It is not translated here.
- A frequency scan of the event script (`work/translation/en/events/EVENT*.json`, 12478 rows). The scan covered katakana runs, kanji compounds, full-width Latin, and 「」/『』 quotes.
- The Brave Saga 1 glossary (`../Brave Saga/work/glossary/names.json`), with its 144 units and 235 terms.
- Web sources, linked in every entry's `source` field.

## File layout

- `units` (251, in the same order as `units.txt`): `id`, `ja`, `en` (ASCII, max 16 chars), `series`, `source`, `note`.
  - When `en` is abbreviated, the long form is in `note`.
  - Empty EXE slots (72, 74, 94, 95, 144) have `en: ""`.
- `terms` (212): `ja`, `en`, `note`, `source`.
  - Every note ends with `[N uses in event script, incl. compounds]`. This is a raw substring count. For example, ゾンダー also counts ゾンダーメタル, and 次元 also counts 異次元. Full-width Latin terms (ＡＴ, ＰＳ…) are counted as whole tokens only.
  - Two entries show 0 uses: 下忍 is only a speaker name, and 人馬兵 only appears inside unit names.

## Conventions

1. **Source priority** is the same as in BS1: official English first, then the Brave Wiki and en.wikipedia (for GaoGaiGar, the GaoGaiGar wiki and en.wikipedia's GaoGaiGar glossary), then Hepburn without macrons. When the corpus and a wiki disagree, the wiki wins.
2. **BS1 spellings are reused exactly** for every unit and term the two games share. In the JSON, `source` begins with "Brave Saga 1 glossary" for these entries. BS1 abbreviations are kept as they were: `G. Might Gaine`, `Blk. Might Gaine`, `S. Build Tiger`, `S. Fire Dagwon`, `S. Liner Dagwon`, `MkII`.
3. **Series labels** reuse the BS1 strings. New labels:
   - `The King of Braves GaoGaiGar`
   - `Brave Saga 2 original`, for Shizuma/Varion/the Baldo clan. This keeps them apart from BS1's `Brave Saga original`, which covers the Baan Gaan cast.
   - `unknown`
4. **GaoGaiGar robots use the CamelCase forms** from en.wikipedia and the GaoGaiGar wiki: ChoRyuJin, HyoRyu, EnRyu, GekiRyuJin, FuuRyu, RaiRyu, TenRyuJin, KouRyu, AnRyu, GaiGar.
   - Plain forms (Choryujin, Fuuryu…) are in the notes as alternatives.
   - Other spellings: Volfogg, Big Volfogg, Goldymarg, J-Der, King J-Der, J-Ark, Soldat J (en.wikipedia writes "Soldato J"), Renais Cardiff.
   - `Mic Sounders 13` is the name-box form of Mic Sounders the 13th.
5. **Varion, not Valion.** ヴァリオン follows en.wikipedia (*Saint of Braves Baan Gaan*: Motovarion, Saber Varion, Ace Varion, Max Varion, Varion, Victorion, Galaxion) and the Brave Wiki page "Ace Varion".
6. **Official readings from ja.wikipedia (ブレイブサーガ2)** are used where they exist. 最期の剣 is read ファイナルブレード, so it is **Final Blade**, not "Last Sword". 暗黒剣 is **Dark Sword**, and the script itself gives its other name, ソウルイーター **Soul Eater**. 方舟 is read はこぶね, so it is **the Ark**. 轟爆 is read ごうばく, so it is **Gobaku**.
7. **The Six Afeta** are written "Afeta of Fire / Water / Wind / Earth / Light / Darkness". "Afeta" has no plural -s.
8. **Epithets** use the pattern "Name the Epithet": Blair the Scorching, Seed the Torrent, Azrael the Radiant.
9. **Fake Braves (EVENT145, Queen Sodra).** Each name swaps a kana for the lookalike ソ: ン→ソ, ト→ソ, ファ→ソイ, エクス→エソス. The English keeps a visible "So" swap: Esokaiser, Soibird, So-Doon, Maiso Gaine, So-Decker, Golsodran, Soiya Dagson, Baaso Gaaso. These are our own renderings.
10. **Roll-call lines.** "<group>所属、<name>" (EVENT010:4502 etc.) becomes "<name>, of <group>".
11. **Duplicate unit rows** (Flora 117/120/186, Panda 119/171, Ganymede ×4, Oberon/Nereid/Titan ×2, Crab Gunner, Promakis, Goryu) all carry the same `en`.

## Conflicts resolved

- **ジェット合体グランバード (id 6): `Jet Granbird`.** BS1's table abbreviated it as Ｊ合体グランバード and rendered it `J Granbird` (UNVERIFIED there). BS2 spells the prefix out, so the J stands for **Jet**. **Recommend updating BS1 id 6 to "Jet Granbird"** so the two games match.
- **ギルティオン / ダークギルティオン (ids 240-241): kept as `Guildion` / `Dark Guildion`.** BS2's table spells the names with ティ ("Guilt-ion", after Guilty), while BS1 used ギルディオン → Guildion. The BS1 spelling is kept for consistency; "Guiltion" is noted as the alternative.
- **方舟 "the Ark" vs アーク星人 "Ark aliens" (a BS1 term, Dagwon).** Both are kept. In a line where both appear, write "the Ark (VARS ship)".
- **Ryuu:** `Shadow Ryuu` follows BS1's character spelling Ryuu Hashiba. The Brave Wiki style would be "Shadow Ryu".
- **先生 vs 師匠:** Flash calls Baan 先生 and Magna calls him 師匠. These are rendered **Teacher** and **Master** so the twins sound different.
- **ルンナ (Runna, id 105) is not ルナ (Luna, Dagwon, BS1).**
- **海上都市 "the sea city" is not BS1's 海浜都市 "the seaside city".**

## UNVERIFIED

Units (45):
- **BS2 villains (romanization only):** Blair, Seed, Gaap (alt Garp), Doza, Baldo (alt Baldor/Bardo), Godes (alt Gordes).
- **Event-only characters:** 105 Runna Naito, 108 Dorataro.
- **Series or identity unclear:** 119/171 Panda, 121 Secret Det. Robo.
- **Votoms "newly developed ATs" not found in Votoms sources:** 131 Slash Dog, 132 Testarossa.
- **Dougram:** 166 Dewey (series assumed). 163 Blood Vessel (context assumed).
- **Battle-only enemies with unknown series:** 175 Anomalos, 176 Odondis, 177 Opabinia, 178 Hallucigenia, 179 Raptor, 180 Ele, 181 Baron Typhoon, 182 Gallimimus, 183 Quetzalcoatl, 185 Shielder, 188 Battle Flyfish (reading of 闘飛魚 unknown), 190 Angel Bee, 200 Enemy Pot, 202 Shale.
- **Fake Braves (pun renderings):** 192-199.
- **Carried over UNVERIFIED from BS1:** Sodom, Gomorrah, Imperial, Abyss Guard, Mogneil, Monocot, VB-1 Cylic, VB-2 Jaxim, VB-3 Triogess.

Terms (14):
- Afeta
- Beltarne (alt Bertarne/Beltane)
- Baldo
- Blair the Scorching
- Seed the Torrent
- Sodra
- Great King Butcho
- Mekemeke Gang (from BS1)
- Machine World Sublimation (機界昇華)
- Triple Solar System (三重連太陽系)
- Contrafort
- CR (expansion unknown)
- Gunclap
- Baribarin

Wording chosen with no official English found (not flagged UNVERIFIED): Four Machine Kings (機界四天王), Mobile Unit (機動部隊), Evil God Soldier (邪神兵), Demon Lair (魔窟), Itako Antenna, Secret Detective (ひみつタンテー).

## Notes on sources

- brave.fandom.com and gaogaigar.fandom.com return HTTP 402 to automated fetches. As in BS1, spellings from those wikis came from page titles in search results. Re-check them in a browser when convenient.
- No English source names the Brave Saga 2 villains or Beltarne (ベルターヌ). The en.wikipedia summary calls the demons "Asmodians", but the script never uses that word, and it is not adopted here.
