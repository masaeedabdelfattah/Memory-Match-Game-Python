import os
import random
import sys
import time
import tkinter as tk
from tkinter import messagebox

import pygame
from PIL import Image, ImageDraw, ImageFilter, ImageTk


# ============================================================
# CONFIGURATION
# ============================================================

BG, PANEL, MUTED = "#0f1f2a", "#1e2a3b", "#94a3b8"

HERE = os.path.dirname(os.path.abspath(__file__))
ANIMAL_DIR = os.path.join(HERE, "animals")
SOUND_DIR = os.path.join(HERE, "sounds")
MUSIC_PATH = os.path.join(SOUND_DIR, "background.mp3")
SOUND_NAMES = ("flip", "match", "wrong", "victory", "lose", "click")

LEVELS = {
    "easy": {"pairs": 4, "rows": 2, "gap": 18, "max_h": 300, "recall": 0.55},
    "hard": {"pairs": 8, "rows": 4, "gap": 12, "max_h": 230, "recall": 0.88},
}
COLS = 4
MIN_IMAGES = max(level["pairs"] for level in LEVELS.values())

# Button colors: (normal, hover)
INDIGO = ("#6366f1", "#818cf8")
PINK = ("#ec4899", "#f472b6")
GREEN = ("#22c55e", "#4ade80")
RED = ("#ef4444", "#f87171")
DARK_RED = ("#dc2626", "#ef4444")
GRAY = ("#334155", "#475569")
CYAN = ("#0891b2", "#06b6d4")
PURPLE = ("#9333ea", "#a855f7")

# Card colors: (top, bottom, border)
PALETTES = [
    ((255, 224, 238), (255, 160, 200), (236, 72, 153)),
    ((209, 238, 255), (130, 196, 255), (59, 130, 246)),
    ((220, 252, 231), (130, 232, 168), (34, 197, 94)),
    ((255, 246, 187), (255, 218, 90), (245, 158, 11)),
    ((238, 228, 255), (190, 160, 255), (139, 92, 246)),
    ((255, 230, 208), (255, 178, 132), (249, 115, 22)),
    ((204, 251, 241), (94, 226, 205), (20, 184, 166)),
    ((255, 218, 218), (255, 150, 150), (239, 68, 68)),
]


# ============================================================
# ASSETS
# ============================================================

def load_stickers():
    """Load every valid PNG in the animals folder; skip damaged files."""
    stickers = {}
    if os.path.isdir(ANIMAL_DIR):
        for filename in sorted(os.listdir(ANIMAL_DIR)):
            name, ext = os.path.splitext(filename)
            if ext.lower() != ".png":
                continue
            try:
                with Image.open(os.path.join(ANIMAL_DIR, filename)) as image:
                    stickers[name] = image.convert("RGBA")
            except (OSError, ValueError, SyntaxError):
                print("Cannot load image:", filename)
    return stickers


class AudioManager:
    """Sound effects and music. The game still runs without audio."""

    def __init__(self):
        self.sound_on = True
        self.music_on = True
        self.sounds = {}
        try:
            pygame.mixer.init()
        except pygame.error:
            print("No audio device, running without sound")
            return

        for name in SOUND_NAMES:
            path = os.path.join(SOUND_DIR, name + ".wav")
            if os.path.exists(path):
                try:
                    self.sounds[name] = pygame.mixer.Sound(path)
                except pygame.error:
                    print("Cannot load sound:", name)

    def play(self, name):
        if self.sound_on and name in self.sounds:
            self.sounds[name].play()

    def start_music(self):
        if pygame.mixer.get_init() and os.path.exists(MUSIC_PATH):
            try:
                pygame.mixer.music.load(MUSIC_PATH)
                pygame.mixer.music.set_volume(0.25)
                pygame.mixer.music.play(-1)
            except pygame.error:
                print("Cannot play background music")

    def toggle_sound(self):
        self.sound_on = not self.sound_on

    def toggle_music(self):
        self.music_on = not self.music_on
        if self.music_on:
            self.start_music()
        elif pygame.mixer.get_init():
            pygame.mixer.music.stop()

    def close(self):
        pygame.mixer.quit()


# ============================================================
# CARD ARTWORK
# ============================================================

