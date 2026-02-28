"""
TwinBee風シューティングゲーム
操作方法:
  矢印キー / WASD : 移動
  スペース         : ショット（長押し可）
  ESC              : 終了

必要ライブラリ: pip install pygame
"""

import pygame
import random
import math
import sys

# ──────────────────────────────────────────
# 定数
# ──────────────────────────────────────────
WIDTH, HEIGHT = 480, 640
FPS = 60
WHITE   = (255, 255, 255)
BLACK   = (0,   0,   0)
CYAN    = (0,   220, 255)
YELLOW  = (255, 230,  50)
RED     = (255,  60,  60)
ORANGE  = (255, 160,   0)
GREEN   = (80,  220,  80)
PINK    = (255, 100, 200)
BLUE    = (60,  120, 255)
GRAY    = (160, 160, 160)
DKBLUE  = (20,   30,  80)
LTBLUE  = (100, 160, 240)

# ──────────────────────────────────────────
# ユーティリティ描画関数
# ──────────────────────────────────────────
def draw_circle_alpha(surface, color, center, radius, alpha=180):
    s = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
    pygame.draw.circle(s, (*color, alpha), (radius, radius), radius)
    surface.blit(s, (center[0]-radius, center[1]-radius))


def draw_player(surface, x, y):
    """TwinBeeっぽい丸っこい自機を描画"""
    cx, cy = int(x), int(y)
    # エンジン噴射
    for i in range(3):
        bx = cx + random.randint(-4, 4)
        by = cy + 28 + random.randint(0, 8)
        r  = random.randint(3, 7)
        col = random.choice([ORANGE, YELLOW, RED])
        draw_circle_alpha(surface, col, (bx, by), r, 200)
    # 胴体
    pygame.draw.ellipse(surface, CYAN,   (cx-14, cy-18, 28, 36))
    pygame.draw.ellipse(surface, LTBLUE, (cx-10, cy-14, 20, 28))
    # コクピット
    pygame.draw.ellipse(surface, YELLOW, (cx-7,  cy-12, 14, 14))
    pygame.draw.ellipse(surface, WHITE,  (cx-4,  cy-10,  8,  8))
    # 翼
    pygame.draw.polygon(surface, BLUE, [
        (cx-14, cy+2), (cx-26, cy+18), (cx-8,  cy+14)])
    pygame.draw.polygon(surface, BLUE, [
        (cx+14, cy+2), (cx+26, cy+18), (cx+8,  cy+14)])
    pygame.draw.polygon(surface, LTBLUE, [
        (cx-14, cy+2), (cx-22, cy+14), (cx-8,  cy+12)])
    pygame.draw.polygon(surface, LTBLUE, [
        (cx+14, cy+2), (cx+22, cy+14), (cx+8,  cy+12)])
    # アンテナ
    pygame.draw.line(surface, YELLOW, (cx, cy-18), (cx, cy-26), 2)
    pygame.draw.circle(surface, YELLOW, (cx, cy-27), 4)


def draw_enemy_basic(surface, x, y, frame):
    """基本的な丸い敵キャラ（ツインビーの敵っぽく）"""
    cx, cy = int(x), int(y)
    bob = int(math.sin(frame * 0.1) * 3)
    # 胴体
    pygame.draw.circle(surface, RED,   (cx, cy+bob), 18)
    pygame.draw.circle(surface, ORANGE,(cx, cy+bob), 13)
    # 目
    pygame.draw.circle(surface, WHITE, (cx-6, cy-4+bob), 5)
    pygame.draw.circle(surface, WHITE, (cx+6, cy-4+bob), 5)
    pygame.draw.circle(surface, BLACK, (cx-5, cy-3+bob), 3)
    pygame.draw.circle(surface, BLACK, (cx+5, cy-3+bob), 3)
    # 口
    pygame.draw.arc(surface, BLACK, (cx-6, cy+3+bob, 12, 8), math.pi, 2*math.pi, 2)


