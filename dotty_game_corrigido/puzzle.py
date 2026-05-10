import pygame
import random
import math

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_GRAY = (45, 45, 45)
GRAY = (120, 120, 120)
LIGHT_GRAY = (215, 215, 215)
ACCENT = (60, 60, 60)

# ─────────────────────────────────────────────
#  PUZZLES POR FASE
#  Fase 1 → Arranjo Simples  (básico)
#  Fase 2 → Arranjo c/ Repetição (básico)
#  Fase 3 → Arranjo Simples  (avançado)
#  Fase 4 → Misto A + AR    (desafio final)
# ─────────────────────────────────────────────

class PuzzleScreen:
    def __init__(self, screen, font, font_big, font_small, phase=1):
        self.screen = screen
        self.font = font
        self.font_big = font_big
        self.font_small = font_small
        self.phase = phase
        self.input_text = ""
        self.message = ""
        self.message_timer = 0
        self.wrong_attempts = 0
        self.show_hint = False
        self.generate_problem()

    def generate_problem(self):
        if self.phase == 1:
            self._gen_arranjo_simples(n_range=(4, 7), p_range=(2, 3))
        elif self.phase == 2:
            self._gen_arranjo_repeticao(n_range=(2, 4), p_range=(2, 3))
        elif self.phase == 3:
            self._gen_arranjo_simples(n_range=(6, 9), p_range=(3, 4))
        else:
            # Fase final: sorteia entre os dois tipos
            if random.choice([True, False]):
                self._gen_arranjo_simples(n_range=(7, 10), p_range=(3, 5))
            else:
                self._gen_arranjo_repeticao(n_range=(3, 6), p_range=(3, 4))

    def _gen_arranjo_simples(self, n_range, p_range):
        self.kind = "A"
        self.n = random.randint(*n_range)
        self.p = random.randint(p_range[0], min(p_range[1], self.n - 1))
        self.answer = math.factorial(self.n) // math.factorial(self.n - self.p)
        self.title = "ARRANJO SIMPLES"
        self.question = f"A({self.n},{self.p}) = ?"
        self.formula = "A(n,p) = n! / (n-p)!"
        self.context = (
            f"Quantas formas de escolher e ordenar {self.p} itens"
            f" de {self.n} disponiveis?"
        )
        steps = " x ".join(str(self.n - i) for i in range(self.p))
        self.hint = f"{steps} = {self.answer}"

    def _gen_arranjo_repeticao(self, n_range, p_range):
        self.kind = "AR"
        self.n = random.randint(*n_range)
        self.p = random.randint(*p_range)
        self.answer = self.n ** self.p
        self.title = "ARRANJO COM REPETICAO"
        self.question = f"AR({self.n},{self.p}) = ?"
        self.formula = "AR(n,p) = n^p"
        self.context = (
            f"Sequencias de {self.p} elementos com {self.n} opcoes,"
            f" podendo repetir."
        )
        self.hint = f"{self.n}^{self.p} = {self.answer}"

    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
        return None

    def handle_key(self, event):
        if event.key == pygame.K_ESCAPE:
            return "back"

        if event.key == pygame.K_RETURN:
            try:
                answer_typed = int(self.input_text)
            except ValueError:
                self.message = "Digite apenas numeros!"
                self.message_timer = 90
                self.input_text = ""
                return None

            if answer_typed == self.answer:
                return "correct"

            self.wrong_attempts += 1
            if self.wrong_attempts >= 2:
                self.show_hint = True
                self.message = "Errado! Dica liberada abaixo."
            else:
                self.message = "Resposta errada! Tente novamente."
            self.message_timer = 90
            self.input_text = ""
            return None

        if event.key == pygame.K_BACKSPACE:
            self.input_text = self.input_text[:-1]
            return None

        if event.unicode and event.unicode.isdigit():
            if len(self.input_text) < 9:
                self.input_text += event.unicode

        return None

    def draw(self):
        w, h = self.screen.get_size()

        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))

        panel = pygame.Rect(80, 40, w - 160, h - 80)
        pygame.draw.rect(self.screen, LIGHT_GRAY, panel)
        pygame.draw.rect(self.screen, BLACK, panel, 4)

        # Faixa de fase no topo
        phase_bar = pygame.Rect(80, 40, w - 160, 30)
        pygame.draw.rect(self.screen, DARK_GRAY, phase_bar)
        phase_label = self.font_small.render(
            f"FASE {self.phase}  --  PUZZLE DA PORTA", True, WHITE
        )
        self.screen.blit(phase_label, (w // 2 - phase_label.get_width() // 2, 48))

        # Titulo do tipo
        kind_surf = self.font_big.render(self.title, True, BLACK)
        self.screen.blit(kind_surf, (w // 2 - kind_surf.get_width() // 2, 85))

        # Formula
        formula_surf = self.font.render(self.formula, True, DARK_GRAY)
        self.screen.blit(formula_surf, (w // 2 - formula_surf.get_width() // 2, 125))

        pygame.draw.line(self.screen, GRAY, (100, 152), (w - 100, 152), 1)

        # Contextualizacao
        ctx_surf = self.font_small.render(self.context, True, ACCENT)
        self.screen.blit(ctx_surf, (w // 2 - ctx_surf.get_width() // 2, 160))

        # Pergunta
        q_surf = self.font_big.render(self.question, True, BLACK)
        self.screen.blit(q_surf, (w // 2 - q_surf.get_width() // 2, 190))

        # Input
        box = pygame.Rect(w // 2 - 110, 245, 220, 42)
        pygame.draw.rect(self.screen, WHITE, box)
        pygame.draw.rect(self.screen, BLACK, box, 3)
        typed_text = self.input_text if self.input_text else "Digite sua resposta..."
        typed_col = BLACK if self.input_text else GRAY
        typed_surf = self.font.render(typed_text, True, typed_col)
        self.screen.blit(typed_surf, (box.x + 10, box.y + 11))

        # Instrucoes
        instr = self.font_small.render(
            "ENTER confirma  |  BACKSPACE apaga  |  ESC volta", True, DARK_GRAY
        )
        self.screen.blit(instr, (w // 2 - instr.get_width() // 2, 300))

        # Dica (aparece apos 2 erros)
        if self.show_hint:
            hint_bg = pygame.Rect(100, 318, w - 200, 26)
            pygame.draw.rect(self.screen, DARK_GRAY, hint_bg)
            hint_surf = self.font_small.render(f"DICA:  {self.hint}", True, WHITE)
            self.screen.blit(hint_surf, (w // 2 - hint_surf.get_width() // 2, 325))

        # Mensagem de erro
        if self.message_timer > 0:
            msg_surf = self.font.render(self.message, True, BLACK)
            self.screen.blit(msg_surf, (w // 2 - msg_surf.get_width() // 2, 355))
