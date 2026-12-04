"""Merge the agent glossaries into work/glossary/names.json and apply the orchestrator's
spelling decisions (see work/glossary/README.md, "Merge decisions").

    python tools/glossary_merge.py
"""
import json
import re
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, 'work', 'glossary')

# applied to every `en` / `full` (speakers) and `en` (units, terms), in this order
FIX = [
    ('RyuuJin', 'RyuJin'), ('ChouRyuJin', 'ChoRyuJin'), ('HyouRyuu', 'HyoRyu'),
    ('EnRyuu', 'EnRyu'), ('FuuRyuu', 'FuuRyu'), ('RaiRyuu', 'RaiRyu'), ('KouRyuu', 'KouRyu'),
    ('AnRyuu', 'AnRyu'), ('GoldyMarg', 'Goldymarg'), ('Soldato J', 'Soldat J'),
    ('Intest. Primeval', 'Bowel Primeval'), ('Combined Primeval', 'Fusion Primeval'),
    ('Kuuei', 'Sorakage'), ('Demon King Baldo', 'Dark Lord Bardot'), ('Baldo', 'Bardot'),
    ('Blair', 'Brea'), ('Godes', 'Godeath'), ('Great King Butcho', 'King Butcho'),
]


WORDS = {'Baldo', 'Blair', 'Godes', 'Kuuei'}    # replaced as whole words only

# speaker strings that are prompts, not names, but sit in the name slot of some rows
SPEAKER_SET = {'どれをやりますか？': 'What to do?'}   # choice prompt (50 rows)


