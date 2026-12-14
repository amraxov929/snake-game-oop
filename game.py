"""
===================================================
  SNAKE OYUNU - Nesne Tabanlı Programlama Projesi
===================================================
Geliştirici  : [Öğrenci Adı]
Ders         : Nesne Tabanlı Programlama
Tarih        : 2025

OOP Prensipleri:
  - Encapsulation  : Her sınıf kendi verisini yönetir
  - Inheritance    : GameObject -> Snake, Food, Wall
  - Polymorphism   : draw() ve update() metotları override edilir
  - Abstraction    : ABC ile soyut sınıf tanımı
"""

import tkinter as tk
from abc import ABC, abstractmethod
import random
import json
import os
import time


# ─────────────────────────────────────────────
# SABITLER (Constants)
# ─────────────────────────────────────────────
CELL_SIZE   = 22
GRID_W      = 28
GRID_H      = 24
CANVAS_W    = CELL_SIZE * GRID_W
CANVAS_H    = CELL_SIZE * GRID_H
FPS_DEFAULT = 6

COLORS = {
    "bg":           "#0d0d1a",
    "grid":         "#12122a",
    "snake_head":   "#00ff88",
    "snake_body":   "#00cc66",
    "snake_tail":   "#009944",
    "food_normal":  "#ff4466",
    "food_bonus":   "#ffcc00",
    "food_poison":  "#aa00ff",
    "wall":         "#3344aa",
    "text":         "#ffffff",
    "hud_bg":       "#1a1a2e",
    "score_color":  "#00ff88",
}

HIGHSCORE_FILE = os.path.join(os.path.dirname(__file__), "highscore.json")


# ─────────────────────────────────────────────
# SOYUT TEMEL SINIF  (Abstraction + Encapsulation)
# ─────────────────────────────────────────────
class GameObject(ABC):
    """
    Tüm oyun nesnelerinin türediği soyut temel sınıf.
    Abstraction: draw() ve update() soyut metot olarak tanımlanmıştır.
    """

    def __init__(self, x: int, y: int, color: str):
        self._x     = x          # private – encapsulation
        self._y     = y
        self._color = color
        self._alive = True

    # — Getter/Setter (Encapsulation) —
    @property
    def x(self): return self._x

    @property
    def y(self): return self._y

    @property
    def color(self): return self._color

    @property
    def alive(self): return self._alive

    @alive.setter
    def alive(self, value: bool): self._alive = value

    def get_position(self) -> tuple:
        return (self._x, self._y)

    # — Soyut metotlar —
    @abstractmethod
    def draw(self, canvas: tk.Canvas) -> None:
        """Nesneyi canvas üzerine çizer."""
        pass

    @abstractmethod
    def update(self) -> None:
        """Nesnenin durumunu günceller."""
        pass

    # — Yardımcı —
    def _cell_rect(self, x, y, pad=1):
        """Hücre koordinatlarını piksel dikdörtgenine çevirir."""
        x1 = x * CELL_SIZE + pad
        y1 = y * CELL_SIZE + pad
        x2 = x1 + CELL_SIZE - 2 * pad
        y2 = y1 + CELL_SIZE - 2 * pad
        return x1, y1, x2, y2

    def __repr__(self):
        return f"{self.__class__.__name__}(x={self._x}, y={self._y})"


# ─────────────────────────────────────────────
# YIYECEK TÜRLERİ  (Inheritance + Polymorphism)
# ─────────────────────────────────────────────
class Food(GameObject):
    """Normal yiyecek – 1 puan, yılanı 1 uzatır."""

    POINTS = 1
    GROW   = 1

    def __init__(self, x: int, y: int):
        super().__init__(x, y, COLORS["food_normal"])
        self._points = self.POINTS
        self._grow   = self.GROW

    @property
    def points(self): return self._points

    @property
    def grow(self): return self._grow

    def draw(self, canvas: tk.Canvas) -> None:
        x1, y1, x2, y2 = self._cell_rect(self._x, self._y, pad=3)
        canvas.create_oval(x1, y1, x2, y2,
                           fill=self._color, outline="#ffffff", width=1,
                           tags="food")

    def update(self) -> None:
        pass   # yiyecek hareket etmez

    def __str__(self):
        return f"Food at ({self._x},{self._y}) +{self._points}pts"


