import pygame
import sys
import math
import random
from sprites import draw_hero, draw_villain, draw_bullet, draw_background, draw_ground, draw_door, draw_coin
from puzzle import PuzzleScreen

pygame.init()

WIDTH, HEIGHT = 800, 480
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)
DARK_GRAY = (80, 80, 80)
LIGHT_GRAY = (200, 200, 200)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Codename: Dotty")
clock = pygame.time.Clock()

FONT       = pygame.font.SysFont("Courier", 18, bold=True)
FONT_BIG   = pygame.font.SysFont("Courier", 32, bold=True)
FONT_SMALL = pygame.font.SysFont("Courier", 13, bold=True)

GROUND_Y   = HEIGHT - 80

# ── Configuração de fases ────────────────────────────────────────────────────
#  Cada fase define: comprimento do mundo, inimigos e qual puzzle será exibido.
PHASE_CONFIG = {
    1: {
        "world_width": 3000,
        "villain_xs": [600, 1000, 1400, 1800, 2200],
        "puzzle_label": "ARRANJO SIMPLES",
        "description": [
            "FASE 1 - ARRANJO SIMPLES",
            "",
            "A(n,p) = n! / (n-p)!",
            "",
            "Arranjo simples conta quantas formas",
            "podemos escolher e ORDENAR p elementos",
            "de um conjunto de n elementos distintos.",
            "",
            "A ORDEM IMPORTA e nao ha repeticao.",
        ],
    },
    2: {
        "world_width": 3500,
        "villain_xs": [600, 950, 1300, 1700, 2100, 2500],
        "puzzle_label": "ARRANJO COM REPETICAO",
        "description": [
            "FASE 2 - ARRANJO COM REPETICAO",
            "",
            "AR(n,p) = n^p",
            "",
            "Arranjo COM repeticao conta quantas",
            "sequencias de p posicoes podemos formar",
            "usando n elementos, podendo usar o",
            "mesmo elemento mais de uma vez.",
            "",
            "A ORDEM IMPORTA e ha repeticao.",
        ],
    },
    3: {
        "world_width": 4000,
        "villain_xs": [500, 850, 1200, 1600, 2000, 2400, 2800, 3200],
        "puzzle_label": "ARRANJO SIMPLES (AVANCADO)",
        "description": [
            "FASE 3 - ARRANJO SIMPLES AVANCADO",
            "",
            "A(n,p) = n! / (n-p)!",
            "",
            "Lembre: A(n,p) = n x (n-1) x ... (p termos)",
            "",
            "Esta fase usa valores maiores de n e p.",
            "Expanda o fatorial e cancele os termos!",
        ],
    },
    4: {
        "world_width": 4500,
        "villain_xs": [500, 800, 1100, 1450, 1800, 2150, 2550, 2950, 3350, 3750],
        "puzzle_label": "DESAFIO FINAL",
        "description": [
            "FASE FINAL - DESAFIO DOS ARRANJOS",
            "",
            "Voce pode receber qualquer tipo!",
            "",
            "A(n,p)  = n! / (n-p)!   [sem repeticao]",
            "AR(n,p) = n^p            [com repeticao]",
            "",
            "Identifique o tipo, aplique a formula",
            "e derrote o ultimo guardiao!",
        ],
    },
}

TOTAL_PHASES = 4


# ── Entidades ────────────────────────────────────────────────────────────────

