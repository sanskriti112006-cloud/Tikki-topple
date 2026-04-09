import pygame
import random

from settings import *
from src.token import Token
from src.player import Player
from src.board import Board
from src.ai import SimpleAI
from src.ui import UI
from src.screens import Screens
from src.powerups import PowerManager
from src.animations import FloatingText, Particle


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock  = pygame.time.Clock()

        self.ui           = UI()
        self.screens      = Screens(self.ui)
        self.board        = Board()
        self.ai           = SimpleAI()
        self.power_manager = PowerManager()

        self.state   = "menu"
        self.running = True

        self.players  = []
        self.tokens   = []
        self.stack    = []

        self.current_player_index = 0
        self.turn_count = 1
        self.logs       = []
        self.floating_texts: list[FloatingText] = []
        self.particles:      list[Particle]     = []
        self.winner = None
        self.buttons = []

        self.rules_text = [
            "Move the top 1, 2, or 3 tokens forward by 1 step on the track.",
            "Reorder the top 2 or 3 tokens and place them back on top.",
            "Only one action is allowed per turn.",
            "All tokens begin together in one central sacred stack.",
            "Goal: maximise your score — the further ahead, the better.",
            "Each player starts with one random power-up ability.",
            "Game ends after 28 turns or when all tokens reach the end.",
        ]

    # ── Setup ────────────────────────────────────────────────────────
    def setup_game(self, num_players=2, ai_mode=False):
        self.players.clear()
        self.tokens.clear()
        self.stack.clear()
        self.logs.clear()
        self.floating_texts.clear()
        self.particles.clear()
        self.turn_count = 1
        self.current_player_index = 0
        self.winner = None

        for i in range(num_players):
            is_ai = ai_mode and (i == num_players - 1)
            player = Player(i, PLAYER_NAMES[i], PLAYER_COLORS[i], is_ai=is_ai)
            self.players.append(player)

        token_counter = 1
        for p in self.players:
            for _ in range(TOKENS_PER_PLAYER):
                token = Token(token_counter, p.player_id, p.color)
                p.add_token(token)
                self.tokens.append(token)
                self.stack.append(token)
                token_counter += 1

        random.shuffle(self.stack)

        for p in self.players:
            self.power_manager.assign_random_power(p.player_id)

        self.log("Game started — good luck!")
        self.state = "playing"
        self._build_buttons()

    @property
    def current_player(self):
        return self.players[self.current_player_index]

    # ── Button layout ────────────────────────────────────────────────
    def _build_buttons(self):
        # Row of 5 action buttons, centred inside the bottom bar
        btn_w  = 128
        btn_h  = 46
        gap    = 10
        row_total = 5 * btn_w + 4 * gap
        row_x  = PLAY_X + (PLAY_W - row_total) // 2
        row_y  = HEIGHT - BOTTOM_BAR_H + 8

        labels = [
            ("Move  +1",     ACCENT),
            ("Move  +2",     ACCENT),
            ("Move  +3",     ACCENT),
            ("Reorder  ×2",  BLUE),
            ("Reorder  ×3",  GREEN),
        ]

        self.buttons = []
        for i, (text, color) in enumerate(labels):
            rect = pygame.Rect(row_x + i * (btn_w + gap), row_y, btn_w, btn_h)
            self.buttons.append({"text": text, "rect": rect, "color": color})

        # Power button — sits right-aligned in the bottom bar
        pw_rect = pygame.Rect(PLAY_X + PLAY_W - 148, HEIGHT - BOTTOM_BAR_H + 26, 136, 46)
        self.buttons.append({"text": "⚡  Use Power", "rect": pw_rect, "color": ORANGE})

    # ── Helpers ──────────────────────────────────────────────────────
    def can_use_power(self):
        return self.power_manager.get_power(self.current_player.player_id) is not None

    def log(self, msg):
        self.logs.append(msg)

    def _spawn_particles(self, x, y, color, n=12):
        for _ in range(n):
            self.particles.append(Particle(x, y, color))

    def _add_float(self, text, x, y, color):
        self.floating_texts.append(FloatingText(text, x, y, color))

    # ── Turn logic ───────────────────────────────────────────────────
    def next_turn(self):
        if self.turn_count >= MAX_TURNS or self.board.is_finished(self.tokens):
            self.end_game()
            return

        self.current_player_index = (self.current_player_index + 1) % len(self.players)
        self.turn_count += 1
        self.log(f"{self.current_player.name}'s turn.")

    def move_top_tokens(self, count, steps=1):
        if len(self.stack) < count:
            self.log("Not enough tokens in stack.")
            return

        moving = self.stack[:count]
        for token in moving:
            token.move_forward(steps, TRACK_LENGTH)
            self._add_float(f"+{steps}", STACK_X + random.randint(-20, 20),
                            STACK_Y - 80, ACCENT_2)
            self._spawn_particles(STACK_X, STACK_Y, token.color, n=8)

        names = ", ".join([f"P{t.owner_id+1}" for t in moving])
        self.log(f"{self.current_player.name} moved top {count}: {names}")
        self.next_turn()

    def reorder_top_tokens(self, count):
        if len(self.stack) < count:
            self.log("Not enough tokens to reorder.")
            return

        top  = self.stack[:count]
        rest = self.stack[count:]
        best = sorted(top, key=lambda t: (t.owner_id != self.current_player.player_id, t.position))
        self.stack = best + rest

        self._add_float("Reordered!", STACK_X, STACK_Y - 80, ACCENT)
        self.log(f"{self.current_player.name} reordered top {count}.")
        self.next_turn()

    def use_power(self):
        power = self.power_manager.get_power(self.current_player.player_id)
        if not power:
            self.log("No power available.")
            return

        if power == "double_step":
            self.log(f"{self.current_player.name} used DOUBLE STEP!")
            self.move_top_tokens(1, steps=2)

        elif power == "shield":
            self.log(f"{self.current_player.name} used SHIELD (+2 score)!")
            self.current_player.score += 2
            self._add_float("+2 Shield!", STACK_X, STACK_Y - 80, PURPLE)
            self.power_manager.consume_power(self.current_player.player_id)
            self.next_turn()

        elif power == "shuffle_top":
            self.log(f"{self.current_player.name} used SHUFFLE TOP!")
            top  = self.stack[:3]
            rest = self.stack[3:]
            random.shuffle(top)
            self.stack = top + rest
            self._add_float("Shuffled!", STACK_X, STACK_Y - 80, ORANGE)
            self.power_manager.consume_power(self.current_player.player_id)
            self.next_turn()

        if power == "double_step":
            self.power_manager.consume_power(self.current_player.player_id)

    def end_game(self):
        ranked = self.board.calculate_scores(self.players, self.tokens)
        self.winner = ranked[0]
        self.log(f"Game Over!  Winner: {self.winner.name}")
        self.state = "game_over"

    # ── AI ───────────────────────────────────────────────────────────
    def handle_ai_turn(self):
        pygame.time.delay(480)
        action = self.ai.choose_action(self)
        if not action:
            self.next_turn()
            return
        action_type, value = action
        if action_type == "move":
            self.move_top_tokens(value)
        elif action_type == "reorder":
            self.reorder_top_tokens(value)
        elif action_type == "power":
            self.use_power()

    # ── Input ────────────────────────────────────────────────────────
    def handle_click(self, pos):
        if self.current_player.is_ai:
            return

        for btn in self.buttons:
            if btn["rect"].collidepoint(pos):
                t = btn["text"]
                if "Move  +1"    in t: self.move_top_tokens(1)
                elif "Move  +2"  in t: self.move_top_tokens(2)
                elif "Move  +3"  in t: self.move_top_tokens(3)
                elif "×2"        in t: self.reorder_top_tokens(2)
                elif "×3"        in t: self.reorder_top_tokens(3)
                elif "Power"     in t: self.use_power()

    # ── Update ───────────────────────────────────────────────────────
    def update(self):
        self.ui.tick()

        for ft in self.floating_texts[:]:
            ft.update()
            if not ft.alive():
                self.floating_texts.remove(ft)

        for p in self.particles[:]:
            p.update()
            if not p.alive():
                self.particles.remove(p)

        if self.state == "playing" and self.current_player.is_ai:
            self.handle_ai_turn()

    # ── Draw ─────────────────────────────────────────────────────────
    def _draw_floating(self):
        for ft in self.floating_texts:
            ft.draw(self.screen, self.ui.font)
        for p in self.particles:
            p.draw(self.screen)

    def draw_game(self):
        self.ui.draw_background(self.screen)
        self.ui.draw_top_bar(self.screen, self.turn_count, self.current_player.name, MAX_TURNS)
        self.ui.draw_player_panel(self.screen, self.players, self.current_player.player_id)
        self.ui.draw_log(self.screen, self.logs)
        self.ui.draw_track(self.screen, self.tokens)
        self.ui.draw_stack(self.screen, self.stack)
        self.ui.draw_bottom_panel(self.screen, self.power_manager.get_power(self.current_player.player_id))
        self.ui.draw_buttons(self.screen, self.buttons)
        self._draw_floating()

    # ── Main loop ────────────────────────────────────────────────────
    def run(self):
        while self.running:
            self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False

                    if self.state == "menu":
                        if   event.key == pygame.K_2: self.setup_game(2, ai_mode=False)
                        elif event.key == pygame.K_3: self.setup_game(3, ai_mode=False)
                        elif event.key == pygame.K_4: self.setup_game(4, ai_mode=False)
                        elif event.key == pygame.K_a: self.setup_game(2, ai_mode=True)
                        elif event.key == pygame.K_h: self.state = "rules"

                    elif self.state == "rules":
                        if event.key == pygame.K_BACKSPACE:
                            self.state = "menu"

                    elif self.state == "game_over":
                        if event.key == pygame.K_r:
                            self.state = "menu"

                if event.type == pygame.MOUSEBUTTONDOWN and self.state == "playing":
                    self.handle_click(event.pos)

            self.update()

            if self.state == "menu":
                self.screens.draw_menu(self.screen)
            elif self.state == "rules":
                self.screens.draw_rules(self.screen, self.rules_text)
            elif self.state == "playing":
                self.draw_game()
            elif self.state == "game_over":
                self.draw_game()
                self.ui.draw_overlay_message(
                    self.screen,
                    f"🏆  {self.winner.name}  Wins!",
                    "Press  R  to return to menu"
                )

            pygame.display.flip()

        pygame.quit()