def draw_enemy_tank(surface, x, y, frame):
    """戦車型敵"""
    cx, cy = int(x), int(y)
    pygame.draw.rect(surface, GRAY,  (cx-20, cy-10, 40, 22), border_radius=4)
    pygame.draw.rect(surface, (200,200,200), (cx-14, cy-16, 28, 14), border_radius=6)
    pygame.draw.rect(surface, BLACK, (cx-3,  cy-22,  6, 10))
    # タイヤ
    for tx in [-16, -6, 4, 14]:
        pygame.draw.circle(surface, BLACK, (cx+tx, cy+14), 5)
        pygame.draw.circle(surface, GRAY,  (cx+tx, cy+14), 3)


def draw_enemy_boss(surface, x, y, frame, hp_ratio):
    """ボス敵"""
    cx, cy = int(x), int(y)
    pulse = int(math.sin(frame * 0.05) * 5)
    r = 42 + pulse
    draw_circle_alpha(surface, PINK, (cx, cy), r+10, 60)
    pygame.draw.circle(surface, (180,0,100), (cx, cy), r)
    pygame.draw.circle(surface, PINK,        (cx, cy), r-8)
    # 触手
    for i in range(6):
        angle = math.radians(i * 60 + frame * 2)
        ex = cx + int(math.cos(angle) * (r+20))
        ey = cy + int(math.sin(angle) * (r+20))
        pygame.draw.line(surface, (180,0,100), (cx, cy), (ex, ey), 4)
        pygame.draw.circle(surface, RED, (ex, ey), 6)
    # 目
    pygame.draw.circle(surface, YELLOW, (cx-14, cy-10), 10)
    pygame.draw.circle(surface, YELLOW, (cx+14, cy-10), 10)
    pygame.draw.circle(surface, RED,    (cx-13, cy-9),   6)
    pygame.draw.circle(surface, RED,    (cx+13, cy-9),   6)
    pygame.draw.circle(surface, BLACK,  (cx-12, cy-8),   3)
    pygame.draw.circle(surface, BLACK,  (cx+12, cy-8),   3)
    # HPバー
    bar_w = 100
    bar_x = cx - bar_w//2
    bar_y = cy + r + 10
    pygame.draw.rect(surface, BLACK, (bar_x-1, bar_y-1, bar_w+2, 10))
    pygame.draw.rect(surface, RED,   (bar_x, bar_y, bar_w, 8))
    pygame.draw.rect(surface, GREEN, (bar_x, bar_y, int(bar_w * hp_ratio), 8))


