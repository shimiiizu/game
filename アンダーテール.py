"""
SOULTALE - Undertale風RPG
操作:
  矢印キー : メニュー選択 / ハート移動（バトル中）
  Z / Enter: 決定
  X        : キャンセル
  ESC      : タイトルへ
"""

import pygame
import sys
import math
import random

pygame.init()
pygame.mixer.init()

# ─── 定数 ────────────────────────────────────────
W, H = 640, 480
FPS  = 60

BLACK  = (0,   0,   0)
WHITE  = (255, 255, 255)
GRAY   = (150, 150, 150)
DKGRAY = (40,  40,  40)
YELLOW = (255, 255,  80)
RED    = (255,  60,  60)
GREEN  = (80,  255,  80)
CYAN   = (80,  220, 255)
ORANGE = (255, 160,  60)
PINK   = (255, 130, 200)
PURPLE = (180,  80, 255)
BLUE   = (80,  130, 255)
LTBLUE = (160, 200, 255)

screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("あーちゃんTALE")
clock  = pygame.time.Clock()

# ─── フォント ─────────────────────────────────────
def load_font(size):
    for name in ["MS Gothic", "Yu Gothic", "Meiryo", "monospace"]:
        try:
            f = pygame.font.SysFont(name, size)
            return f
        except:
            pass
    return pygame.font.Font(None, size)

FONT_S  = load_font(16)
FONT_M  = load_font(20)
FONT_L  = load_font(28)
FONT_XL = load_font(48)

def draw_text(surface, txt, x, y, color=WHITE, font=FONT_M, anchor="topleft"):
    surf = font.render(txt, True, color)
    r = surf.get_rect()
    setattr(r, anchor, (x, y))
    surface.blit(surf, r)

def draw_text_wrap(surface, txt, x, y, max_w, color=WHITE, font=FONT_M, line_h=26):
    words = txt.split(" ")
    line  = ""
    lines = []
    for w in words:
        test = line + w + " "
        if font.size(test)[0] > max_w and line:
            lines.append(line)
            line = w + " "
        else:
            line = test
    if line:
        lines.append(line)
    for i, l in enumerate(lines):
        draw_text(surface, l.strip(), x, y + i * line_h, color, font)
    return len(lines)

# ─── ハート描画 ───────────────────────────────────
def draw_heart(surface, x, y, size=8, color=RED):
    pts = []
    for i in range(360):
        a = math.radians(i)
        hx = size * 16 * (math.sin(a)**3)
        hy = -size * (13*math.cos(a) - 5*math.cos(2*a) - 2*math.cos(3*a) - math.cos(4*a))
        pts.append((x + hx/16, y + hy/16))
    pygame.draw.polygon(surface, color, pts)

# ─── エネミー定義 ─────────────────────────────────
ENEMIES = [
    {
        "name": "フロギー",
        "hp": 20, "atk": 4, "def": 0,
        "color": GREEN,
        "flavor": "かわいいカエルの魔物。よく見ると目が潤んでいる。",
        "acts": ["なでる", "うたう", "みつめる"],
        "act_result": {
            "なでる":   ["フロギーはよろこんだ！\nご機嫌になりそうだ。", True],
            "うたう":   ["♪ケロケロ〜♪\nフロギーが一緒に歌った！", False],
            "みつめる": ["フロギーと目があった。\n…なんか恥ずかしい。", False],
        },
        "spare_act": "なでる",
        "spare_count": 1,
        "spared_msg": "フロギーはうれしそうに\nぴょんと跳んで去っていった。",
        "kill_msg":   "フロギーは倒れた。\n誰かの涙が地面に落ちた。",
        "battle_talks": [
            "ケロ〜！（楽しそうだ）",
            "…ケロ。（不安そう）",
            "ケロケロ！（なにか叫んでいる）",
        ],
        "exp": 10, "gold": 12,
        "attack_pattern": "simple",
    },
    {
        "name": "クリスタルスライム",
        "hp": 35, "atk": 6, "def": 1,
        "color": CYAN,
        "flavor": "水晶でできたスライム。光を受けてきらきら輝く。",
        "acts": ["ひかりをあてる", "しらべる", "はなしかける"],
        "act_result": {
            "ひかりをあてる": ["スライムがきらきら光った！\nうれしそうに揺れている。", True],
            "しらべる":       ["ATK 6 / DEF 1\nかたさ：やわらかい", False],
            "はなしかける":   ["…ぷるぷる。\n（言葉は通じないようだ）", False],
        },
        "spare_act": "ひかりをあてる",
        "spare_count": 2,
        "spared_msg": "スライムはきらきら輝きながら\nとけて消えていった。",
        "kill_msg":   "スライムは砕け散った。\n小さな水晶が床に残った。",
        "battle_talks": [
            "ぷるん！（はしゃいでいる）",
            "ぷる…（少し疲れたようだ）",
            "ぷるぷる！（なにか訴えている）",
        ],
        "exp": 18, "gold": 20,
        "attack_pattern": "circle",
    },
    {
        "name": "フレイムナイト",
        "hp": 60, "atk": 9, "def": 3,
        "color": ORANGE,
        "flavor": "炎の鎧をまとった騎士の魔物。甲冑の中は空っぽらしい。",
        "acts": ["よろいをたたく", "なかみをさがす", "ほめる"],
        "act_result": {
            "よろいをたたく": ["カンカン！と鳴り響いた。\n中から「やめろ！」と声がした。", False],
            "なかみをさがす": ["甲冑の隙間をのぞいてみた。\n…本当に誰もいなかった。", False],
            "ほめる":         ["「お前の炎は美しい！」\nフレイムナイトは照れている。", True],
        },
        "spare_act": "ほめる",
        "spare_count": 2,
        "spared_msg": "フレイムナイトは\n「また会おう」と言い\n炎とともに消えた。",
        "kill_msg":   "フレイムナイトの炎が消えた。\n空の甲冑だけが残った。",
        "battle_talks": [
            "「我が炎を喰らえ！」（古くさい）",
            "「…なかなかやるな」（認めた？）",
            "「炎は止まらぬ！」（熱い）",
        ],
        "exp": 30, "gold": 40,
        "attack_pattern": "wave",
    },
    {
        "name": "ルーンウィッチ",
        "hp": 80, "atk": 12, "def": 2,
        "color": PURPLE,
        "flavor": "古代魔法を操る魔女の魔物。実はかなりの寂しがりや。",
        "acts": ["まほうをほめる", "ダンスにさそう", "おしゃべりする"],
        "act_result": {
            "まほうをほめる": ["「…そ、そんなことないわ！」\n（でも少しうれしそう）", False],
            "ダンスにさそう": ["「…わ、私とダンスを？」\nウィッチはとまどっている。", True],
            "おしゃべりする": ["「話しかけてくるのは久しぶり」\n「みんな怖がって逃げるの」", True],
        },
        "spare_act": "おしゃべりする",
        "spare_count": 2,
        "spared_msg": "ウィッチはほほえんだ。\n「また話しかけてね」\nそう言って星になった。",
        "kill_msg":   "ウィッチは静かに消えた。\n最後まで誰かを待っていた。",
        "battle_talks": [
            "「邪魔者め！」（目が潤んでいる）",
            "「…なぜ逃げないの？」（不思議そう）",
            "「こんな気持ちは初めて…」（複雑）",
        ],
        "exp": 50, "gold": 60,
        "attack_pattern": "spiral",
    },
]