# additions / corrections reported by translation agents
EXTRA_TERMS = [
    ('剣の一族', 'the Sword Clan', 'Shizuma\'s clan (最期の剣). Added from agent report (EVENT001).'),
    ('再誕の儀', 'the Rite of Rebirth', 'Added from agent report (EVENT001).'),
    ('獅子王博士', 'Dr. Shishioh', 'Leo Shishioh (Guy\'s father) unless the scene names Liger. Agent report (EVENT003).'),
    ('マリオ', 'Mario', 'Kouta\'s pet. Agent report (EVENT001).'),
    ('コトミ', 'Kotomi', 'Exkaiser character. Agent report (EVENT001).'),
    ('チビボス', 'Little Boss', 'Shadow-Maru\'s nickname for Yuta. Agent report (EVENT001).'),
    ('ガッツ', 'Guts', 'Guts points (battle resource). Agent report (EVENT000).'),
    ('応戦', 'Counter', 'Battle command (respond to an attack). UI uses the same word.'),
    ('合体', 'Combine', 'Battle command; in dialogue "combine"/"merge" as fits (Final Fusion stays).'),
    ('オーボス', 'Orbos', 'Da-Garn villain. Agent report (EVENT007).'),
    ('オーリン', 'Aurin', 'Da-Garn. Agent report (EVENT007).'),
    ('勇者の石', 'Brave Stones', 'Da-Garn. Agent report (EVENT007).'),
    ('鬼押出', 'Onioshidashi', 'Place (Gunma). Agent report (EVENT009).'),
    ('戸部学', 'Manabu Tobe', 'Full name of Manabu. Run report.'),
    ('ＯＮ－０４地区', 'Area ON-04', 'Pattern for the other ON-xx areas. Run report.'),
    ('風魔', 'the Fuma', 'Run report.'),
    ('デロイア人', 'Deloyerans', 'Dougram. Run report.'),
    ('ＲＳ部隊', 'Red Shoulder unit', 'Votoms. Run report.'),
    ('バニラ', 'Vanilla', 'Votoms. Run report.'),
    ('ココナ', 'Coconna', 'Votoms. Run report.'),
    ('ウワサの刑事、エン・アンド・ゲキ', 'the Notorious Detectives, En & Geki', 'Run report.'),
    ('プラスエネルギー', 'Plus Energy', 'Run report.'),
    ('ビルドチーム', 'Build Team', 'Run report.'),
    ('竜の谷', 'Dragon Valley', 'Run report.'),
    ('山海高校超常現象研究会', 'Sankai High Paranormal Research Club', 'Run report.'),
    ('フェリア', 'Feria', "Queen Feria, Jordy's mother. Run report."),
    ('鉄の城', 'Iron Castle', 'Run report.'),
    ('サマリン博士', 'Dr. Samarin', 'Dougram. Run report.'),
    ('代行弁務官', 'acting commissioner', 'Dougram. Run report.'),
    ('解放軍', 'Liberation Army', 'Dougram. Run report.'),
    ('使い魔', 'familiars', 'Run report.'),
    ('整備部', 'Maintenance Division', 'Run report.'),
    ('キングローダー', 'King Loader', 'Exkaiser. Run report.'),
    ('ヨーゼフ', 'Josef', "Hana's pet. Run report."),
    ('疾風迅雷斬り', 'Gale-Thunder Slash', 'Sky Goldran attack (unverified). Run report.'),
    ('ガイスター４将', 'the four Geister commanders', 'Run report.'),
    ('ダイノガイスト様', 'Lord Dino Geist', 'Run report.'),
    ('ジョジョ', 'JoJo', "Jordy's alias. Run report."),
    ('北極ライオン', 'polar lion', "Isamu/Ai's name for Galeon. Run report."),
    ('機界３１原種', 'the 31 Machine Primevals', 'Run report.'),
    ('スタリー', 'Stally', 'Run report.'),
    ('ガオーマシン', 'Gao Machines', 'Run report.'),
    ('ヘル・アンド・ヘブン', 'Hell and Heaven', 'Run report.'),
    ('鳳凰合体', 'Phoenix Combination', 'Run report.'),
    ('友情合体', 'Friendship Combination', 'Run report.'),
    ('獣王合体', 'Beast King Combine', 'Run report.'),
    ('シンパレート値', 'sympa-rate', 'Run report.'),
    ('艦長代理', 'Acting Captain', 'Run report.'),
    ('レディピンキー', 'Lady Pinky', 'Da-Garn. Run report.'),
    ('錬気体', 'spirit-forged body', 'Run report.'),
    ('スーパーファイヤーダグオン', 'Super Fire Dagwon', 'Run report.'),
    ('空間斬り', 'Space Slash', 'Shizuma technique. Run report.'),
    ('プロテクトシェード', 'Protect Shade', 'Run report.'),
    ('Ｇシステム', 'G-System', 'Run report.'),
    ('空中庭園', 'Sky Garden', 'Run report.'),
    ('完全体', 'Complete Form', 'Run report.'),
    ('マイナス思念', 'Minus Thoughts', 'Run report.'),
    ('ラティオ', 'Latio', "Mamoru's true name. Run report."),
    ('アルマ', 'Arma', "Kaidou's true name. Run report."),
    ('青い悪魔', 'Blue Devil', 'Votoms rumour nickname. Run report.'),
    ('黒い神', 'the Black God', 'Galient. Run report.'),
    ('カルラ', 'Karla', 'Run report.'),
    ('ステラ', 'Stella', 'Run report.'),
    ('デビルの塔', 'Devil Tower', 'Fighbird. Run report.'),
    ('ＶＡＲＳセカンド・ラボ', 'VARS Second Lab', 'Run report.'),
    ('サトル', 'Satoru', 'Run report.'),
    ('戦闘特別模式', 'Special Battle Mode', 'Debug text. Run report.'),
    ('Ｇリキッド', 'G-Liquid', 'GaoGaiGar term. Added from agent report (EVENT002:094C).'),
    ('ウッシー', 'Usshi', "Hyuuma's nickname for Ushiyama. Run report (chunk 137)."),
    ('ＣＢアーマー', 'CB Armor', 'Run report (chunk 138).'),
    ('光の戦士', 'Warrior of Light', "Secret Detective's former title. Run report (chunk 141)."),
    ('伝説の鉄巨人', 'Legendary Iron Giant', 'Run report (chunk 141).'),
    ('不死身の男', 'the Immortal Man', "Joe's epithet. Run report (chunk 147)."),
    ('黄金剣士', 'Golden Swordsman', 'Gold Brave roll call. Run report (chunk 148).'),
    ('鋼鉄武装', 'Steel Armament', 'Gold Brave roll call. Run report (chunk 148).'),
    ('黄金獣合体', 'Golden Beast Combination', 'Gold Brave roll call. Run report (chunk 148).'),
    ('緑の星', 'the Green Planet', 'Pairs with the Red Planet. Run report (chunk 162).'),
    ('いぶくろ', 'Stomach', 'The Stomach Primeval. Run report (chunk 164).'),
    ('ＧＧＧ勇者部隊', 'GGG Brave Squad', 'Run report (chunk 164).'),
    ('龍神合体', 'Dragon God Combination', 'Run report (chunk 166).'),
    ('地球合体', 'Earth Combination', 'Run report (chunk 166).'),
    ('火炎合体', 'Flame Combination', 'Run report (chunk 166).'),
    ('警察合体', 'Police Combination', 'Run report (chunk 166).'),
    ('ホイ・コウ・ロウ', 'Hoi Kow Lou', 'Might Gaine villain (male). Run report (chunk 167).'),
    ('ホイ様', 'Lord Hoi', 'Run report (chunk 168).'),
    ('勇者軍団', 'Brave Army', 'Run report (chunk 167).'),
    ('海上監獄ＮＯ．６', 'Sea Prison No. 6', 'Run report (chunk 169).'),
    ('万能力作驚愕艦カナヤゴ', 'Astounding All-Purpose Masterwork Ship Kanayago', 'Run report (chunk 174).'),
    ('カナヤゴ', 'Kanayago', 'Run report (chunk 174).'),
    ('カーペンターズ', 'Carpenters', 'Run report (chunk 174).'),
    ('機界新種', 'Machine World New Species', 'Run report (chunk 174).'),
    ('ＧＧＧダイヤル', 'GGG Dial', 'Run report (chunk 174).'),
    ('タンテーさん', 'Mr. Detective', "Shunpei's name for the Secret Detective. Run report (chunk 161)."),
    ('藤堂主任', 'Chief Designer Todo', 'Run report (chunk 153).'),
    ('冴島総監', 'Chief Saejima', 'Not "Superintendent General". Review decision.'),
    ('ゴウト', 'Gotho', 'Votoms (EVENT011). Review report.'),
]
OVERRIDE = {    # existing terms whose English the review changed
    '総監': ('Chief', "Saejima's rank; \"Chief Saejima\" convention. Review decision."),
}
GENDER = {
    'ロンロン': 'female',     # Manami calls her 彼女 (EVENT001:4E80); BS1 personality says "her"
    'ロンロンの声': 'female',
    'ひかる': 'female',       # ja.wikipedia: daughter (娘)
    'フラッシュ': 'male', 'フラッシュの声': 'male',    # Magna's 弟 (EVENT018:3BFD, EVENT028:1D49)
    'プリマーダ': 'female',                             # 愚かな女 (chunk 58)
    'シード': 'male', 'シードの声': 'male',            # called オッサン (EVENT037:3C8B)
    'ゴウマ': 'male', 'ゴウマの声': 'male',            # 彼 in Shizuma's body (EVENT040)
    'カーネル': 'male',                                 # Manami: 彼 (chunk 80)
    '冴島': 'male', '冴島総監': 'male',                # J-Decker's Superintendent Saejima
    'ドラ代': 'female',                                 # この娘 (EVENT110)
    'ライアン': 'male', 'ライアンの声': 'male',        # Dagwon
    '謎のロボット': 'male', 'ひみつ探偵': 'male',      # Long-Long: 彼 (EVENT140:2483)
    'ファンタム・レディ': 'female',
    '星史': 'male', '星史の声': 'male',
    '藤堂': 'male', '藤堂の声': 'male',                # Chief Designer Todo (GaoGaiGar, male)                # Da-Garn's boy hero (review units)                     # she is Fyana (EVENT118 dream scene)
}