# ──────────────────────────────────────────
# クラス定義
# ──────────────────────────────────────────
class Bullet:
    def __init__(self, x, y, vy=-12, color=YELLOW, r=4, vx=0, damage=1):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.color = color
        self.r = r
        self.damage = damage
        self.alive = True

    def update(self):
        self.x += self.vx
        self.y += self.vy
        if self.y < -20 or self.y > HEIGHT+20 or self.x < -20 or self.x > WIDTH+20:
            self.alive = False

    def draw(self, surface):
        draw_circle_alpha(surface, self.color, (int(self.x), int(self.y)), self.r+3, 80)
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.r)
        pygame.draw.circle(surface, WHITE,      (int(self.x)-1, int(self.y)-1), max(1, self.r//2))


class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        angle = random.uniform(0, 2*math.pi)
        speed = random.uniform(1, 5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.life = random.randint(15, 35)
        self.max_life = self.life
        self.r = random.randint(2, 6)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= 1

    def draw(self, surface):
        alpha = int(255 * self.life / self.max_life)
        draw_circle_alpha(surface, self.color, (int(self.x), int(self.y)), self.r, alpha)


class Star:
    def __init__(self, y=None):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT) if y is None else y
        self.speed = random.uniform(0.5, 3.0)
        self.r = random.randint(1, 2)
        self.brightness = random.randint(100, 255)

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.x = random.randint(0, WIDTH)
            self.y = 0
            self.speed = random.uniform(0.5, 3.0)

    def draw(self, surface):
        c = self.brightness
        pygame.draw.circle(surface, (c, c, c), (int(self.x), int(self.y)), self.r)


class Enemy:
    KIND_BASIC = 0
    KIND_TANK  = 1
    KIND_BOSS  = 2

    def __init__(self, kind, x, y, wave):
        self.kind = kind
        self.x, self.y = float(x), float(y)
        self.frame = 0
        self.alive = True
        self.shoot_timer = random.randint(30, 120)
        self.move_timer = 0

        if kind == self.KIND_BASIC:
            self.hp = 1 + wave // 3
            self.score = 100
            self.vx = random.uniform(-0.8, 0.8)
            self.vy = random.uniform(0.8, 1.8)
            self.radius = 18
        elif kind == self.KIND_TANK:
            self.hp = 3 + wave // 2
            self.score = 300
            self.vx = random.uniform(-0.3, 0.3)
            self.vy = random.uniform(0.5, 1.0)
            self.radius = 22
        elif kind == self.KIND_BOSS:
            self.hp = 50 + wave * 20
            self.max_hp = self.hp
            self.score = 5000
            self.vx = 0.8
            self.vy = 0.2
            self.radius = 46
            self.phase = 0

    def update(self, player_x, player_y, bullets):
        self.frame += 1
        self.move_timer += 1

        if self.kind == self.KIND_BOSS:
            # ボスの動き：左右往復 + 少しずつ下へ
            self.x += self.vx
            if self.x < 80 or self.x > WIDTH-80:
                self.vx *= -1
            if self.y < HEIGHT * 0.25:
                self.y += self.vy
            # フェーズ変化
            hp_ratio = self.hp / self.max_hp
            self.phase = 0 if hp_ratio > 0.6 else (1 if hp_ratio > 0.3 else 2)
        else:
            self.x += self.vx
            self.y += self.vy
            # 画面端で折り返し
            if self.x < 20 or self.x > WIDTH-20:
                self.vx *= -1

        # 画面外（下）で消える
        if self.y > HEIGHT + 60:
            self.alive = False

        # 射撃
        self.shoot_timer -= 1
        new_bullets = []
        if self.shoot_timer <= 0:
            if self.kind == self.KIND_BASIC:
                new_bullets.append(Bullet(self.x, self.y+18, vy=3.5, color=ORANGE, r=5, damage=1))
                self.shoot_timer = random.randint(60, 120)
            elif self.kind == self.KIND_TANK:
                # 3方向弾
                for angle in [-0.3, 0, 0.3]:
                    vx = math.sin(angle) * 4
                    vy = math.cos(angle) * 3.5
                    new_bullets.append(Bullet(self.x, self.y+14, vy=vy, color=RED, r=5, vx=vx, damage=1))
                self.shoot_timer = random.randint(80, 160)
            elif self.kind == self.KIND_BOSS:
                # フェーズに応じて弾数増加
                count = 6 + self.phase * 4
                for i in range(count):
                    angle = math.radians(360 / count * i + self.frame)
                    vx = math.cos(angle) * 3.5
                    vy = math.sin(angle) * 3.5
                    new_bullets.append(Bullet(self.x, self.y, vy=vy, color=PINK, r=6, vx=vx, damage=2))
                interval = max(20, 60 - self.phase * 15)
                self.shoot_timer = interval
        return new_bullets

    def draw(self, surface):
        if self.kind == self.KIND_BASIC:
            draw_enemy_basic(surface, self.x, self.y, self.frame)
        elif self.kind == self.KIND_TANK:
            draw_enemy_tank(surface, self.x, self.y, self.frame)
        elif self.kind == self.KIND_BOSS:
            draw_enemy_boss(surface, self.x, self.y, self.frame, self.hp / self.max_hp)


class Player:
    def __init__(self):
        self.x = WIDTH / 2
        self.y = HEIGHT - 100
        self.speed = 4.5
        self.hp = 3
        self.max_hp = 3
        self.invincible = 0   # 無敵フレーム数
        self.shoot_cooldown = 0
        self.radius = 14
        self.power = 1        # ショットレベル

    def update(self, keys):
        dx = dy = 0
        if keys[pygame.K_LEFT]  or keys[pygame.K_a]: dx -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx += 1
        if keys[pygame.K_UP]    or keys[pygame.K_w]: dy -= 1
        if keys[pygame.K_DOWN]  or keys[pygame.K_s]: dy += 1
        if dx and dy:
            dx *= 0.707
            dy *= 0.707
        self.x = max(20, min(WIDTH-20,  self.x + dx * self.speed))
        self.y = max(20, min(HEIGHT-20, self.y + dy * self.speed))

        if self.invincible > 0:
            self.invincible -= 1
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def shoot(self):
        if self.shoot_cooldown > 0:
            return []
        bullets = []
        if self.power == 1:
            bullets.append(Bullet(self.x, self.y-20, vy=-12, color=YELLOW, r=5))
        elif self.power == 2:
            bullets.append(Bullet(self.x-8,  self.y-16, vy=-12, color=YELLOW, r=5))
            bullets.append(Bullet(self.x+8,  self.y-16, vy=-12, color=YELLOW, r=5))
        else:  # power >= 3
            bullets.append(Bullet(self.x,    self.y-20, vy=-13, color=CYAN, r=6))
            bullets.append(Bullet(self.x-12, self.y-14, vy=-12, color=YELLOW, r=5))
            bullets.append(Bullet(self.x+12, self.y-14, vy=-12, color=YELLOW, r=5))
        self.shoot_cooldown = max(4, 8 - self.power)
        return bullets

    def draw(self, surface, frame):
        if self.invincible > 0 and frame % 6 < 3:
            return  # 点滅
        draw_player(surface, self.x, self.y)

    def take_damage(self):
        if self.invincible > 0:
            return False
        self.hp -= 1
        self.invincible = 90
        return True

    def draw_hud(self, surface, font, score, wave):
        # HP
        for i in range(self.max_hp):
            col = CYAN if i < self.hp else (60, 60, 80)
            pygame.draw.circle(surface, col, (20 + i*28, HEIGHT-22), 10)
            pygame.draw.circle(surface, WHITE, (20 + i*28, HEIGHT-22), 10, 2)
        # スコア
        score_surf = font.render(f"SCORE: {score:07d}", True, WHITE)
        surface.blit(score_surf, (10, 10))
        # ウェーブ
        wave_surf = font.render(f"WAVE {wave}", True, YELLOW)
        surface.blit(wave_surf, (WIDTH-100, 10))
        # パワー
        pow_surf = font.render(f"PWR:{self.power}", True, CYAN)
        surface.blit(pow_surf, (WIDTH//2-25, 10))


class PowerUp:
    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.vy = 1.5
        self.alive = True
        self.radius = 12
        self.frame = 0

    def update(self):
        self.y += self.vy
        self.frame += 1
        if self.y > HEIGHT + 20:
            self.alive = False

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        pulse = int(math.sin(self.frame * 0.15) * 3)
        draw_circle_alpha(surface, GREEN, (cx, cy), 18+pulse, 100)
        pygame.draw.circle(surface, GREEN,  (cx, cy), 13)
        pygame.draw.circle(surface, WHITE,  (cx, cy), 9)
        font_s = pygame.font.SysFont("Arial", 12, bold=True)
        t = font_s.render("P", True, GREEN)
        surface.blit(t, (cx-4, cy-6))


# ──────────────────────────────────────────
# メインゲームクラス
# ──────────────────────────────────────────
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("TwinBee Shooter")
        self.clock = pygame.time.Clock()
        self.font       = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_big   = pygame.font.SysFont("Arial", 48, bold=True)
        self.font_med   = pygame.font.SysFont("Arial", 28, bold=True)
        self.reset()

    def reset(self):
        self.player        = Player()
        self.player_bullets= []
        self.enemy_bullets = []
        self.enemies       = []
        self.particles     = []
        self.powerups      = []
        self.stars         = [Star() for _ in range(80)]
        self.score         = 0
        self.frame         = 0
        self.wave          = 1
        self.wave_timer    = 0
        self.wave_clear    = False
        self.boss_wave     = False
        self.boss_spawned  = False
        self.state         = "playing"  # playing / gameover / clear
        self.spawn_wave(self.wave)

    def spawn_wave(self, wave):
        self.enemies.clear()
        self.enemy_bullets.clear()
        self.wave_clear  = False
        self.boss_wave   = (wave % 5 == 0)
        self.boss_spawned = False
        if self.boss_wave:
            self.enemies.append(Enemy(Enemy.KIND_BOSS, WIDTH//2, -60, wave))
            self.boss_spawned = True
        else:
            count_basic = 4 + wave * 2
            count_tank  = wave // 2
            for i in range(count_basic):
                x = random.randint(40, WIDTH-40)
                y = random.randint(-300, -40)
                self.enemies.append(Enemy(Enemy.KIND_BASIC, x, y, wave))
            for i in range(count_tank):
                x = random.randint(60, WIDTH-60)
                y = random.randint(-200, -40)
                self.enemies.append(Enemy(Enemy.KIND_TANK, x, y, wave))

    def explode(self, x, y, color, count=12):
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def dist(self, ax, ay, bx, by):
        return math.hypot(ax-bx, ay-by)

    def update(self):
        self.frame += 1
        keys = pygame.key.get_pressed()

        # 星スクロール
        for s in self.stars:
            s.update()

        if self.state != "playing":
            return

        # 自機更新
        self.player.update(keys)
        if keys[pygame.K_SPACE]:
            self.player_bullets.extend(self.player.shoot())

        # 弾更新
        for b in self.player_bullets:  b.update()
        for b in self.enemy_bullets:   b.update()
        self.player_bullets = [b for b in self.player_bullets if b.alive]
        self.enemy_bullets  = [b for b in self.enemy_bullets  if b.alive]

        # 敵更新 & 敵弾生成
        new_enemy_bullets = []
        for e in self.enemies:
            nb = e.update(self.player.x, self.player.y, self.enemy_bullets)
            new_enemy_bullets.extend(nb)
        self.enemy_bullets.extend(new_enemy_bullets)

        # パワーアップ更新
        for p in self.powerups: p.update()
        self.powerups = [p for p in self.powerups if p.alive]

        # パーティクル更新
        for p in self.particles: p.update()
        self.particles = [p for p in self.particles if p.life > 0]

        # 自弾 × 敵 当たり判定
        for b in self.player_bullets:
            for e in self.enemies:
                if not e.alive: continue
                if self.dist(b.x, b.y, e.x, e.y) < e.radius + b.r:
                    b.alive = False
                    e.hp -= b.damage
                    self.explode(b.x, b.y, YELLOW, 6)
                    if e.hp <= 0:
                        e.alive = False
                        self.score += e.score
                        self.explode(e.x, e.y, ORANGE, 20)
                        # ランダムでパワーアップ出現
                        if random.random() < 0.25:
                            self.powerups.append(PowerUp(e.x, e.y))

        # 敵弾 × 自機
        for b in self.enemy_bullets:
            if self.dist(b.x, b.y, self.player.x, self.player.y) < self.player.radius + b.r:
                b.alive = False
                if self.player.take_damage():
                    self.explode(self.player.x, self.player.y, CYAN, 15)
                    if self.player.hp <= 0:
                        self.state = "gameover"

        # 敵 × 自機 体当たり
        for e in self.enemies:
            if not e.alive: continue
            if self.dist(e.x, e.y, self.player.x, self.player.y) < e.radius + self.player.radius:
                if self.player.take_damage():
                    self.explode(self.player.x, self.player.y, CYAN, 15)
                    if self.player.hp <= 0:
                        self.state = "gameover"

        # パワーアップ × 自機
        for p in self.powerups:
            if self.dist(p.x, p.y, self.player.x, self.player.y) < p.radius + self.player.radius:
                p.alive = False
                self.player.power = min(self.player.power + 1, 3)
                self.explode(p.x, p.y, GREEN, 10)

        # 生きている敵を整理
        self.enemies = [e for e in self.enemies if e.alive]

        # ウェーブクリア判定
        if not self.enemies and not self.wave_clear:
            self.wave_clear = True
            self.wave_timer = 120  # 2秒後に次のウェーブ

        if self.wave_clear:
            self.wave_timer -= 1
            if self.wave_timer <= 0:
                self.wave += 1
                if self.wave > 10:
                    self.state = "clear"
                else:
                    self.spawn_wave(self.wave)

    def draw(self):
        self.screen.fill(DKBLUE)

        # 星
        for s in self.stars:
            s.draw(self.screen)

        if self.state == "playing":
            # パーティクル
            for p in self.particles:
                p.draw(self.screen)
            # パワーアップ
            for p in self.powerups:
                p.draw(self.screen)
            # 敵
            for e in self.enemies:
                e.draw(self.screen)
            # 弾
            for b in self.player_bullets:
                b.draw(self.screen)
            for b in self.enemy_bullets:
                b.draw(self.screen)
            # 自機
            self.player.draw(self.screen, self.frame)
            # HUD
            self.player.draw_hud(self.screen, self.font, self.score, self.wave)

            # ウェーブクリアメッセージ
            if self.wave_clear and self.wave_timer > 60:
                txt = self.font_med.render("WAVE CLEAR!", True, YELLOW)
                self.screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 20))

        elif self.state == "gameover":
            for p in self.particles:
                p.draw(self.screen)
            txt = self.font_big.render("GAME OVER", True, RED)
            self.screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 60))
            s_txt = self.font_med.render(f"SCORE: {self.score:07d}", True, WHITE)
            self.screen.blit(s_txt, (WIDTH//2 - s_txt.get_width()//2, HEIGHT//2))
            r_txt = self.font.render("Press R to Retry / ESC to Quit", True, GRAY)
            self.screen.blit(r_txt, (WIDTH//2 - r_txt.get_width()//2, HEIGHT//2 + 60))

        elif self.state == "clear":
            txt = self.font_big.render("ALL CLEAR!", True, YELLOW)
            self.screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 60))
            s_txt = self.font_med.render(f"SCORE: {self.score:07d}", True, WHITE)
            self.screen.blit(s_txt, (WIDTH//2 - s_txt.get_width()//2, HEIGHT//2))
            r_txt = self.font.render("Press R to Retry / ESC to Quit", True, GRAY)
            self.screen.blit(r_txt, (WIDTH//2 - r_txt.get_width()//2, HEIGHT//2 + 60))

        pygame.display.flip()

    def run(self):
        # タイトル画面
        showing_title = True
        while showing_title:
            self.screen.fill(DKBLUE)
            for s in self.stars:
                s.update()
                s.draw(self.screen)
            t1 = self.font_big.render("TWINBEE", True, CYAN)
            t2 = self.font_big.render("SHOOTER", True, YELLOW)
            t3 = self.font_med.render("Press SPACE to Start", True, WHITE)
            t4 = self.font.render("Arrow / WASD: Move   SPACE: Shot", True, GRAY)
            self.screen.blit(t1, (WIDTH//2 - t1.get_width()//2, 180))
            self.screen.blit(t2, (WIDTH//2 - t2.get_width()//2, 240))
            self.screen.blit(t3, (WIDTH//2 - t3.get_width()//2, 360))
            self.screen.blit(t4, (WIDTH//2 - t4.get_width()//2, 420))
            pygame.display.flip()
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        showing_title = False
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()

        # メインループ
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    if event.key == pygame.K_r and self.state in ("gameover", "clear"):
                        self.reset()

            self.update()
            self.draw()
            self.clock.tick(FPS)


if __name__ == "__main__":
    Game().run()