# ─── ゲームクラス ─────────────────────────────────
class Game:
    def __init__(self):
        self.state = "title"
        self.frame = 0
        self._just_pressed_keys = set()
        self.reset()

    def reset(self):
        self.player = {
            "name": "プレイヤー",
            "hp": 20, "max_hp": 20,
            "atk": 5, "def": 0,
            "exp": 0, "lv": 1, "gold": 0,
        }
        self.state = "title"
        self.frame = 0
        self.enemy_queue = list(range(len(ENEMIES)))
        self.current_enemy_idx = 0
        self.kills = 0
        self.spares = 0

        # オーバーワールド
        self.ow_x = 100
        self.ow_y = H // 2
        self.ow_speed = 3
        self.ow_room = 0
        self.ow_talking = False

        # バトル
        self.battle = {}

        # ダイアログ
        self.dlg_lines = []
        self.dlg_page  = 0
        self.dlg_cb    = None
        self.dlg_char  = 0  # タイプライター用
        self.dlg_timer = 0

        # エンドロール
        self.end_timer = 0
        self.end_type  = ""  # "pacifist" / "genocide" / "neutral"

    # ─── メインループ ──────────────────────────────
    def run(self):
        while True:
            self._just_pressed_keys = set()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    self._just_pressed_keys.add(event.key)
                    if event.key == pygame.K_ESCAPE:
                        self.state = "title"
                        self.reset()

            self.update()
            self.draw()
            clock.tick(FPS)

    # ─── 更新 ──────────────────────────────────────
    def update(self):
        self.frame += 1
        if self.state == "title":
            self.update_title()
        elif self.state == "overworld":
            self.update_overworld()
        elif self.state == "dialogue":
            self.update_dialogue()
        elif self.state == "battle":
            self.update_battle()
        elif self.state == "ending":
            self.update_ending()

    # ─── タイトル ──────────────────────────────────
    def update_title(self):
        if self.is_just_pressed(pygame.K_z) or self.is_just_pressed(pygame.K_RETURN):
            self.reset()
            self.state = "overworld"

    # ─── オーバーワールド ─────────────────────────
    def update_overworld(self):
        if self.ow_talking:
            return
        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_LEFT]:  dx -= 1
        if keys[pygame.K_RIGHT]: dx += 1
        if keys[pygame.K_UP]:    dy -= 1
        if keys[pygame.K_DOWN]:  dy += 1
        # 右端で次のルームへ
        self.ow_x += dx * self.ow_speed
        self.ow_y += dy * self.ow_speed
        self.ow_x = max(30, min(W - 30, self.ow_x))
        self.ow_y = max(80, min(H - 80, self.ow_y))

        room = self.ow_room
        # ルーム0にはNPCがいる
        if room == 0:
            npc_x, npc_y = 520, H // 2
            dist = math.hypot(self.ow_x - npc_x, self.ow_y - npc_y)
            if dist < 50 and (self.is_just_pressed(pygame.K_z) or self.is_just_pressed(pygame.K_RETURN)):
                lines = [
                    "ここはアンダーワールド。",
                    "魔物たちが暮らす世界だ。",
                    "バトルでは 4 つの選択肢がある。",
                    "FIGHT … 攻撃する",
                    "ACT … 特別な行動をする",
                    "ITEM … アイテムを使う",
                    "MERCY … 見逃す / 逃げる",
                    "誰も傷つけずに\nクリアすることもできる。",
                    "右に進むと次のエリアだ。",
                    "気をつけて行きなさい。",
                ]
                self.start_dialogue(lines, cb=None)
                return
            # 右端ドア
            if self.ow_x > W - 40:
                self.ow_room = 1
                self.ow_x = 60
                self.trigger_battle(0)
                return
        else:
            # 右端で次のルームへ（バトル後）
            if self.ow_x > W - 40:
                next_room = room + 1
                next_enemy = next_room - 1  # room 1 → enemy 0, room 2 → enemy 1, ...
                if next_enemy < len(ENEMIES):
                    self.ow_room = next_room
                    self.ow_x = 60
                    self.trigger_battle(next_enemy)
                else:
                    # 全員クリア
                    self.finish_game()

    def trigger_battle(self, enemy_idx):
        e_data = ENEMIES[enemy_idx]
        self.battle = {
            "enemy_idx": enemy_idx,
            "enemy": {
                "name": e_data["name"],
                "hp": e_data["hp"],
                "max_hp": e_data["hp"],
                "atk": e_data["atk"],
                "def": e_data["def"],
                "color": e_data["color"],
                "flavor": e_data["flavor"],
                "acts": e_data["acts"],
                "act_result": e_data["act_result"],
                "spare_act": e_data["spare_act"],
                "spare_count": e_data["spare_count"],
                "spare_done": 0,
                "spared": False,
                "dead": False,
                "spared_msg": e_data["spared_msg"],
                "kill_msg": e_data["kill_msg"],
                "battle_talks": e_data["battle_talks"],
                "talk_idx": 0,
                "exp": e_data["exp"],
                "gold": e_data["gold"],
                "attack_pattern": e_data["attack_pattern"],
            },
            "phase": "intro",      # intro/menu/act_select/item/player_turn/enemy_turn/result/spare/end
            "menu_idx": 0,
            "act_idx": 0,
            "msg": "",
            "msg_lines": [],
            "msg_timer": 0,
            "result_cb": None,
            # ハート
            "heart_x": W // 2,
            "heart_y": 390,
            "heart_speed": 3.5,
            # バトルボックス
            "box_x": 180, "box_y": 320,
            "box_w": 280, "box_h": 110,
            # 弾
            "bullets": [],
            "bullet_timer": 0,
            "turn_timer": 0,
            "turn_duration": 200,
            # HP演出
            "hp_anim": self.player["hp"],
            "flash": 0,
            "enemy_flash": 0,
            # ダメージ表示
            "dmg_texts": [],
            "intro_timer": 60,
        }
        self.state = "battle"

    # ─── バトル更新 ────────────────────────────────
    def update_battle(self):
        b = self.battle
        e = b["enemy"]

        # ダメージテキスト更新
        b["dmg_texts"] = [(x, y-1, txt, col, life-1) for x, y, txt, col, life in b["dmg_texts"] if life > 0]

        if b["flash"] > 0: b["flash"] -= 1
        if b["enemy_flash"] > 0: b["enemy_flash"] -= 1

        phase = b["phase"]

        # ─ イントロ ─
        if phase == "intro":
            b["intro_timer"] -= 1
            if b["intro_timer"] <= 0:
                b["phase"] = "enemy_talk"
                b["msg_lines"] = [e["name"] + "があらわれた！", e["battle_talks"][0]]
                b["msg_timer"] = 120

        # ─ 敵セリフ ─
        elif phase == "enemy_talk":
            b["msg_timer"] -= 1
            if b["msg_timer"] <= 0:
                b["phase"] = "menu"
                b["menu_idx"] = 0

        # ─ メニュー ─
        elif phase == "menu":
            if self.is_just_pressed(pygame.K_LEFT):
                b["menu_idx"] = (b["menu_idx"] - 1) % 4
            if self.is_just_pressed(pygame.K_RIGHT):
                b["menu_idx"] = (b["menu_idx"] + 1) % 4
            if self.is_just_pressed(pygame.K_z) or self.is_just_pressed(pygame.K_RETURN):
                choice = b["menu_idx"]
                if choice == 0:   # FIGHT
                    self.do_fight()
                elif choice == 1: # ACT
                    b["phase"] = "act_select"
                    b["act_idx"] = 0
                elif choice == 2: # ITEM
                    self.do_item()
                elif choice == 3: # MERCY
                    self.do_mercy()

        # ─ ACT選択 ─
        elif phase == "act_select":
            acts = e["acts"]
            if self.is_just_pressed(pygame.K_UP):
                b["act_idx"] = (b["act_idx"] - 1) % len(acts)
            if self.is_just_pressed(pygame.K_DOWN):
                b["act_idx"] = (b["act_idx"] + 1) % len(acts)
            if self.is_just_pressed(pygame.K_x):
                b["phase"] = "menu"
            if self.is_just_pressed(pygame.K_z) or self.is_just_pressed(pygame.K_RETURN):
                act_name = acts[b["act_idx"]]
                msg, progress = e["act_result"][act_name]
                if progress:
                    e["spare_done"] = min(e["spare_done"] + 1, e["spare_count"])
                    if e["spare_done"] >= e["spare_count"]:
                        e["spared"] = True
                b["msg_lines"] = msg.split("\n")
                b["msg_timer"] = 100
                b["phase"] = "act_result"

        # ─ ACT結果 ─
        elif phase == "act_result":
            b["msg_timer"] -= 1
            if b["msg_timer"] <= 0:
                self.enemy_turn()

        # ─ アイテム結果 ─
        elif phase == "item_result":
            b["msg_timer"] -= 1
            if b["msg_timer"] <= 0:
                self.enemy_turn()

        # ─ 敵のターン（弾幕） ─
        elif phase == "enemy_turn":
            b["turn_timer"] += 1
            self.update_heart()
            self.update_bullets()
            self.spawn_bullets()
            if b["turn_timer"] >= b["turn_duration"]:
                b["bullets"] = []
                b["phase"] = "menu"
                b["menu_idx"] = 0
                # 敵の台詞ローテーション
                talks = e["battle_talks"]
                e["talk_idx"] = (e["talk_idx"] + 1) % len(talks)

        # ─ FIGHT結果 ─
        elif phase == "fight_result":
            b["msg_timer"] -= 1
            if b["msg_timer"] <= 0:
                if e["dead"]:
                    b["phase"] = "end"
                    b["msg_lines"] = e["kill_msg"].split("\n") + [
                        f'EXP +{e["exp"]}  G +{e["gold"]}',
                    ]
                    b["msg_timer"] = 180
                    self.player["exp"] += e["exp"]
                    self.player["gold"] += e["gold"]
                    self.kills += 1
                    self.level_up_check()
                else:
                    self.enemy_turn()

        # ─ スペア ─
        elif phase == "spare_result":
            b["msg_timer"] -= 1
            if b["msg_timer"] <= 0:
                b["phase"] = "end"
                b["msg_lines"] = e["spared_msg"].split("\n")
                b["msg_timer"] = 180
                self.player["exp"] += e["exp"] // 2
                self.player["gold"] += e["gold"]
                self.spares += 1

        # ─ 終了 ─
        elif phase == "end":
            b["msg_timer"] -= 1
            if b["msg_timer"] <= 0:
                self.state = "overworld"

        # ─ ゲームオーバー ─
        elif phase == "gameover":
            b["msg_timer"] -= 1
            if b["msg_timer"] <= 0:
                self.reset()

        # HPアニメーション
        target = self.player["hp"]
        b["hp_anim"] += (target - b["hp_anim"]) * 0.15

    def do_fight(self):
        b = self.battle
        e = b["enemy"]
        p = self.player
        raw  = p["atk"] + random.randint(0, 4)
        dmg  = max(1, raw - e["def"])
        e["hp"] -= dmg
        b["enemy_flash"] = 20
        b["dmg_texts"].append((W//2 + random.randint(-20,20), 180, f"-{dmg}", YELLOW, 50))
        if e["hp"] <= 0:
            e["hp"]  = 0
            e["dead"] = True
            msg = f"{e['name']}に {dmg} のダメージ！\n息の根が止まった。"
        else:
            msg = f"{e['name']}に {dmg} のダメージ！\n（残りHP {e['hp']}）"
        b["msg_lines"] = msg.split("\n")
        b["msg_timer"] = 100
        b["phase"] = "fight_result"

    def do_item(self):
        b = self.battle
        p = self.player
        heal = min(p["max_hp"] - p["hp"], 10)
        p["hp"] += heal
        if heal > 0:
            b["dmg_texts"].append((W//2, 420, f"+{heal}", GREEN, 60))
            msg = f"スパイダードーナツを食べた！\nHPが {heal} 回復した。"
        else:
            msg = "HPはもう満タンだ。"
        b["msg_lines"] = msg.split("\n")
        b["msg_timer"] = 100
        b["phase"] = "item_result"

    def do_mercy(self):
        b = self.battle
        e = b["enemy"]
        if e["spared"]:
            b["msg_lines"] = ["見逃した！"]
            b["msg_timer"] = 60
            b["phase"] = "spare_result"
        else:
            needed = e["spare_count"] - e["spare_done"]
            if needed > 0:
                b["msg_lines"] = [f"まだ見逃せない…", f"（ACTをあと{needed}回試そう）"]
            else:
                b["msg_lines"] = ["逃げることができなかった！"]
            b["msg_timer"] = 80
            b["phase"] = "act_result"  # 敵ターンへ続く

    def enemy_turn(self):
        b = self.battle
        e = b["enemy"]
        b["phase"] = "enemy_turn"
        b["turn_timer"] = 0
        b["bullets"] = []
        b["bullet_timer"] = 0
        # ハートをボックス中心にリセット
        b["heart_x"] = b["box_x"] + b["box_w"] // 2
        b["heart_y"] = b["box_y"] + b["box_h"] // 2

    def update_heart(self):
        b = self.battle
        keys = pygame.key.get_pressed()
        spd = b["heart_speed"]
        bx, by = b["box_x"], b["box_y"]
        bw, bh = b["box_w"], b["box_h"]
        if keys[pygame.K_LEFT]:  b["heart_x"] -= spd
        if keys[pygame.K_RIGHT]: b["heart_x"] += spd
        if keys[pygame.K_UP]:    b["heart_y"] -= spd
        if keys[pygame.K_DOWN]:  b["heart_y"] += spd
        b["heart_x"] = max(bx+6,  min(bx+bw-6,  b["heart_x"]))
        b["heart_y"] = max(by+6,  min(by+bh-6,  b["heart_y"]))
        # 弾との当たり判定
        for bullet in b["bullets"]:
            dx = b["heart_x"] - bullet["x"]
            dy = b["heart_y"] - bullet["y"]
            if math.hypot(dx, dy) < bullet["r"] + 6:
                bullet["alive"] = False
                dmg = max(1, b["enemy"]["atk"] - self.player["def"])
                self.player["hp"] = max(0, self.player["hp"] - dmg)
                b["flash"] = 30
                b["dmg_texts"].append((b["heart_x"], b["heart_y"]-20, f"-{dmg}", RED, 50))
                if self.player["hp"] <= 0:
                    b["phase"] = "gameover"
                    b["msg_lines"] = ["力つきた…", "でも…", "あきらめないで。", "（ESCでタイトルへ）"]
                    b["msg_timer"] = 300

    def spawn_bullets(self):
        b = self.battle
        e = b["enemy"]
        pattern = e["attack_pattern"]
        bx = b["box_x"]; by = b["box_y"]
        bw = b["box_w"]; bh = b["box_h"]
        cx = bx + bw // 2; cy = by + bh // 2
        t = b["turn_timer"]

        if pattern == "simple":
            if t % 40 == 5:
                for _ in range(2):
                    x = bx + random.randint(10, bw-10)
                    b["bullets"].append({"x": float(x), "y": float(by), "vx": random.uniform(-0.5, 0.5), "vy": 2.5, "r": 5, "color": GREEN, "alive": True})

        elif pattern == "circle":
            if t % 50 == 0:
                for i in range(8):
                    a = math.radians(i * 45 + t)
                    b["bullets"].append({"x": float(cx), "y": float(cy), "vx": math.cos(a)*2, "vy": math.sin(a)*2, "r": 6, "color": CYAN, "alive": True})

        elif pattern == "wave":
            if t % 20 == 0:
                side = random.choice(["left", "right"])
                x = float(bx) if side == "left" else float(bx+bw)
                vx = 2.5 if side == "left" else -2.5
                for i in range(3):
                    y = by + 20 + i * 30
                    b["bullets"].append({"x": x, "y": float(y), "vx": vx, "vy": random.uniform(-0.5,0.5), "r": 7, "color": ORANGE, "alive": True, "wave_phase": i*1.0})
            for bullet in b["bullets"]:
                if "wave_phase" in bullet:
                    bullet["wave_phase"] += 0.15
                    bullet["vy"] = math.sin(bullet["wave_phase"]) * 2

        elif pattern == "spiral":
            if t % 8 == 0:
                a = math.radians(t * 15)
                b["bullets"].append({"x": float(cx), "y": float(cy), "vx": math.cos(a)*3, "vy": math.sin(a)*3, "r": 6, "color": PURPLE, "alive": True})
            if t % 8 == 4:
                a = math.radians(t * 15 + 180)
                b["bullets"].append({"x": float(cx), "y": float(cy), "vx": math.cos(a)*3, "vy": math.sin(a)*3, "r": 6, "color": PINK, "alive": True})

    def update_bullets(self):
        b = self.battle
        bx = b["box_x"]; by = b["box_y"]
        bw = b["box_w"]; bh = b["box_h"]
        for bullet in b["bullets"]:
            bullet["x"] += bullet["vx"]
            bullet["y"] += bullet["vy"]
            if (bullet["x"] < bx or bullet["x"] > bx+bw or
                bullet["y"] < by or bullet["y"] > by+bh):
                bullet["alive"] = False
        b["bullets"] = [bu for bu in b["bullets"] if bu["alive"]]

    def level_up_check(self):
        p = self.player
        needed = p["lv"] * 20
        if p["exp"] >= needed:
            p["lv"] += 1
            p["max_hp"] += 4
            p["hp"] = p["max_hp"]
            p["atk"] += 2

    def finish_game(self):
        if self.kills == 0:
            self.end_type = "pacifist"
        elif self.spares == 0:
            self.end_type = "genocide"
        else:
            self.end_type = "neutral"
        self.state = "ending"
        self.end_timer = 0

    # ─── エンディング ──────────────────────────────
    def update_ending(self):
        self.end_timer += 1
        if self.end_timer > 300:
            if self.is_just_pressed(pygame.K_z) or self.is_just_pressed(pygame.K_RETURN):
                self.reset()

    # ─── ダイアログ ────────────────────────────────
    def start_dialogue(self, lines, cb=None):
        self.prev_state = self.state
        self.state = "dialogue"
        self.dlg_lines = lines
        self.dlg_page  = 0
        self.dlg_cb    = cb
        self.dlg_char  = 0
        self.dlg_timer = 0
        self.ow_talking = True

    def update_dialogue(self):
        self.dlg_timer += 1
        current = self.dlg_lines[self.dlg_page]
        if self.dlg_char < len(current):
            self.dlg_char += 2
        else:
            if self.is_just_pressed(pygame.K_z) or self.is_just_pressed(pygame.K_RETURN):
                if self.dlg_page < len(self.dlg_lines) - 1:
                    self.dlg_page += 1
                    self.dlg_char = 0
                else:
                    self.state = "overworld"
                    self.ow_talking = False
                    if self.dlg_cb:
                        self.dlg_cb()

    # ─── キー入力ヘルパー ──────────────────────────
    def is_just_pressed(self, key):
        return key in self._just_pressed_keys

    # ─── 描画 ──────────────────────────────────────
    def draw(self):
        screen.fill(BLACK)
        if self.state == "title":
            self.draw_title()
        elif self.state == "overworld":
            self.draw_overworld()
        elif self.state == "dialogue":
            self.draw_overworld()
            self.draw_dialogue_box()
        elif self.state == "battle":
            self.draw_battle()
        elif self.state == "ending":
            self.draw_ending()
        pygame.display.flip()

    # ─── タイトル描画 ─────────────────────────────
    def draw_title(self):
        screen.fill((10, 10, 20))
        # 星
        for i in range(50):
            sx = (i * 137 + 30) % W
            sy = (i * 93  + 50) % H
            bri = 100 + (i * 7) % 155
            pygame.draw.circle(screen, (bri,bri,bri), (sx, sy), 1)

        # タイトル
        pulse = int(math.sin(self.frame * 0.05) * 10)
        draw_text(screen, "SOULTALE", W//2, 140 + pulse, WHITE, FONT_XL, "center")
        draw_text(screen, "〜魂の行方〜", W//2, 210, GRAY, FONT_M, "center")

        # ハート
        draw_heart(screen, W//2, 290, 14, RED)

        # フラッシュ
        alpha = abs(math.sin(self.frame * 0.04)) * 200
        draw_text(screen, "Z / Enter でスタート", W//2, 350, (int(alpha), int(alpha), int(alpha)), FONT_S, "center")
        draw_text(screen, "ESC でタイトルへ戻る", W//2, 380, DKGRAY, FONT_S, "center")

        # 操作説明
        draw_text(screen, "FIGHT ACT ITEM MERCY", W//2, 440, GRAY, FONT_S, "center")

    # ─── オーバーワールド描画 ────────────────────
    def draw_overworld(self):
        room_colors = [(10,10,30),(10,20,10),(10,20,20),(30,10,10),(15,10,30)]
        bg = room_colors[min(self.ow_room, len(room_colors)-1)]
        screen.fill(bg)

        # 床タイル
        tile = 40
        for tx in range(0, W, tile):
            for ty in range(60, H-60, tile):
                col = tuple(min(255, c + 8) for c in bg)
                pygame.draw.rect(screen, col, (tx, ty, tile-1, tile-1))

        # ルーム名
        room_names = ["はじまりの間", "かわべの広場", "クリスタルの洞窟", "えんかいの間", "まじゅつの塔"]
        draw_text(screen, room_names[min(self.ow_room, len(room_names)-1)], W//2, 15, WHITE, FONT_M, "center")

        # ステータス
        p = self.player
        draw_text(screen, f"HP {p['hp']}/{p['max_hp']}  LV{p['lv']}  G{p['gold']}", 10, 15, YELLOW, FONT_S)

        # 右端ドア
        pygame.draw.rect(screen, YELLOW, (W-35, H//2-50, 8, 100))
        draw_text(screen, "→", W-28, H//2-10, YELLOW, FONT_M)

        # NPC（ルーム0）
        if self.ow_room == 0:
            npc_x, npc_y = 520, H//2
            pygame.draw.rect(screen, YELLOW, (npc_x-12, npc_y-20, 24, 40), border_radius=4)
            pygame.draw.circle(screen, YELLOW, (npc_x, npc_y-30), 14)
            draw_text(screen, "!", npc_x, npc_y-55, WHITE, FONT_M, "center")

        # プレイヤー
        px, py = int(self.ow_x), int(self.ow_y)
        bob = int(math.sin(self.frame * 0.15) * 2)
        pygame.draw.rect(screen, LTBLUE, (px-10, py-18+bob, 20, 36), border_radius=5)
        pygame.draw.circle(screen, WHITE, (px, py-28+bob), 12)
        pygame.draw.circle(screen, BLACK, (px-3, py-30+bob), 3)
        pygame.draw.circle(screen, BLACK, (px+3, py-30+bob), 3)

    # ─── ダイアログボックス描画 ──────────────────
    def draw_dialogue_box(self):
        bx, by, bw, bh = 40, H-130, W-80, 110
        pygame.draw.rect(screen, BLACK, (bx, by, bw, bh))
        pygame.draw.rect(screen, WHITE, (bx, by, bw, bh), 3)

        current = self.dlg_lines[self.dlg_page]
        shown   = current[:self.dlg_char]
        # 折り返し表示
        words = []
        line  = ""
        for ch in shown:
            if ch == "\n":
                words.append(line); line = ""
            else:
                test = line + ch
                if FONT_M.size(test)[0] > bw - 30:
                    words.append(line); line = ch
                else:
                    line = test
        if line: words.append(line)
        for i, l in enumerate(words[:3]):
            draw_text(screen, l, bx+15, by+15+i*28, WHITE, FONT_M)

        # ページ表示
        if self.dlg_char >= len(current) and self.dlg_page < len(self.dlg_lines)-1:
            blink = (self.frame // 20) % 2 == 0
            if blink:
                draw_text(screen, "▼", bx+bw-25, by+bh-25, WHITE, FONT_M)
        draw_text(screen, f"{self.dlg_page+1}/{len(self.dlg_lines)}", bx+bw-60, by+5, GRAY, FONT_S)

    # ─── バトル描画 ────────────────────────────────
    def draw_battle(self):
        b    = self.battle
        e    = b["enemy"]
        p    = self.player
        phase = b["phase"]

        screen.fill((20, 20, 20))

        # ─ 敵キャラ ─
        ex, ey = W//2, 130
        if b["enemy_flash"] > 0 and b["enemy_flash"] % 4 < 2:
            ecol = WHITE
        else:
            ecol = e["color"]

        # 敵の図形（種類ごと）
        idx = b["enemy_idx"]
        self.draw_enemy_sprite(idx, ex, ey, ecol)

        # 敵名 HP
        draw_text(screen, e["name"], ex, ey - 70, WHITE, FONT_M, "center")
        hp_ratio = e["hp"] / e["max_hp"]
        bar_w = 140
        pygame.draw.rect(screen, DKGRAY, (ex - bar_w//2, ey-55, bar_w, 10))
        pygame.draw.rect(screen, GREEN,  (ex - bar_w//2, ey-55, int(bar_w * hp_ratio), 10))
        draw_text(screen, f"{e['hp']}/{e['max_hp']}", ex, ey-50, GRAY, FONT_S, "center")

        # ─ フレーバーテキスト（introのみ）─
        if phase == "intro":
            draw_text(screen, e["flavor"][:30], W//2, ey+60, GRAY, FONT_S, "center")

        # ─ 敵台詞 ─
        if phase == "enemy_talk":
            talk = e["battle_talks"][e["talk_idx"]]
            pygame.draw.rect(screen, DKGRAY, (ex-120, ey+45, 240, 36), border_radius=6)
            pygame.draw.rect(screen, WHITE,  (ex-120, ey+45, 240, 36), 2, border_radius=6)
            draw_text(screen, talk, ex, ey+58, WHITE, FONT_S, "center")

        # ─ メッセージ表示 ─
        if phase in ("act_result", "item_result", "fight_result", "spare_result", "end", "gameover"):
            self.draw_msg_box(b["msg_lines"])

        # ─ バトルボックス ─
        bx, by = b["box_x"], b["box_y"]
        bw, bh = b["box_w"], b["box_h"]
        pygame.draw.rect(screen, BLACK, (bx, by, bw, bh))
        col = WHITE if phase != "gameover" else RED
        pygame.draw.rect(screen, col, (bx, by, bw, bh), 3)

        # 弾
        for bullet in b["bullets"]:
            pygame.draw.circle(screen, bullet["color"], (int(bullet["x"]), int(bullet["y"])), bullet["r"])
            # 光彩
            s = pygame.Surface((bullet["r"]*4, bullet["r"]*4), pygame.SRCALPHA)
            pygame.draw.circle(s, (*bullet["color"], 80), (bullet["r"]*2, bullet["r"]*2), bullet["r"]*2)
            screen.blit(s, (int(bullet["x"])-bullet["r"]*2, int(bullet["y"])-bullet["r"]*2))

        # ハート
        if phase == "enemy_turn":
            hx, hy = int(b["heart_x"]), int(b["heart_y"])
            flash_col = WHITE if b["flash"] > 0 and b["flash"] % 4 < 2 else RED
            draw_heart(screen, hx, hy, 7, flash_col)

        # ─ メニュー ─
        if phase == "menu":
            self.draw_menu(b)

        # ─ ACT選択 ─
        elif phase == "act_select":
            self.draw_act_select(b, e)

        # ─ HPバー（下） ─
        self.draw_hud(p, b)

        # ダメージテキスト
        for x, y, txt, col, life in b["dmg_texts"]:
            alpha = min(255, life * 8)
            surf = FONT_M.render(txt, True, col)
            screen.blit(surf, (int(x), int(y)))

    def draw_enemy_sprite(self, idx, cx, cy, color):
        f = self.frame
        bob = int(math.sin(f * 0.08) * 4)
        if idx == 0:  # フロギー
            pygame.draw.ellipse(screen, color, (cx-28, cy-22+bob, 56, 44))
            pygame.draw.circle(screen, WHITE, (cx-10, cy-12+bob), 9)
            pygame.draw.circle(screen, WHITE, (cx+10, cy-12+bob), 9)
            pygame.draw.circle(screen, BLACK, (cx-9,  cy-11+bob), 5)
            pygame.draw.circle(screen, BLACK, (cx+9,  cy-11+bob), 5)
            pygame.draw.arc(screen, BLACK, (cx-10, cy+2+bob, 20, 12), math.pi, 2*math.pi, 2)
        elif idx == 1:  # クリスタルスライム
            points = [(cx, cy-30+bob),(cx+25, cy-10+bob),(cx+18, cy+20+bob),(cx-18, cy+20+bob),(cx-25, cy-10+bob)]
            pygame.draw.polygon(screen, color, points)
            for i, pt in enumerate(points):
                a = math.radians(f*3 + i*72)
                sx = pt[0] + int(math.cos(a)*5)
                sy = pt[1] + int(math.sin(a)*5)
                pygame.draw.circle(screen, WHITE, (sx, sy), 3)
        elif idx == 2:  # フレイムナイト
            # 炎
            for i in range(5):
                a = math.radians(f*8 + i*72)
                fx2 = cx + int(math.cos(a) * (24+random.randint(0,6)))
                fy2 = cy - 10 + int(math.sin(a) * 12)
                pygame.draw.circle(screen, RED, (fx2, fy2+bob), 6)
            pygame.draw.rect(screen, color, (cx-22, cy-30+bob, 44, 56), border_radius=4)
            pygame.draw.rect(screen, (200,120,50), (cx-14, cy-38+bob, 28, 16), border_radius=4)
            pygame.draw.line(screen, BLACK, (cx-8, cy-22+bob), (cx+8, cy-22+bob), 3)
        elif idx == 3:  # ルーンウィッチ
            # ローブ
            pygame.draw.polygon(screen, color, [(cx, cy-38+bob),(cx+22, cy+22+bob),(cx-22, cy+22+bob)])
            # 頭
            pygame.draw.circle(screen, (230,200,180), (cx, cy-40+bob), 16)
            # 帽子
            pygame.draw.polygon(screen, DKGRAY, [(cx, cy-70+bob),(cx+20, cy-50+bob),(cx-20, cy-50+bob)])
            pygame.draw.rect(screen, DKGRAY, (cx-24, cy-54+bob, 48, 8))
            # 魔法陣
            for i in range(6):
                a = math.radians(f*2 + i*60)
                rx = cx + int(math.cos(a)*38)
                ry = cy + int(math.sin(a)*20)
                pygame.draw.circle(screen, PURPLE, (rx, ry+bob), 4)

    def draw_msg_box(self, lines):
        bx, by, bw, bh = 40, 230, W-80, 80
        pygame.draw.rect(screen, BLACK, (bx, by, bw, bh))
        pygame.draw.rect(screen, WHITE, (bx, by, bw, bh), 2)
        for i, l in enumerate(lines[:3]):
            draw_text(screen, l, bx+14, by+12+i*24, WHITE, FONT_S)

    def draw_menu(self, b):
        # メニューボックス
        bx, by = 40, H-60
        pygame.draw.rect(screen, BLACK, (bx-5, by-5, W-70, 52))
        pygame.draw.rect(screen, WHITE, (bx-5, by-5, W-70, 52), 2)
        items = [
            ("FIGHT",  RED),
            ("ACT",    YELLOW),
            ("ITEM",   BLUE),
            ("MERCY",  GREEN),
        ]
        for i, (name, col) in enumerate(items):
            x = bx + i * 140
            if i == b["menu_idx"]:
                pygame.draw.rect(screen, col, (x-4, by-4, 120, 44), border_radius=4)
                draw_text(screen, name, x+10, by+8, BLACK, FONT_L)
            else:
                draw_text(screen, name, x+10, by+8, col, FONT_L)

        # 現在の敵セリフ
        e = b["enemy"]
        talk = e["battle_talks"][e["talk_idx"]]
        draw_text(screen, talk, W//2, H-80, GRAY, FONT_S, "center")

        # スペア可否
        if e["spared"]:
            draw_text(screen, "★ 見逃せる！", W-140, H-80, YELLOW, FONT_S)

    def draw_act_select(self, b, e):
        pygame.draw.rect(screen, BLACK, (60, H-120, W-120, 110))
        pygame.draw.rect(screen, YELLOW, (60, H-120, W-120, 110), 2)
        draw_text(screen, "ACT", 75, H-120, YELLOW, FONT_M)
        acts = e["acts"]
        for i, act in enumerate(acts):
            x = 80 + (i % 2) * 240
            y = H-95 + (i // 2) * 36
            prefix = "❯ " if i == b["act_idx"] else "  "
            col = YELLOW if i == b["act_idx"] else WHITE
            draw_text(screen, prefix + act, x, y, col, FONT_M)

    def draw_hud(self, p, b):
        y = H - 62
        draw_text(screen, p["name"], 50, y-20, WHITE, FONT_S)
        # HPバー
        draw_text(screen, "HP", 50, y, YELLOW, FONT_M)
        bar_full = 200
        hp_ratio = b["hp_anim"] / p["max_hp"]
        col = GREEN if hp_ratio > 0.5 else (YELLOW if hp_ratio > 0.25 else RED)
        pygame.draw.rect(screen, DKGRAY, (80, y+2, bar_full, 16))
        pygame.draw.rect(screen, col,    (80, y+2, int(bar_full * max(0, hp_ratio)), 16))
        pygame.draw.rect(screen, WHITE,  (80, y+2, bar_full, 16), 2)
        draw_text(screen, f"{p['hp']}/{p['max_hp']}", 290, y, WHITE, FONT_M)
        draw_text(screen, f"LV{p['lv']}", 380, y, WHITE, FONT_S)
        draw_text(screen, f"G{p['gold']}", 450, y, YELLOW, FONT_S)

    # ─── エンディング描画 ─────────────────────────
    def draw_ending(self):
        t = self.end_timer
        if self.end_type == "pacifist":
            bg = (5, 5, 20)
            screen.fill(bg)
            # 星
            for i in range(80):
                sx = (i*137+20) % W
                sy = (i*97+40)  % H
                bri = min(255, t*2 + (i*7)%80)
                pygame.draw.circle(screen, (bri,bri,bri), (sx,sy), 1 + (i%3==0))
            alpha = min(255, t * 3)
            draw_text(screen, "PACIFIST ROUTE", W//2, 120, tuple(min(255,c) for c in (alpha,alpha,alpha)), FONT_L, "center")
            draw_text(screen, "誰も傷つけなかった。", W//2, 180, (0, min(255,alpha), 0), FONT_M, "center")
            draw_text(screen, "それが一番の強さかもしれない。", W//2, 220, GRAY, FONT_S, "center")
            draw_heart(screen, W//2, 310, 20, RED)
            if t > 100:
                draw_text(screen, f"スコア  SPARED: {self.spares}  KILLS: {self.kills}", W//2, 380, WHITE, FONT_S, "center")
                draw_text(screen, f"G {self.player['gold']}   EXP {self.player['exp']}", W//2, 410, YELLOW, FONT_S, "center")
            if t > 200:
                blink = (t // 30) % 2 == 0
                if blink:
                    draw_text(screen, "Z / Enter でタイトルへ", W//2, 450, WHITE, FONT_S, "center")

        elif self.end_type == "genocide":
            screen.fill((20, 0, 0))
            alpha = min(255, t * 3)
            draw_text(screen, "GENOCIDE ROUTE", W//2, 120, (min(255,alpha), 0, 0), FONT_L, "center")
            draw_text(screen, "全ての魂を刈り取った。", W//2, 180, (min(255,alpha), 50, 50), FONT_M, "center")
            draw_text(screen, "…これで満足か？", W//2, 220, GRAY, FONT_S, "center")
            if t > 100:
                draw_text(screen, f"KILLS: {self.kills}", W//2, 380, RED, FONT_M, "center")
            if t > 200:
                blink = (t // 30) % 2 == 0
                if blink:
                    draw_text(screen, "Z / Enter でタイトルへ", W//2, 450, GRAY, FONT_S, "center")

        else:  # neutral
            screen.fill((15, 15, 15))
            alpha = min(255, t * 3)
            draw_text(screen, "NEUTRAL ROUTE", W//2, 120, tuple(min(255,c) for c in (alpha,alpha,alpha)), FONT_L, "center")
            draw_text(screen, "旅は終わった。", W//2, 180, WHITE, FONT_M, "center")
            draw_text(screen, "でも…何か別の選択もあったかも。", W//2, 220, GRAY, FONT_S, "center")
            if t > 100:
                draw_text(screen, f"SPARED: {self.spares}  KILLS: {self.kills}", W//2, 380, WHITE, FONT_S, "center")
            if t > 200:
                blink = (t // 30) % 2 == 0
                if blink:
                    draw_text(screen, "Z / Enter でタイトルへ", W//2, 450, WHITE, FONT_S, "center")


# ─── 起動 ────────────────────────────────────────
if __name__ == "__main__":
    game = Game()
    game.run()