class BonusFood(Food):
    """
    Bonus yiyecek – 5 puan, 2 büyüme.
    Inheritance: Food'dan türetildi, draw() override edildi.
    """

    POINTS = 5
    GROW   = 2

    def __init__(self, x: int, y: int):
        super().__init__(x, y)
        self._color  = COLORS["food_bonus"]
        self._points = self.POINTS
        self._grow   = self.GROW
        self._blink  = 0

    def draw(self, canvas: tk.Canvas) -> None:
        self._blink += 1
        # Polymorphism: farklı görsel efekt
        x1, y1, x2, y2 = self._cell_rect(self._x, self._y, pad=2)
        color = self._color if self._blink % 4 < 2 else "#ffffff"
        canvas.create_rectangle(x1, y1, x2, y2,
                                 fill=color, outline="#ff8800", width=2,
                                 tags="food")

    def update(self) -> None:
        pass


class PoisonFood(Food):
    """
    Zehirli yiyecek – -3 puan, yılanı kısaltır.
    Inheritance: Food'dan türetildi.
    """

    POINTS = -3
    GROW   = -2

    def __init__(self, x: int, y: int):
        super().__init__(x, y)
        self._color  = COLORS["food_poison"]
        self._points = self.POINTS
        self._grow   = self.GROW

    def draw(self, canvas: tk.Canvas) -> None:
        x1, y1, x2, y2 = self._cell_rect(self._x, self._y, pad=2)
        canvas.create_polygon(
            (x1+x2)//2, y1,
            x2, y2,
            x1, y2,
            fill=self._color, outline="#cc00ff", width=2,
            tags="food"
        )

    def update(self) -> None:
        pass


# ─────────────────────────────────────────────
# DUVAR  (Inheritance)
# ─────────────────────────────────────────────
class Wall(GameObject):
    """Duvar nesnesi – yılan çarparsa oyun biter."""

    def __init__(self, x: int, y: int):
        super().__init__(x, y, COLORS["wall"])

    def draw(self, canvas: tk.Canvas) -> None:
        x1, y1, x2, y2 = self._cell_rect(self._x, self._y, pad=0)
        canvas.create_rectangle(x1, y1, x2, y2,
                                 fill=self._color, outline="#6677cc",
                                 tags="wall")

    def update(self) -> None:
        pass