def vertical_gradient(width, height, top, bottom):
    image = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(image)
    for y in range(height):
        color = tuple(int(a + (b - a) * y / height) for a, b in zip(top, bottom))
        draw.line([(0, y), (width, y)], fill=color + (255,))
    return image


def rounded_mask(size, box, radius):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius, fill=255)
    return mask


def circle(draw, x, y, radius, fill):
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=fill)


def sparkle(draw, x, y, r, alpha=230):
    s = r * 0.28
    draw.polygon(
        [(x, y - r), (x + s, y - s), (x + r, y), (x + s, y + s),
         (x, y + r), (x - s, y + s), (x - r, y), (x - s, y - s)],
        fill=(255, 255, 255, alpha),
    )


def make_face(sticker, name, w, h, palette=0):
    k = 4  # draw 4x larger, then shrink for smooth edges
    W, H = w * k, h * k
    top, bottom, border = PALETTES[palette % len(PALETTES)]
    radius, inset = int(0.12 * W), int(0.045 * W)
    inner_box = (inset, inset, W - 1 - inset, H - 1 - inset)

    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle((0, 0, W - 1, H - 1), radius, fill=border + (255,))

    decor = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    deco = ImageDraw.Draw(decor)
    rnd = random.Random(sum(map(ord, name)))
    for _ in range(8):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        circle(deco, x, y, rnd.uniform(0.04, 0.11) * W, (255, 255, 255, 60))
    circle(deco, W / 2, H / 2, int(0.40 * W), (255, 255, 255, 80))
    sparkle(deco, 0.17 * W, 0.12 * H, 0.07 * W)
    sparkle(deco, 0.85 * W, 0.88 * H, 0.06 * W)
    sparkle(deco, 0.86 * W, 0.15 * H, 0.04 * W, 190)

    inner = Image.alpha_composite(vertical_gradient(W, H, top, bottom), decor)
    card.paste(inner, (0, 0), rounded_mask((W, H), inner_box, radius - inset // 2))
    draw.rounded_rectangle(
        inner_box, radius - inset // 2,
        outline=(255, 255, 255, 230), width=k,
    )

    scale = min(0.82 * W / sticker.width, 0.76 * H / sticker.height)
    art = sticker.resize(
        (max(2, int(sticker.width * scale)), max(2, int(sticker.height * scale))),
        Image.LANCZOS,
    )
    x, y = (W - art.width) // 2, (H - art.height) // 2
    shadow = art.getchannel("A").filter(ImageFilter.GaussianBlur(k * 3))
    card.paste(
        Image.new("RGBA", art.size, (60, 30, 80, 255)),
        (x + k, y + k * 4),
        shadow.point(lambda v: int(v * 0.35)),
    )
    card.alpha_composite(art, (x, y))
    return card.resize((w, h), Image.LANCZOS)


def make_back(w, h):
    k = 4
    W, H = w * k, h * k
    radius, inset = int(0.12 * W), int(0.07 * W)
    outer_box = (0, 0, W - 1, H - 1)

    dots = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dot_draw = ImageDraw.Draw(dots)
    step = W // 5
    for row, y in enumerate(range(0, H + step, step)):
        for x in range(-step, W + step, step):
            circle(dot_draw, x + (step // 2 if row % 2 else 0), y,
                   9 * k // 2, (255, 255, 255, 70))

    art = Image.alpha_composite(
        vertical_gradient(W, H, (255, 126, 190), (124, 77, 255)), dots
    )
    draw = ImageDraw.Draw(art)
    draw.rounded_rectangle(
        (inset, inset, W - 1 - inset, H - 1 - inset), radius - inset // 2,
        outline=(255, 236, 250, 255), width=k,
    )

    cx, cy = W / 2, H / 2
    circle(draw, cx, cy, 0.27 * W + 8, (255, 214, 240, 255))
    circle(draw, cx, cy, 0.27 * W, (255, 255, 255, 245))

    paw = (236, 72, 153, 255)
    draw.ellipse((cx - 0.13 * W, cy, cx + 0.13 * W, cy + 0.15 * H), fill=paw)
    for dx, dy, r in ((-0.15, -0.035, 0.045), (-0.055, -0.095, 0.048),
                      (0.055, -0.095, 0.048), (0.15, -0.035, 0.045)):
        circle(draw, cx + dx * W, cy + dy * H, r * W, paw)

    sparkle(draw, 0.2 * W, 0.17 * H, 0.06 * W)
    sparkle(draw, 0.8 * W, 0.84 * H, 0.06 * W)

    back = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    back.paste(art, (0, 0), rounded_mask((W, H), outer_box, radius))
    ImageDraw.Draw(back).rounded_rectangle(
        outer_box, radius, outline=(255, 255, 255, 240), width=int(0.03 * W)
    )
    return back.resize((w, h), Image.LANCZOS)


# ============================================================
# ROUNDED BUTTON
# ============================================================

class RoundBtn(tk.Canvas):

    def __init__(self, master, text, command, w, h, colors, size):
        super().__init__(master, width=w, height=h, bg=master["bg"],
                        highlightthickness=0, cursor="hand2")
        self.command = command
        color, hover = colors

        r = h // 2
        x1, y1, x2, y2 = 2, 2, w - 2, h - 2
        points = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        shape = self.create_polygon(points, smooth=True, fill=color, outline="")
        self.label = self.create_text(
            w // 2, h // 2, text=text, fill="white",
            font=("Segoe UI", size, "bold"),
        )

        self.bind("<Enter>", lambda e: self.itemconfig(shape, fill=hover))
        self.bind("<Leave>", lambda e: self.itemconfig(shape, fill=color))
        self.bind("<ButtonRelease-1>", self.on_release)

    def set_text(self, text):
        self.itemconfig(self.label, text=text)

    def on_release(self, event):
        # Run only if the mouse is released inside the button
        if 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height():
            self.command()


# ============================================================
# AI AGENT
# ============================================================

class ComputerAgent:
    """Rule-based player with an imperfect memory."""

    def __init__(self, recall):
        self.recall = recall
        self.memory = {}

    def remember(self, i, card_id):
        if random.random() < self.recall:
            self.memory[i] = card_id

    def choose(self, available, first_id=None):
        known = [i for i in available if i in self.memory]
        ids = [self.memory[i] for i in known]
        for i in known:
            card_id = self.memory[i]
            if card_id == first_id or (first_id is None and ids.count(card_id) > 1):
                return i
        unknown = [i for i in available if i not in self.memory]
        return random.choice(unknown or available)


# ============================================================
# APPLICATION
# ============================================================

class App(tk.Tk):

    def __init__(self, stickers):
        super().__init__()
        self.stickers = stickers
        self.audio = AudioManager()
        self.session = 0
        self.frame = None

        self.title("Memory Match")
        self.configure(bg=BG)
        self.minsize(800, 600)
        self.geometry(
            f"{self.winfo_screenwidth() - 60}x{self.winfo_screenheight() - 120}+30+30"
        )
        try:
            self.state("zoomed")
        except tk.TclError:
            try:
                self.attributes("-zoomed", True)
            except tk.TclError:
                pass

        self.bind("<F11>", lambda e: self.attributes(
            "-fullscreen", not self.attributes("-fullscreen")))
        self.bind("<Escape>", lambda e: self.attributes("-fullscreen", False))
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.update()
        self.audio.start_music()
        self.show_menu()

    # ---------------- Helpers ----------------

    def px(self, n):
        return max(1, int(n * self.scale))

    def font(self, size, bold=True):
        return ("Segoe UI", max(8, int(size * self.scale)),
                "bold" if bold else "normal")

    def button(self, parent, text, command, colors=INDIGO, w=340, h=66, size=16):
        def action():
            self.audio.play("click")
            command()

        return RoundBtn(parent, text, action, self.px(w), self.px(h),
                        colors, max(9, int(size * self.scale)))

    def label(self, parent, text, size, color="white", bold=True, bg=BG):
        return tk.Label(parent, text=text, bg=bg, fg=color,
                        font=self.font(size, bold))

    def clear(self):
        """Remove the current screen and cancel its pending actions."""
        self.session += 1
        if self.frame is not None:
            self.frame.destroy()

        self.update_idletasks()
        self.W = max(800, self.winfo_width())
        self.H = max(600, self.winfo_height())
        self.scale = max(0.55, min(self.W / 880, self.H / 790, 1.8))

        self.frame = tk.Frame(self, bg=BG)
        self.frame.pack(fill="both", expand=True)

    def later(self, ms, callback):
        session = self.session
        self.after(ms, lambda: callback() if session == self.session else None)

    # ---------------- Menus ----------------

    def show_fan(self):
        canvas = tk.Canvas(self.frame, width=self.px(520), height=self.px(250),
                           bg=BG, highlightthickness=0)
        canvas.pack(pady=(self.px(40), 0))
        canvas.photos = []  # keep references so images stay visible

        picks = random.sample(list(self.stickers), 3)
        layout = ((14, 150, 140, 0), (-14, 370, 140, 1), (0, 260, 120, 3))
        for name, (angle, x, y, palette) in zip(picks, layout):
            image = make_face(self.stickers[name], name,
                              self.px(130), self.px(165), palette)
            photo = ImageTk.PhotoImage(
                image.rotate(angle, expand=True, resample=Image.BICUBIC))
            canvas.photos.append(photo)
            canvas.create_image(self.px(x), self.px(y), image=photo)

    def show_screen(self, title, size, subtitle, choices, footer):
        """Build a menu screen. Choices are (text, command, colors)."""
        self.clear()
        self.show_fan()
        self.label(self.frame, title, size).pack(pady=(self.px(10), 0))
        self.label(self.frame, subtitle, 14, MUTED, False).pack(
            pady=(0, self.px(32)))

        for text, command, colors in choices:
            self.button(self.frame, text, command, colors).pack(pady=self.px(9))

        text, command = footer
        self.button(self.frame, text, command, GRAY, 200, 50, 13).pack(
            pady=(self.px(22), 0))

    def show_menu(self):
        self.show_screen(
            "MEMORY MATCH", 44, "Train your memory  •  Find all the pairs",
            [("Single Player", lambda: self.show_levels("single"), INDIGO),
             ("Player vs Computer", lambda: self.show_levels("vs"), PINK)],
            ("Quit", self.on_close),
        )

    def show_levels(self, mode):
        self.show_screen(
            "Choose Level", 38,
            "Single Player" if mode == "single" else "Player vs Computer",
            [("Easy   •   8 Cards", lambda: self.start_game(mode, "easy"), GREEN),
             ("Hard   •   16 Cards", lambda: self.start_game(mode, "hard"), RED)],
            ("Back", self.show_menu),
        )

    # ---------------- Game setup ----------------

    def start_game(self, mode, level):
        self.clear()
        self.mode, self.level = mode, level
        settings = LEVELS[level]
        self.pairs = settings["pairs"]

        self.open = []
        self.flipping = 0
        self.resolving = self.finished = False
        self.moves = self.matched_pairs = self.elapsed = 0
        self.start_time = None
        self.turn = "human"
        self.scores = {"human": 0, "cpu": 0}
        self.agent = ComputerAgent(settings["recall"])

        hud = self.build_hud()
        bar = self.build_toolbar()
        self.build_board(settings, hud, bar)
        self.update_hud()

        if mode == "single":
            self.tick()

    def build_hud(self):
        hud = tk.Frame(self.frame, bg=PANEL)
        hud.pack(side="top", fill="x", padx=self.px(24), pady=(self.px(14), 0))

        self.hud_labels = []
        for _ in range(3):
            label = self.label(hud, "", 15, bg=PANEL)
            label.pack(side="left", expand=True, fill="x", pady=self.px(10))
            self.hud_labels.append(label)
        return hud

    def build_toolbar(self):
        bar = tk.Frame(self.frame, bg=BG)
        bar.pack(side="bottom", pady=self.px(12))

        def add(text, command, colors):
            button = self.button(bar, text, command, colors, 120, 46, 11)
            button.pack(side="left", padx=self.px(5))
            return button

        def toggle(button, name):
            getattr(self.audio, f"toggle_{name}")()
            is_on = getattr(self.audio, f"{name}_on")
            button.set_text(f"{name.title()} {'ON' if is_on else 'OFF'}")

        add("Exit", self.on_close, DARK_RED)
        add("Restart", lambda: self.start_game(self.mode, self.level), INDIGO)
        for name, colors in (("sound", CYAN), ("music", PURPLE)):
            state = "ON" if getattr(self.audio, f"{name}_on") else "OFF"
            button = add(f"{name.title()} {state}", lambda: None, colors)
            button.command = lambda b=button, n=name: toggle(b, n)
        return bar

    def build_board(self, settings, hud, bar):
        rows, gap = settings["rows"], self.px(settings["gap"])
        self.update_idletasks()

        used = hud.winfo_reqheight() + bar.winfo_reqheight() + self.px(92)
        height = (self.H - used - (rows - 1) * gap) // rows
        max_width = (self.W - self.px(40) - (COLS - 1) * gap) // COLS
        max_height = min(self.px(settings["max_h"]), max_width * 190 // 150)
        self.card_h = max(76, min(height, max_height))
        self.card_w = self.card_h * 150 // 190

        names = random.sample(list(self.stickers), self.pairs)
        self.images = {
            name: make_face(self.stickers[name], name,
                            self.card_w, self.card_h, i)
            for i, name in enumerate(names)
        }
        self.images[None] = make_back(self.card_w, self.card_h)
        self.photos = {}

        width = self.W - self.px(40)
        self.board = tk.Canvas(
            self.frame, width=width,
            height=rows * self.card_h + (rows - 1) * gap + self.px(30),
            bg=BG, highlightthickness=0,
        )
        self.board.pack(side="top", pady=(self.px(14), 0))

        total = COLS * self.card_w + (COLS - 1) * gap
        x0 = (width - total) // 2 + self.card_w // 2
        y0 = self.px(15) + self.card_h // 2

        deck = names * 2
        random.shuffle(deck)

        self.cards = []
        for i, name in enumerate(deck):
            item = self.board.create_image(
                x0 + (i % COLS) * (self.card_w + gap),
                y0 + (i // COLS) * (self.card_h + gap),
                image=self.photo(None),
            )
            self.board.tag_bind(item, "<Button-1>", lambda e, i=i: self.click(i))
            self.board.tag_bind(
                item, "<Enter>", lambda e: self.board.config(cursor="hand2"))
            self.board.tag_bind(
                item, "<Leave>", lambda e: self.board.config(cursor=""))
            self.cards.append({"id": name, "item": item, "state": "down"})

    # ---------------- Drawing ----------------

    def photo(self, name, factor=1.0):
        """Return a cached card image; name=None means the card back."""
        width = max(2, int(self.card_w * factor))
        if (name, width) not in self.photos:
            image = self.images[name]
            if width != self.card_w:
                image = image.resize((width, self.card_h), Image.LANCZOS)
            self.photos[name, width] = ImageTk.PhotoImage(image)
        return self.photos[name, width]

    def flip(self, i, face_up, done=None):
        card = self.cards[i]
        widths = (0.8, 0.55, 0.3, 0.1, 0.1, 0.3, 0.55, 0.8, 1.0)

        def step(k=0):
            if k == len(widths):
                if done:
                    done()
                return
            shows_face = face_up if k >= 4 else not face_up
            name = card["id"] if shows_face else None
            self.board.itemconfig(card["item"], image=self.photo(name, widths[k]))
            self.later(16, lambda: step(k + 1))

        step()

    def update_hud(self):
        left, center, right = self.hud_labels
        if self.mode == "single":
            left.config(text=f"Moves   {self.moves}")
            center.config(text=f"Time   {self.clock()}", fg="#facc15")
            right.config(text=f"Pairs   {self.matched_pairs}/{self.pairs}")
        else:
            human = self.turn == "human"
            left.config(text=f"You   {self.scores['human']}")
            center.config(
                text="Your turn" if human else "Computer's turn...",
                fg="#4ade80" if human else "#fbbf24",
            )
            right.config(text=f"Computer   {self.scores['cpu']}")

    def clock(self):
        return f"{self.elapsed // 60:02d}:{self.elapsed % 60:02d}"

    def tick(self):
        if self.finished:
            return
        if self.start_time is not None:
            self.elapsed = int(time.time() - self.start_time)
            self.update_hud()
        self.later(300, self.tick)

    # ---------------- Gameplay ----------------

    def click(self, i):
        """Ignore invalid clicks, then open the card."""
        if (self.finished or self.resolving or self.turn != "human"
                or len(self.open) >= 2 or self.cards[i]["state"] != "down"):
            return
        self.pick(i)

    def pick(self, i):
        card = self.cards[i]
        card["state"] = "up"
        self.open.append(i)
        self.audio.play("flip")
        self.agent.remember(i, card["id"])

        if self.mode == "single" and self.start_time is None:
            self.start_time = time.time()

        self.flipping += 1

        def finished_flipping():
            self.flipping -= 1
            self.try_eval()

        self.flip(i, True, finished_flipping)

    def try_eval(self):
        if len(self.open) == 2 and self.flipping == 0 and not self.resolving:
            self.resolving = True
            self.evaluate()

    def evaluate(self):
        a, b = self.open
        self.moves += 1

        if self.cards[a]["id"] == self.cards[b]["id"]:
            self.audio.play("match")
            self.later(350, self.keep_pair)
        else:
            self.audio.play("wrong")
            self.later(750, self.hide_pair)

    def keep_pair(self):
        for i in self.open:
            self.mark(i)
        self.matched_pairs += 1
        if self.mode == "vs":
            self.scores[self.turn] += 1

        if self.matched_pairs == self.pairs:
            self.update_hud()
            self.finish()
        else:
            self.next_turn()

    def hide_pair(self):
        for i in self.open:
            self.flip(i, False)

        def done():
            for i in self.open:
                self.cards[i]["state"] = "down"
            if self.mode == "vs":
                self.turn = "cpu" if self.turn == "human" else "human"
            self.next_turn()

        self.later(300, done)

    def mark(self, i):
        self.cards[i]["state"] = "matched"

    def next_turn(self):
        self.open = []
        self.resolving = False
        self.update_hud()
        if self.turn == "cpu":
            self.later(650, self.cpu_first)

    # ---------------- Computer player ----------------

    def available(self):
        return [i for i, card in enumerate(self.cards) if card["state"] == "down"]

    def cpu_first(self):
        if not self.finished:
            self.pick(self.agent.choose(self.available()))
            self.later(900, self.cpu_second)

    def cpu_second(self):
        if not self.finished and self.open:
            first_id = self.cards[self.open[0]]["id"]
            self.pick(self.agent.choose(self.available(), first_id))

    # ---------------- Finish ----------------

    def result(self):
        """Return (title, stars, details, sound)."""
        if self.mode == "single":
            stars = (3 if self.moves <= self.pairs * 1.5
                     else 2 if self.moves <= self.pairs * 2.2 else 1)
            return ("You Win!", "\u2605" * stars + "\u2606" * (3 - stars),
                    f"Moves: {self.moves}     Time: {self.clock()}", "victory")

        human, cpu = self.scores["human"], self.scores["cpu"]
        details = f"You {human}   -   {cpu} Computer"
        if human > cpu:
            return "You Win!", "\u2605", details, "victory"
        if cpu > human:
            return "Computer Wins", "", details, "lose"
        return "It's a Draw", "", details, "victory"

    def finish(self):
        self.finished = True
        title, stars, details, sound = self.result()
        self.audio.play(sound)

        box = tk.Frame(self.frame, bg=PANEL, highlightthickness=3,
                       highlightbackground=INDIGO[0])
        box.place(relx=0.5, rely=0.5, anchor="center")

        self.label(box, title, 34, bg=PANEL).pack(
            padx=self.px(60), pady=(self.px(28), 0))
        self.label(box, stars, 30, "#facc15", False, PANEL).pack()
        self.label(box, details, 15, MUTED, False, PANEL).pack(
            pady=(4, self.px(18)))

        self.button(box, "Play Again",
                    lambda: self.start_game(self.mode, self.level),
                    GREEN, 260, 54, 14).pack(pady=5)
        self.button(box, "Menu", self.show_menu, GRAY, 260, 54, 14).pack(
            pady=(5, self.px(28)))

    def on_close(self):
        self.audio.close()
        self.destroy()


# ============================================================
# RUN GAME
# ============================================================

def main():
    stickers = load_stickers()
    if len(stickers) < MIN_IMAGES:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Memory Match",
            f"The 'animals' folder needs at least {MIN_IMAGES} valid PNG images.",
        )
        root.destroy()
        sys.exit(1)

    App(stickers).mainloop()


if __name__ == "__main__":
    main()