def fix(s):
    for a, b in FIX:
        if a in WORDS:
            s = re.sub(r'\b%s\b' % re.escape(a), b, s)
        else:
            s = s.replace(a, b)
    return s


def fix_all(e):
    for k in ('en', 'full', 'role', 'personality', 'note'):
        if e.get(k):
            e[k] = fix(e[k])


def main():
    sp = json.load(open(os.path.join(G, 'speakers_bs2.json'), encoding='utf-8'))['speakers']
    ut = json.load(open(os.path.join(G, 'units_terms_bs2.json'), encoding='utf-8'))
    for e in sp:
        fix_all(e)
        if e['ja'] in GENDER:
            e['gender'] = GENDER[e['ja']]
        if e['ja'] in SPEAKER_SET:
            e['en'] = SPEAKER_SET[e['ja']]
        assert len(e['en']) <= 16 and e['en'].isascii(), e['en']
    for e in ut['units'] + ut['terms']:
        fix_all(e)
        assert e['en'].isascii(), e['en']
    have = {e['ja'] for e in ut['terms']}
    for e in ut['terms']:
        if e['ja'] in OVERRIDE:
            e['en'], e['note'] = OVERRIDE[e['ja']]
    for ja, en, note in EXTRA_TERMS:
        if ja not in have:
            ut['terms'].append({'ja': ja, 'en': en, 'note': note, 'source': 'script'})
    out = {'speakers': sp, 'units': ut['units'], 'terms': ut['terms']}
    json.dump(out, open(os.path.join(G, 'names.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('speakers %d, units %d, terms %d' % (len(sp), len(ut['units']), len(ut['terms'])))


if __name__ == '__main__':
    main()