# ─────────────────────────────────────────────
# YILAN  (Encapsulation + Inheritance)
# ─────────────────────────────────────────────
class Snake(GameObject):
    """
    Yılan nesnesi.
    Encapsulation: segment listesi dışarıdan erişilemez.
    Inheritance  : GameObject'ten türetildi.
    """

    UP    = (0, -1)
    DOWN  = (0,  1)
    LEFT  = (-1, 0)
    RIGHT = (1,  0)

    def __init__(self, start_x: int, start_y: int, length: int = 4):
        super().__init__(start_x, start_y, COLORS["snake_head"])
        self.__segments    = [(start_x - i, start_y) for i in range(length)]
        self.__direction   = self.RIGHT
        self.__next_dir    = self.RIGHT
        self.__grow_pending = 0

    # — Properties —
    @property
    def head(self):
        return self.__segments[0]

    @property
    def segments(self):
        return list(self.__segments)  # kopya döndür – encapsulation

    @property
    def length(self):
        return len(self.__segments)

    def set_direction(self, direction: tuple) -> None:
        """Yönü günceller; geri gidişi engeller."""
        opposite = (-direction[0], -direction[1])
        if opposite != self.__direction:
            self.__next_dir = direction

    def grow(self, amount: int = 1) -> None:
        """Bekleyen büyüme miktarını artırır."""
        self.__grow_pending += amount

    def shrink(self, amount: int = 1) -> None:
        """Yılanı kısaltır (minimum 1 segment)."""
        for _ in range(amount):
            if len(self.__segments) > 1:
                self.__segments.pop()

    def update(self) -> None:
        """Yılanı bir adım ilerletir."""
        self.__direction = self.__next_dir
        dx, dy = self.__direction
        hx, hy = self.__segments[0]
        new_head = (hx + dx, hy + dy)
        self.__segments.insert(0, new_head)
        self._x, self._y = new_head

        if self.__grow_pending > 0:
            self.__grow_pending -= 1
        else:
            self.__segments.pop()

    def check_self_collision(self) -> bool:
        """Baş, gövdeye çarptı mı?"""
        return self.__segments[0] in self.__segments[1:]

    def check_wall_collision(self, walls: list) -> bool:
        """Baş duvara çarptı mı?"""
        wall_positions = {(w.x, w.y) for w in walls}
        return self.__segments[0] in wall_positions

    def check_bounds(self) -> bool:
        """Baş ızgara sınırı dışına çıktı mı?"""
        hx, hy = self.__segments[0]
        return not (0 <= hx < GRID_W and 0 <= hy < GRID_H)

    def draw(self, canvas: tk.Canvas) -> None:
        """Polimorfik çizim – baş, gövde ve kuyruk farklı renk."""
        for i, (sx, sy) in enumerate(self.__segments):
            if i == 0:
                color, pad = COLORS["snake_head"], 1
            elif i == len(self.__segments) - 1:
                color, pad = COLORS["snake_tail"], 3
            else:
                color, pad = COLORS["snake_body"], 2

            x1, y1, x2, y2 = self._cell_rect(sx, sy, pad)
            canvas.create_rectangle(x1, y1, x2, y2,
                                     fill=color, outline="",
                                     tags="snake")
            # Göz
            if i == 0:
                ex = x1 + (x2 - x1) * 0.7
                ey = y1 + (y2 - y1) * 0.25
                canvas.create_oval(ex-2, ey-2, ex+2, ey+2,
                                   fill="#000000", tags="snake")


# ─────────────────────────────────────────────
# SKOR YÖNETİCİSİ  (Encapsulation)
# ─────────────────────────────────────────────
class ScoreManager:
    """Anlık skor ve en yüksek skoru yönetir."""

    def __init__(self):
        self.__score     = 0
        self.__highscore = self.__load_highscore()

    @property
    def score(self): return self.__score

    @property
    def highscore(self): return self.__highscore

    def add(self, points: int) -> None:
        self.__score = max(0, self.__score + points)
        if self.__score > self.__highscore:
            self.__highscore = self.__score

    def reset(self) -> None:
        self.__score = 0

    def save_highscore(self) -> None:
        try:
            with open(HIGHSCORE_FILE, "w") as f:
                json.dump({"highscore": self.__highscore}, f)
        except Exception:
            pass

    def __load_highscore(self) -> int:
        try:
            with open(HIGHSCORE_FILE) as f:
                return json.load(f).get("highscore", 0)
        except Exception:
            return 0


# ─────────────────────────────────────────────
# SEVİYE YÖNETİCİSİ  (Encapsulation)
# ─────────────────────────────────────────────
class LevelManager:
    """Oyun seviyesini ve hızı yönetir."""

    def __init__(self):
        self.__level         = 1
        self.__foods_eaten   = 0
        self.__foods_per_lvl = 5

    @property
    def level(self): return self.__level

    @property
    def speed(self) -> int:
        """Seviye arttıkça hız artar."""
        return min(FPS_DEFAULT + (self.__level - 1), 16)

    def food_eaten(self) -> bool:
        """Yiyecek yenildiğini bildirir; seviye atlanırsa True döner."""
        self.__foods_eaten += 1
        if self.__foods_eaten >= self.__foods_per_lvl:
            self.__foods_eaten = 0
            self.__level      += 1
            return True
        return False

    def reset(self) -> None:
        self.__level       = 1
        self.__foods_eaten = 0