class Hero:
    def __init__(self, world_width):
        self.world_width = world_width
        self.x = 80
        self.y = GROUND_Y - 48
        self.vx = 0
        self.vy = 0
        self.on_ground = True
        self.facing = 1
        self.frame = 0
        self.frame_timer = 0
        self.state = "idle"
        self.hp = 3
        self.max_hp = 3
        self.hurt_timer = 0
        self.shoot_timer = 0
        self.dead = False
        self.w = 32
        self.h = 48

    def update(self, keys, bullets, camera_x):
        if self.dead:
            return

        if self.hurt_timer > 0:
            self.hurt_timer -= 1

        moving = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = 4
            self.facing = 1
            moving = True
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -4
            self.facing = -1
            moving = True
        else:
            self.vx = 0

        if (keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
            self.vy = -14
            self.on_ground = False

        self.vy += 0.6
        self.x += self.vx
        self.y += self.vy

        if self.x < 0:
            self.x = 0
        if self.x > self.world_width - self.w:
            self.x = self.world_width - self.w

        if self.y >= GROUND_Y - self.h:
            self.y = GROUND_Y - self.h
            self.vy = 0
            self.on_ground = True

        if self.shoot_timer > 0:
            self.shoot_timer -= 1

        if keys[pygame.K_SPACE]:
            if self.shoot_timer == 0:
                bx = self.x + (self.w if self.facing == 1 else 0)
                by = self.y + 20
                bullets.append(Bullet(bx, by, self.facing * 10, 0, "hero"))
                self.shoot_timer = 18
                self.state = "shoot"

        if self.state != "shoot":
            if not self.on_ground:
                self.state = "jump"
            elif moving:
                self.state = "walk"
            else:
                self.state = "idle"
        else:
            if self.shoot_timer == 0:
                self.state = "idle"

        self.frame_timer += 1
        speeds = {"idle": 20, "walk": 8, "jump": 15, "shoot": 10, "hurt": 10}
        spd = speeds.get(self.state, 15)
        if self.frame_timer >= spd:
            self.frame_timer = 0
            self.frame = (self.frame + 1) % 4

    def take_damage(self):
        if self.hurt_timer == 0:
            self.hp -= 1
            self.hurt_timer = 60
            if self.hp <= 0:
                self.dead = True

    def draw(self, surface, camera_x):
        sx = self.x - camera_x
        sy = self.y
        blink = self.hurt_timer > 0 and (self.hurt_timer // 5) % 2 == 0
        if not blink:
            draw_hero(surface, int(sx), int(sy), self.facing, self.state, self.frame)


class Villain:
    def __init__(self, x):
        self.x = x
        self.y = GROUND_Y - 56
        self.vx = -1.2
        self.facing = -1
        self.frame = 0
        self.frame_timer = 0
        self.hp = 2
        self.alive = True
        self.w = 36
        self.h = 56
        self.shoot_timer = random.randint(60, 120)
        self.start_x = x
        self.range = 180

    def update(self, bullets, hero_x=None):
        if not self.alive:
            return
        self.x += self.vx
        if abs(self.x - self.start_x) > self.range:
            self.vx *= -1
            self.facing *= -1

        # Linha de visão: só atira se o herói estiver na direção que o inimigo
        # está olhando e dentro de 350px
        can_see_hero = False
        if hero_x is not None:
            diff = hero_x - self.x
            sight_range = 350
            if abs(diff) <= sight_range:
                # facing 1 = olhando direita, -1 = olhando esquerda
                if self.facing == 1 and diff > 0:
                    can_see_hero = True
                elif self.facing == -1 and diff < 0:
                    can_see_hero = True

        self.shoot_timer -= 1
        if self.shoot_timer <= 0 and can_see_hero:
            bx = self.x + (self.w if self.facing == 1 else 0)
            by = self.y + 28
            bullets.append(Bullet(bx, by, self.facing * 5, 0, "villain"))
            self.shoot_timer = random.randint(90, 160)
        elif self.shoot_timer <= 0:
            self.shoot_timer = random.randint(20, 40)  # checa de novo logo

        self.frame_timer += 1
        if self.frame_timer >= 10:
            self.frame_timer = 0
            self.frame = (self.frame + 1) % 6

    def take_damage(self):
        self.hp -= 1
        if self.hp <= 0:
            self.alive = False

    def draw(self, surface, camera_x):
        if not self.alive:
            return
        sx = self.x - camera_x
        draw_villain(surface, int(sx), int(self.y), self.facing, "walk", self.frame)


class Bullet:
    def __init__(self, x, y, vx, vy, owner):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.owner = owner
        self.alive = True
        self.w = 8
        self.h = 4

    def update(self, world_width):
        self.x += self.vx
        self.y += self.vy
        if self.x < 0 or self.x > world_width or self.y < 0 or self.y > HEIGHT:
            self.alive = False

    def draw(self, surface, camera_x):
        sx = self.x - camera_x
        draw_bullet(surface, int(sx), int(self.y))


class Door:
    def __init__(self, x):
        self.x = x
        self.y = GROUND_Y - 80
        self.w = 48
        self.h = 80
        self.locked = True

    def draw(self, surface, camera_x):
        sx = self.x - camera_x
        draw_door(surface, int(sx), int(self.y), self.locked)


# ── Tela de instrução da fase ────────────────────────────────────────────────

class PhaseIntroScreen:
    def __init__(self, screen, font, font_big, font_small, phase):
        self.screen = screen
        self.font = font
        self.font_big = font_big
        self.font_small = font_small
        self.phase = phase
        self.timer = 0

    def update(self):
        self.timer += 1

    def handle_key(self, event):
        if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
            return "start"
        return None

    def draw(self):
        w, h = self.screen.get_size()
        cfg = PHASE_CONFIG[self.phase]

        self.screen.fill(BLACK)

        # Titulo
        title_surf = self.font_big.render(f"--- FASE {self.phase} ---", True, WHITE)
        self.screen.blit(title_surf, (w // 2 - title_surf.get_width() // 2, 40))

        # Linhas de descricao
        lines = cfg["description"]
        for i, line in enumerate(lines):
            col = LIGHT_GRAY if i == 0 else (200, 200, 200)
            surf = self.font.render(line, True, col)
            self.screen.blit(surf, (w // 2 - surf.get_width() // 2, 100 + i * 28))

        # Instrucao para continuar (pisca)
        if (self.timer // 30) % 2 == 0:
            cont = self.font_small.render("[ ENTER ou ESPACO para comecar ]", True, GRAY)
            self.screen.blit(cont, (w // 2 - cont.get_width() // 2, h - 50))


# ── Tela de vitória final ────────────────────────────────────────────────────

class FinalWinScreen:
    def __init__(self, screen, font, font_big, font_small):
        self.screen = screen
        self.font = font
        self.font_big = font_big
        self.font_small = font_small
        self.timer = 0

    def update(self):
        self.timer += 1

    def draw(self):
        w, h = self.screen.get_size()
        self.screen.fill(BLACK)

        lines_top = [
            "== MISSAO CONCLUIDA! ==",
            "",
            "Agente Dotty venceu todos os guardioes!",
            "",
        ]
        lines_content = [
            "[ RESUMO DO CONTEUDO ]",
            "",
            "ARRANJO SIMPLES:   A(n,p) = n! / (n-p)!",
            "  A ordem importa. Sem repeticao.",
            "  Ex: A(5,2) = 5x4 = 20",
            "",
            "ARRANJO COM REPETICAO:   AR(n,p) = n^p",
            "  A ordem importa. Com repeticao.",
            "  Ex: AR(3,2) = 3^2 = 9",
        ]

        y = 30
        for i, line in enumerate(lines_top):
            col = WHITE if i == 0 else LIGHT_GRAY
            fnt = self.font_big if i == 0 else self.font
            surf = fnt.render(line, True, col)
            self.screen.blit(surf, (w // 2 - surf.get_width() // 2, y))
            y += 44 if i == 0 else 24

        for line in lines_content:
            col = (220, 220, 220) if line.startswith("[") else LIGHT_GRAY
            surf = self.font.render(line, True, col)
            self.screen.blit(surf, (w // 2 - surf.get_width() // 2, y))
            y += 22

        if (self.timer // 30) % 2 == 0:
            cont = self.font_small.render("[R] Jogar novamente   [ESC] Sair", True, GRAY)
            self.screen.blit(cont, (w // 2 - cont.get_width() // 2, h - 30))


# ── Game principal ───────────────────────────────────────────────────────────

class Game:
    def __init__(self):
        self.current_phase = 1
        self.reset_phase()

    def reset_phase(self):
        cfg = PHASE_CONFIG[self.current_phase]
        self.world_width = cfg["world_width"]

        self.hero = Hero(self.world_width)
        self.bullets = []
        self.camera_x = 0
        self.villains = [Villain(x) for x in cfg["villain_xs"]]
        self.door = Door(self.world_width - 200)
        self.coins = [(x, GROUND_Y - 30) for x in range(300, self.world_width - 300, 200)]
        self.collected_coins = set()

        # Estado: intro → playing → puzzle → phase_clear → (próxima fase ou final_win)
        self.state = "intro"
        self.puzzle_screen = None
        self.intro_screen = PhaseIntroScreen(screen, FONT, FONT_BIG, FONT_SMALL, self.current_phase)
        self.final_win_screen = None

        # Tela de fase concluída (animação breve)
        self.phase_clear_timer = 0
        self._jump_pressed = False

    def full_reset(self):
        self.current_phase = 1
        self.reset_phase()

    # ── colisões ────────────────────────────────────────────────
    def handle_collisions(self):
        h = self.hero
        hero_rect = pygame.Rect(h.x + 4, h.y + 4, h.w - 8, h.h - 8)

        for b in self.bullets:
            if not b.alive:
                continue
            br = pygame.Rect(b.x, b.y, b.w, b.h)
            if b.owner == "hero":
                for v in self.villains:
                    if not v.alive:
                        continue
                    vr = pygame.Rect(v.x, v.y, v.w, v.h)
                    if br.colliderect(vr):
                        v.take_damage()
                        b.alive = False
            elif b.owner == "villain":
                if br.colliderect(hero_rect):
                    h.take_damage()
                    b.alive = False

        for v in self.villains:
            if not v.alive:
                continue
            vr = pygame.Rect(v.x + 4, v.y + 4, v.w - 8, v.h - 8)
            if hero_rect.colliderect(vr) and h.hurt_timer == 0:
                h.take_damage()

        for i, (cx, cy) in enumerate(self.coins):
            if i in self.collected_coins:
                continue
            cr = pygame.Rect(cx - 8, cy - 8, 16, 16)
            if hero_rect.colliderect(cr):
                self.collected_coins.add(i)

        dr = pygame.Rect(self.door.x, self.door.y, self.door.w, self.door.h)
        if hero_rect.colliderect(dr) and self.door.locked:
            self.state = "puzzle"
            self.puzzle_screen = PuzzleScreen(
                screen, FONT, FONT_BIG, FONT_SMALL, phase=self.current_phase
            )

    # ── update ──────────────────────────────────────────────────
    def update(self):
        if self.state == "intro":
            self.intro_screen.update()

        elif self.state == "playing":
            keys = pygame.key.get_pressed()
            self.hero.update(keys, self.bullets, self.camera_x)
            self._jump_pressed = False

            for v in self.villains:
                v.update(self.bullets, hero_x=self.hero.x)

            for b in self.bullets:
                b.update(self.world_width)
            self.bullets = [b for b in self.bullets if b.alive]

            self.handle_collisions()

            target_x = self.hero.x - WIDTH // 3
            self.camera_x += (target_x - self.camera_x) * 0.1
            self.camera_x = max(0, min(self.camera_x, self.world_width - WIDTH))

            if self.hero.dead:
                self.state = "gameover"

        elif self.state == "puzzle":
            self.puzzle_screen.update()

        elif self.state == "phase_clear":
            self.phase_clear_timer += 1
            if self.phase_clear_timer > 180:  # 3 segundos
                self.current_phase += 1
                if self.current_phase > TOTAL_PHASES:
                    self.state = "final_win"
                    self.final_win_screen = FinalWinScreen(screen, FONT, FONT_BIG, FONT_SMALL)
                else:
                    self.reset_phase()

        elif self.state == "final_win":
            self.final_win_screen.update()

    # ── draw ────────────────────────────────────────────────────
    def draw(self):
        screen.fill(WHITE)

        if self.state == "intro":
            self.intro_screen.draw()

        elif self.state in ("playing", "gameover", "puzzle"):
            draw_background(screen, int(self.camera_x), WIDTH, HEIGHT, GROUND_Y)
            draw_ground(screen, int(self.camera_x), WIDTH, HEIGHT, GROUND_Y, self.world_width)

            for i, (cx, cy) in enumerate(self.coins):
                if i not in self.collected_coins:
                    sx = cx - self.camera_x
                    if -20 < sx < WIDTH + 20:
                        draw_coin(screen, int(sx), int(cy))

            for v in self.villains:
                sx = v.x - self.camera_x
                if -100 < sx < WIDTH + 100:
                    v.draw(screen, self.camera_x)

            for b in self.bullets:
                sx = b.x - self.camera_x
                if -20 < sx < WIDTH + 20:
                    b.draw(screen, self.camera_x)

            self.hero.draw(screen, self.camera_x)
            self.door.draw(screen, self.camera_x)
            self._draw_hud()

            if self.state == "gameover":
                self._draw_gameover()
            elif self.state == "puzzle":
                self.puzzle_screen.draw()

        elif self.state == "phase_clear":
            self._draw_phase_clear()

        elif self.state == "final_win":
            self.final_win_screen.draw()

        pygame.display.flip()

    def _draw_hud(self):
        # Vida
        for i in range(self.hero.max_hp):
            col = BLACK if i < self.hero.hp else LIGHT_GRAY
            pygame.draw.rect(screen, col, (12 + i * 24, 12, 18, 18))
            pygame.draw.rect(screen, BLACK, (12 + i * 24, 12, 18, 18), 2)
        label = FONT_SMALL.render("VIDA", True, BLACK)
        screen.blit(label, (12, 32))

        # Fase atual
        phase_surf = FONT_SMALL.render(f"FASE {self.current_phase}/{TOTAL_PHASES}", True, BLACK)
        screen.blit(phase_surf, (WIDTH // 2 - phase_surf.get_width() // 2, 12))

        # Inimigos e moedas
        enemies_left = sum(1 for v in self.villains if v.alive)
        et = FONT_SMALL.render(f"INIMIGOS: {enemies_left}", True, BLACK)
        screen.blit(et, (WIDTH - et.get_width() - 12, 12))

        coins_collected = len(self.collected_coins)
        ct = FONT_SMALL.render(f"MOEDAS: {coins_collected}/{len(self.coins)}", True, BLACK)
        screen.blit(ct, (WIDTH - ct.get_width() - 12, 28))

        hint = FONT_SMALL.render("< > ou WASD mover  |  SPACE atirar", True, DARK_GRAY)
        screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 20))

    def _draw_gameover(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))
        t1 = FONT_BIG.render("GAME OVER", True, WHITE)
        t2 = FONT.render("[R] Reiniciar fase   [ESC] Sair", True, LIGHT_GRAY)
        screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, HEIGHT // 2 - 40))
        screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, HEIGHT // 2 + 20))

    def _draw_phase_clear(self):
        screen.fill(BLACK)
        lines = [
            f"FASE {self.current_phase} CONCLUIDA!",
            "",
            "Porta desbloqueada.",
            "",
        ]
        next_phase = self.current_phase + 1
        if next_phase <= TOTAL_PHASES:
            lines.append(f"Preparando FASE {next_phase}...")
        else:
            lines.append("Preparando o desafio final...")

        for i, line in enumerate(lines):
            col = WHITE if i == 0 else LIGHT_GRAY
            fnt = FONT_BIG if i == 0 else FONT
            surf = fnt.render(line, True, col)
            screen.blit(surf, (WIDTH // 2 - surf.get_width() // 2, 140 + i * 44))

    # ── loop principal ──────────────────────────────────────────
    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

                    # Intro da fase
                    if self.state == "intro":
                        result = self.intro_screen.handle_key(event)
                        if result == "start":
                            self.state = "playing"

                    # Playing: espaço pula (KEYDOWN para não ficar segurando)
                    elif self.state == "playing":
                        if event.key == pygame.K_SPACE:
                            self._jump_pressed = True

                    # Puzzle
                    elif self.state == "puzzle":
                        result = self.puzzle_screen.handle_key(event)
                        if result == "correct":
                            self.door.locked = False
                            self.state = "phase_clear"
                            self.phase_clear_timer = 0
                        elif result == "back":
                            self.state = "playing"

                    # Game Over → reiniciar fase
                    elif self.state == "gameover":
                        if event.key == pygame.K_r:
                            self.reset_phase()

                    # Vitória final → reiniciar tudo
                    elif self.state == "final_win":
                        if event.key == pygame.K_r:
                            self.full_reset()

            self.update()
            self.draw()
            clock.tick(FPS)


if __name__ == "__main__":
    game = Game()
    game.run()