# ─────────────────────────────────────────────
# OYUN DURUMU  (State Pattern – Polymorphism)
# ─────────────────────────────────────────────
class GameState(ABC):
    """Oyun durum arayüzü."""

    @abstractmethod
    def handle_input(self, event, game) -> None:
        pass

    @abstractmethod
    def update(self, game) -> None:
        pass

    @abstractmethod
    def render(self, game) -> None:
        pass


class MenuState(GameState):
    def handle_input(self, event, game):
        if event.keysym in ("Return", "space"):
            game.start_new_game()

    def update(self, game):
        pass

    def render(self, game):
        c = game.canvas
        c.delete("all")
        game._draw_grid()
        mid_x, mid_y = CANVAS_W // 2, CANVAS_H // 2
        c.create_text(mid_x, mid_y - 80,
                      text="🐍 SNAKE", font=("Courier", 42, "bold"),
                      fill=COLORS["snake_head"])
        c.create_text(mid_x, mid_y - 20,
                      text="Nesne Tabanlı Programlama Projesi",
                      font=("Courier", 13), fill="#aaaacc")
        c.create_text(mid_x, mid_y + 40,
                      text="[ ENTER ] Başla",
                      font=("Courier", 18, "bold"), fill="#ffffff")
        c.create_text(mid_x, mid_y + 80,
                      text=f"En Yüksek Skor: {game.score_manager.highscore}",
                      font=("Courier", 14), fill=COLORS["score_color"])
        c.create_text(mid_x, CANVAS_H - 30,
                      text="← → ↑ ↓  yön tuşları",
                      font=("Courier", 11), fill="#555577")


class PlayingState(GameState):
    def handle_input(self, event, game):
        mapping = {
            "Up": Snake.UP, "Down": Snake.DOWN,
            "Left": Snake.LEFT, "Right": Snake.RIGHT,
            "w": Snake.UP, "s": Snake.DOWN,
            "a": Snake.LEFT, "d": Snake.RIGHT,
        }
        if event.keysym == "p":
            game.set_state(PausedState())
        elif event.keysym in mapping:
            game.snake.set_direction(mapping[event.keysym])

    def update(self, game):
        game.snake.update()
        game._check_collisions()
        game._check_food()

    def render(self, game):
        c = game.canvas
        c.delete("all")
        game._draw_grid()
        for w in game.walls:
            w.draw(c)
        for f in game.foods:
            f.draw(c)
        game.snake.draw(c)
        game._draw_hud()


class PausedState(GameState):
    def handle_input(self, event, game):
        if event.keysym == "p":
            game.set_state(PlayingState())

    def update(self, game):
        pass

    def render(self, game):
        # Oyunu arka planda göster
        game._playing_render_cached()
        c = game.canvas
        c.create_rectangle(CANVAS_W//2 - 120, CANVAS_H//2 - 50,
                            CANVAS_W//2 + 120, CANVAS_H//2 + 50,
                            fill="#111122", outline=COLORS["snake_head"], width=2,
                            stipple="gray50")
        c.create_text(CANVAS_W//2, CANVAS_H//2 - 10,
                      text="⏸  DURAKLANDI",
                      font=("Courier", 22, "bold"),
                      fill=COLORS["score_color"])
        c.create_text(CANVAS_W//2, CANVAS_H//2 + 25,
                      text="[ P ] Devam Et",
                      font=("Courier", 13), fill="#cccccc")


class GameOverState(GameState):
    def __init__(self):
        self._timer = 0

    def handle_input(self, event, game):
        if event.keysym in ("Return", "space", "r"):
            game.start_new_game()
        elif event.keysym == "Escape":
            game.set_state(MenuState())

    def update(self, game):
        self._timer += 1

    def render(self, game):
        c = game.canvas
        c.delete("all")
        game._draw_grid()
        mid_x, mid_y = CANVAS_W // 2, CANVAS_H // 2
        c.create_text(mid_x, mid_y - 70,
                      text="OYUN BİTTİ",
                      font=("Courier", 34, "bold"), fill="#ff4466")
        c.create_text(mid_x, mid_y,
                      text=f"Skor: {game.score_manager.score}",
                      font=("Courier", 22), fill="#ffffff")
        c.create_text(mid_x, mid_y + 40,
                      text=f"En Yüksek: {game.score_manager.highscore}",
                      font=("Courier", 16), fill=COLORS["score_color"])
        c.create_text(mid_x, mid_y + 90,
                      text="[ R ] Tekrar  |  [ ESC ] Menü",
                      font=("Courier", 13), fill="#aaaacc")


# ─────────────────────────────────────────────
# ANA OYUN MOTORU  (Facade + Encapsulation)
# ─────────────────────────────────────────────
class SnakeGame:
    """
    Ana oyun motoru.
    State Pattern ve tüm OOP prensiplerini birleştirir.
    """

    def __init__(self, root: tk.Tk):
        self.__root          = root
        self.__setup_window()
        self.__score_manager = ScoreManager()
        self.__level_manager = LevelManager()
        self.__state: GameState = MenuState()
        self.__snake = None
        self.__foods: list[Food]  = []
        self.__walls: list[Wall]  = []
        self.__cached_snapshot   = None
        self.__running           = True
        self.__bind_keys()
        self.__loop()

    # — Public interface —
    @property
    def canvas(self):        return self.__canvas
    @property
    def snake(self):         return self.__snake
    @property
    def foods(self):         return self.__foods
    @property
    def walls(self):         return self.__walls
    @property
    def score_manager(self): return self.__score_manager
    @property
    def level_manager(self): return self.__level_manager

    def set_state(self, state: GameState) -> None:
        self.__state = state

    def start_new_game(self) -> None:
        self.__score_manager.reset()
        self.__level_manager.reset()
        self.__snake = Snake(GRID_W // 2, GRID_H // 2)
        self.__walls = self.__generate_walls()
        self.__foods = []
        self.__spawn_food()
        self.__state = PlayingState()

    # — Private —
    def __setup_window(self):
        self.__root.title("Snake – OOP Projesi")
        self.__root.resizable(False, False)
        self.__root.configure(bg=COLORS["hud_bg"])

        hud_h = 50
        self.__canvas = tk.Canvas(
            self.__root,
            width=CANVAS_W, height=CANVAS_H,
            bg=COLORS["bg"], highlightthickness=0
        )
        self.__canvas.pack()

        self.__hud_frame = tk.Frame(self.__root, bg=COLORS["hud_bg"],
                                    height=hud_h)
        self.__hud_frame.pack(fill="x")

    def __bind_keys(self):
        self.__root.bind("<KeyPress>", self.__on_key)
        self.__root.protocol("WM_DELETE_WINDOW", self.__on_close)

    def __on_key(self, event):
        self.__state.handle_input(event, self)

    def __on_close(self):
        self.__score_manager.save_highscore()
        self.__running = False
        self.__root.destroy()

    def __loop(self):
        if not self.__running:
            return
        self.__state.update(self)
        self.__state.render(self)
        delay = max(50, 1000 // self.__level_manager.speed)
        self.__root.after(delay, self.__loop)

    def __generate_walls(self) -> list:
        walls = []
        # Kenar duvarları
        for x in range(GRID_W):
            walls.append(Wall(x, 0))
            walls.append(Wall(x, GRID_H - 1))
        for y in range(1, GRID_H - 1):
            walls.append(Wall(0, y))
            walls.append(Wall(GRID_W - 1, y))
        # İç engeller (seviyeye göre)
        patterns = [
            [(7,7),(7,8),(7,9),(7,10)],
            [(20,7),(20,8),(20,9),(20,10)],
            [(13,5),(14,5),(13,18),(14,18)],
        ]
        for pattern in patterns:
            for (wx, wy) in pattern:
                walls.append(Wall(wx, wy))
        return walls

    def _draw_grid(self):
        for x in range(GRID_W):
            for y in range(GRID_H):
                x1 = x * CELL_SIZE
                y1 = y * CELL_SIZE
                self.__canvas.create_rectangle(
                    x1, y1, x1 + CELL_SIZE, y1 + CELL_SIZE,
                    fill=COLORS["grid"], outline=COLORS["bg"],
                    width=1, tags="grid"
                )

    def __spawn_food(self):
        occupied = set()
        if self.__snake:
            occupied.update(self.__snake.segments)
        occupied.update((w.x, w.y) for w in self.__walls)
        occupied.update((f.x, f.y) for f in self.__foods)

        free = [(x, y) for x in range(1, GRID_W-1)
                       for y in range(1, GRID_H-1)
                       if (x, y) not in occupied]
        if not free:
            return

        pos = random.choice(free)
        roll = random.random()
        # Polymorphism: farklı food türleri
        if roll < 0.70:
            self.__foods.append(Food(*pos))
        elif roll < 0.88:
            self.__foods.append(BonusFood(*pos))
        else:
            self.__foods.append(PoisonFood(*pos))

        # Birden fazla yiyecek
        if len(self.__foods) < 3:
            free2 = [p for p in free if p != pos]
            if free2:
                pos2 = random.choice(free2)
                self.__foods.append(Food(*pos2))

    def _check_collisions(self):
        if (self.__snake.check_bounds()
                or self.__snake.check_self_collision()
                or self.__snake.check_wall_collision(self.__walls)):
            self.__score_manager.save_highscore()
            self.__state = GameOverState()

    def _check_food(self):
        head = self.__snake.head
        for food in self.__foods[:]:
            if (food.x, food.y) == head:
                self.__score_manager.add(food.points)
                grow = food.grow
                if grow >= 0:
                    self.__snake.grow(grow)
                else:
                    self.__snake.shrink(-grow)
                self.__foods.remove(food)
                leveled = self.__level_manager.food_eaten()
                self.__spawn_food()
                break

    def _draw_hud(self):
        c = self.__canvas
        c.create_text(10, 10,
                      text=f"SKOR: {self.__score_manager.score}",
                      anchor="nw", font=("Courier", 13, "bold"),
                      fill=COLORS["score_color"], tags="hud")
        c.create_text(CANVAS_W - 10, 10,
                      text=f"SEVİYE: {self.__level_manager.level}",
                      anchor="ne", font=("Courier", 13, "bold"),
                      fill="#aaaaff", tags="hud")
        c.create_text(CANVAS_W // 2, 10,
                      text=f"EN YÜKSEK: {self.__score_manager.highscore}",
                      anchor="n", font=("Courier", 11),
                      fill="#888899", tags="hud")
        c.create_text(CANVAS_W - 10, CANVAS_H - 10,
                      text="[P] Duraklat",
                      anchor="se", font=("Courier", 10),
                      fill="#555566", tags="hud")

    def _playing_render_cached(self):
        """Duraklatma ekranı için mevcut oyun görüntüsünü yeniden çizer."""
        c = self.__canvas
        c.delete("all")
        self._draw_grid()
        for w in self.__walls: w.draw(c)
        for f in self.__foods:  f.draw(c)
        if self.__snake: self.__snake.draw(c)
        self._draw_hud()


# ─────────────────────────────────────────────
# GİRİŞ NOKTASI
# ─────────────────────────────────────────────
def main():
    root = tk.Tk()
    game = SnakeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
