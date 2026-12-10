"""The Path - preview build.

A single-window tkinter take on the 2017 demo with:
  * a working wandering-salesman shop (weapons + potions, real gold checks)
  * an inventory you can open any time (equip weapons, drink potions)
  * weapon elements and weakness crits (Silver Sword -> Werewolf, Fireball -> fire-weak foes)
  * styled popup windows for battle, shop, inventory and messages

The old modules are left untouched; run this file on its own:  python path_preview.py
"""
import glob
import os
import random
import tkinter as tk

try:
    import winsound
except ImportError:  # not on Windows: the game just stays silent
    winsound = None

# ---------------------------------------------------------------- theme ----
BG = "#1b1d23"
PANEL = "#262a33"
FG = "#e8e6e3"
MUTED = "#9aa0a6"
ACCENT = "#d4a845"   # gold
HP_C = "#c0392b"
MP_C = "#2e86de"
GOOD = "#27ae60"
WEAK = "#ff7b00"
FONT = ("Segoe UI", 11)
FONT_B = ("Segoe UI", 11, "bold")
FONT_H = ("Segoe UI", 16, "bold")

# ----------------------------------------------------------------- data ----
WEAPONS = {
    "Rusty Dagger": {"atk": 0, "price": 0, "element": None, "desc": "Better than nothing."},
    "Sword": {"atk": 10, "price": 20, "element": "iron", "desc": "Sturdy and reliable."},
    "Longsword": {"atk": 15, "price": 40, "element": "iron", "desc": "Longer reach, harder hits."},
    "Silver Sword": {"atk": 12, "price": 50, "element": "silver",
                     "desc": "Weaker steel... but some beasts fear silver."},
    "Hero Sword": {"atk": 25, "price": 100, "element": "iron", "desc": "Forged for legends.",
                   "double_strike": 20},  # secret: % chance to hit twice; never shown to the player
}
POTIONS = {
    "Potion": {"heal_hp": 40, "price": 15, "desc": "Restores 40 HP."},
    "Ether": {"heal_mp": 30, "price": 15, "desc": "Restores 30 MP."},
}
MONSTERS = {
    "Goblin": {"hp": 45, "atk": 9, "weak": ["fire"], "gold": 18, "xp": 5, "sprite": "goblin_idle",
               "intro_sprite": "goblin_alert", "attack_sprite": "goblin_stab",
               "hurt_sprite": "goblin_hurt", "bomb": {"chance": 30, "bonus": 7},
               "weak_text": "The goblin's rags catch fire!!!!"},
    # TODO: every enemy should get its own special move (see TODO.md), e.g. the Thief steals gold.
    "Slime": {"hp": 40, "atk": 8, "weak": ["fire"], "gold": 12, "xp": 5, "trait": "regen",
              "sprite": "slime_idle", "intro_sprite": "slime_slither", "attack_sprite": ["slime_slither", "slime_spit"],
              "hurt_sprite": "slime_split", "regen_sprite": ["slime_split", "slime_merging", "slime_healed"],
              "weak_text": "The slime boils away!!!!"},
    "Thief": {"hp": 55, "atk": 12, "weak": [], "gold": 25, "xp": 8, "weak_text": "", "trait": "steal",
              "sprite": "thief_idle", "intro_sprite": "thief_sneak", "attack_sprite": "thief_stab",
              "hurt_sprite": "thief_hurt", "steal_sprite": "thief_steal", "escape_sprite": "thief_escape"},
    "Wild Dog": {"hp": 50, "atk": 10, "weak": ["fire"], "gold": 15, "xp": 6, "howl": True, "trait": "double_bite",
                 "sprite": "dog_idle", "intro_sprite": "dog_snarl", "attack_sprite": ["dog_leap", "dog_bite1"],
                 "bite_sprite": ["dog_bite1", "dog_bite2"], "hurt_sprite": "dog_hurt",
                 "weak_text": "The wild dog yelps and flees the flames!!!!"},
    # Elite beast: rarer, tougher, pays more. Can't be fled from.
    "Iron Hound": {"hp": 110, "atk": 16, "weak": [], "gold": 60, "xp": 20, "sprite": "hound_sheet",
                   "elite": True, "rarity": 1, "howl": True,
                   "poses": {"intro": [1], "attack": [1, 2], "charge": [3, 4, 5], "lunge": [1, 2]}, "trait": "furnace", "armor": 6,
                   "weak_text": ""},
}
BOSS = {"name": "Werewolf", "hp": 250, "atk": 15, "weak": ["silver", "fire"], "gold": 0, "xp": 50,
        "sprite": "werewolf_0", "intro_sprite": "werewolf_1", "slash_sprite": "werewolf_2",
        "enrage_atk": 6,
        "weak_text": {"silver": "The silver bites deep! The werewolf howls in agony!!!!",
                      "fire": "The werewolf was set ablaze!!!!"}}

BASE_ATK = 10
FIREBALL = {"dmg": 35, "mp": 10, "hit": 80, "element": "fire"}
PATH_LENGTH = 60
# The Werewolf grows stronger as the moon fills. Every few moves the moon advances a phase.
MOON_PHASES = [("New Moon", "\U0001F311"), ("Crescent", "\U0001F312"), ("Half Moon", "\U0001F313"),
               ("Gibbous", "\U0001F314"), ("Full Moon", "\U0001F315")]
MOVES_PER_PHASE = 3
PHASE_HP, PHASE_ATK = 30, 3  # boss bonus per phase
THIEF_ESCAPE = 40  # % chance the Thief runs off with the gold right after a successful steal


def boss_for_phase(phase):
    boss = dict(BOSS)
    boss["hp"] = BOSS["hp"] + PHASE_HP * phase
    boss["atk"] = BOSS["atk"] + PHASE_ATK * phase
    return boss
MOVES = {  # name: (distance, encounter %, gold, salesman %)
    "Walk": (5, 25, 5, 50),
    "Jog": (10, 50, 8, 0),
    "Run": (20, 100, 12, 0),
}


class Player:
    def __init__(self):
        self.max_hp, self.max_mp = 100, 50
        self.hp, self.mp = self.max_hp, self.max_mp
        self.gold = 30
        self.xp = 0
        self.weapons = ["Rusty Dagger"]
        self.potions = {"Potion": 1, "Ether": 0}
        self.equipped = "Rusty Dagger"

    @property
    def weapon(self):
        return WEAPONS[self.equipped]


# ---------------------------------------------------------------- sound ----
# The howls ship as ready-made WAVs in assets/sounds, so the game needs nothing extra
# installed to play them. howl_synth.py (numpy) is only needed to re-make them.
SOUND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sounds")


def howl_path(kind):
    return os.path.join(SOUND_DIR, f"howl_{kind}.wav")


def prepare_howls():
    """Report at startup if the howls can't play, instead of failing silently mid-fight."""
    if winsound is None:
        print("[sound] winsound is only on Windows: howls are off.")
        return
    missing = [k for k in ("power", "transform", "short") if not os.path.exists(howl_path(k))]
    if missing:
        print(f"[sound] missing howl files in {SOUND_DIR}: {missing}. "
              "Run 'python howl_synth.py' (needs numpy) to make them.")


def play_howl(kind="power"):
    """kind: 'power' (boss intro / full moon), 'transform' (half HP), 'short' (beasts)."""
    if winsound is None:
        return
    path = howl_path(kind)
    if not os.path.exists(path):
        print(f"[sound] can't play howl '{kind}': {path} not found")
        return
    try:
        # SND_ASYNC returns at once and Windows plays the file in the background.
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
    except RuntimeError as err:
        print(f"[sound] howl '{kind}' failed: {err}")


# -------------------------------------------------------------- sprites ----
SPRITE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sprites")
_sprite_cache = {}


def sprites(prefix):
    """Load every frame whose file name starts with prefix (e.g. 'goblin_walk')."""
    if not prefix:  # enemy has no art yet
        return []
    if prefix not in _sprite_cache:
        files = sorted(glob.glob(os.path.join(SPRITE_DIR, prefix + "*.png")))
        _sprite_cache[prefix] = [tk.PhotoImage(file=f) for f in files]
    return _sprite_cache[prefix]


class SpriteView(tk.Canvas):
    """Shows an animated sprite standing on the bottom edge of the canvas."""

    def __init__(self, parent, frames, width, height, delay=180, bob=False, loop=True):
        """loop=False: stand idle on the first frame (breathing) and only move when play() is called."""
        super().__init__(parent, width=width, height=height, bg=BG, highlightthickness=0)
        self.frames, self.delay, self.bob, self.loop = frames, delay, bob or not loop, loop
        self.pose = None  # a single image that overrides the animation for a moment
        self.hidden = False
        self.dx = 0  # horizontal offset, used to run a sprite off screen
        self.i = 0
        self.item = self.create_image(width // 2, height, anchor="s")
        if not frames:  # no art yet: draw a simple silhouette placeholder
            cx = width // 2
            self.create_oval(cx - 60, height - 170, cx + 60, height - 10, fill=PANEL, outline=MUTED,
                             dash=(4, 3))
            self.create_text(cx, height - 90, text="?", fill=MUTED, font=("Segoe UI", 40, "bold"))
            self.create_text(cx, height - 30, text="no sprite yet", fill=MUTED, font=("Segoe UI", 9))
        self.ground = height
        self.tick()

    def tick(self):
        if not self.winfo_exists():
            return
        if self.frames:
            idle = self.frames[self.i % len(self.frames)] if self.loop else self.frames[0]
        else:
            idle = ""
        img = self.pose or idle
        self.itemconfig(self.item, image="" if self.hidden else img)
        if self.bob:  # single-frame sprites "breathe"
            self.coords(self.item, int(self["width"]) // 2 + self.dx, self.ground - (2 if self.i % 4 < 2 else 0))
        self.i += 1
        self.after(self.delay, self.tick)

    def show_pose(self, img, ms):
        self.pose = img
        self.after(ms, lambda: self.pose is img and setattr(self, "pose", None))

    def play(self, imgs, ms_each):
        """Play a short sequence of poses once, then fall back to idle."""
        for n, img in enumerate(imgs):
            self.after(ms_each * n, lambda img=img: self.show_pose(img, ms_each))

    def slide_off(self, step=0):
        """Run the sprite off the right edge of the canvas."""
        self.dx += 22
        x, y = self.coords(self.item)
        self.coords(self.item, int(self["width"]) // 2 + self.dx, y)
        if step < 25:
            self.after(30, lambda: self.slide_off(step + 1))

    def blink(self, n=6):
        self.hidden = n % 2 == 1
        if n > 0:
            self.after(60, lambda: self.blink(n - 1))


# -------------------------------------------------------- widget helpers ----
def btn(parent, text, cmd, color=PANEL, width=10, **kw):
    return tk.Button(parent, text=text, command=cmd, bg=color, fg=FG, activebackground=ACCENT,
                     activeforeground=BG, relief="flat", font=FONT_B, width=width,
                     cursor="hand2", padx=6, pady=4, **kw)


class Bar(tk.Canvas):
    """Simple labeled stat bar."""

    def __init__(self, parent, color, width=260, height=18):
        super().__init__(parent, width=width, height=height, bg=PANEL, highlightthickness=0)
        self.color, self.w, self.h = color, width, height

    def set(self, value, maximum, label=""):
        self.delete("all")
        frac = max(0, min(1, value / maximum))
        self.create_rectangle(0, 0, self.w * frac, self.h, fill=self.color, width=0)
        self.create_text(self.w / 2, self.h / 2, text=f"{label} {max(0, value)}/{maximum}",
                         fill=FG, font=("Segoe UI", 9, "bold"))


class Popup(tk.Toplevel):
    """Base modal popup centered over the main window."""

    def __init__(self, root, title, width=460, height=380):
        super().__init__(root)
        self.title(title)
        self.configure(bg=BG)
        self.resizable(False, False)
        self.transient(root)
        root.update_idletasks()
        x = root.winfo_rootx() + (root.winfo_width() - width) // 2
        y = root.winfo_rooty() + (root.winfo_height() - height) // 2
        self.geometry(f"{width}x{height}+{max(0, x)}+{max(0, y)}")
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.close)
        tk.Label(self, text=title, bg=BG, fg=ACCENT, font=FONT_H).pack(pady=(12, 4))

    def close(self):
        self.grab_release()
        self.destroy()


def message(root, title, text, button="Continue"):
    p = Popup(root, title, 380, 200)
    tk.Label(p, text=text, bg=BG, fg=FG, font=FONT, wraplength=330, justify="center").pack(
        expand=True, padx=20)
    btn(p, button, p.close, color=ACCENT, width=12).pack(pady=14)
    p.wait_window()


def ask(root, title, text, yes="Yes", no="No", frames=None):
    result = {"v": False}
    p = Popup(root, title, 380, 380 if frames else 200)
    if frames:
        SpriteView(p, frames, 200, 160, delay=200).pack()
    tk.Label(p, text=text, bg=BG, fg=FG, font=FONT, wraplength=330).pack(expand=True, padx=20)
    row = tk.Frame(p, bg=BG)
    row.pack(pady=14)

    def choose(v):
        result["v"] = v
        p.close()

    btn(row, yes, lambda: choose(True), color=ACCENT).pack(side="left", padx=8)
    btn(row, no, lambda: choose(False)).pack(side="left", padx=8)
    p.wait_window()
    return result["v"]


# ----------------------------------------------------------------- shop ----
class ShopWindow(Popup):
    def __init__(self, root, player, on_change):
        super().__init__(root, "Wandering Salesman", 760, 530)
        self.player, self.on_change = player, on_change
        tk.Label(self, text='"Finest wares on the path, traveler!"', bg=BG, fg=MUTED,
                 font=("Segoe UI", 10, "italic")).pack()
        self.gold_lbl = tk.Label(self, bg=BG, fg=ACCENT, font=FONT_B)
        self.gold_lbl.pack(pady=4)
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=14)
        portrait = sprites("salesman_portrait")
        if portrait:
            tk.Label(body, image=portrait[0], bg=BG).pack(side="left", anchor="n", padx=(0, 10))
        self.list = tk.Frame(body, bg=BG)
        self.list.pack(side="left", fill="both", expand=True)
        self.status = tk.Label(self, text="", bg=BG, fg=MUTED, font=FONT)
        self.status.pack()
        btn(self, "Leave", self.close).pack(pady=10)
        self.refresh()

    def refresh(self):
        self.gold_lbl.config(text=f"Your gold: {self.player.gold}g")
        for w in self.list.winfo_children():
            w.destroy()
        stock = [(n, d, "weapon") for n, d in WEAPONS.items() if d["price"] > 0]
        stock += [(n, d, "potion") for n, d in POTIONS.items()]
        for name, data, kind in stock:
            row = tk.Frame(self.list, bg=PANEL)
            row.pack(fill="x", pady=2)
            owned = kind == "weapon" and name in self.player.weapons
            stat = f"ATK +{data['atk']}" if kind == "weapon" else data["desc"]
            if kind == "weapon" and data["element"] == "silver":
                stat += "  [silver]"
            tk.Label(row, text=name, bg=PANEL, fg=FG, font=FONT_B, width=12, anchor="w").pack(
                side="left", padx=6, pady=4)
            tk.Label(row, text=stat, bg=PANEL, fg=MUTED, font=FONT, width=18, anchor="w").pack(
                side="left")
            if owned:
                tk.Label(row, text="Owned", bg=PANEL, fg=GOOD, font=FONT_B, width=9).pack(
                    side="right", padx=6)
            else:
                b = btn(row, f"{data['price']}g", lambda n=name, k=kind: self.buy(n, k), width=7)
                if self.player.gold < data["price"]:
                    b.config(state="disabled", disabledforeground="#555")
                b.pack(side="right", padx=6, pady=3)

    def buy(self, name, kind):
        price = (WEAPONS if kind == "weapon" else POTIONS)[name]["price"]
        if self.player.gold < price:
            self.status.config(text="Not enough gold.", fg=HP_C)
            return
        self.player.gold -= price
        if kind == "weapon":
            self.player.weapons.append(name)
            self.status.config(text=f"Bought {name}! Equip it from your Inventory.", fg=GOOD)
        else:
            self.player.potions[name] += 1
            self.status.config(text=f"Bought a {name}.", fg=GOOD)
        self.refresh()
        self.on_change()


# ------------------------------------------------------------ inventory ----
class InventoryWindow(Popup):
    def __init__(self, root, player, on_change, in_battle=False, on_use=None):
        super().__init__(root, "Inventory", 460, 440)
        self.player, self.on_change = player, on_change
        self.in_battle, self.on_use = in_battle, on_use
        self.body = tk.Frame(self, bg=BG)
        self.body.pack(fill="both", expand=True, padx=14)
        btn(self, "Close", self.close).pack(pady=10)
        self.refresh()

    def section(self, text):
        tk.Label(self.body, text=text, bg=BG, fg=ACCENT, font=FONT_B, anchor="w").pack(
            fill="x", pady=(8, 2))

    def refresh(self):
        for w in self.body.winfo_children():
            w.destroy()
        p = self.player
        tk.Label(self.body, text=f"HP {p.hp}/{p.max_hp}   MP {p.mp}/{p.max_mp}   Gold {p.gold}g",
                 bg=BG, fg=FG, font=FONT).pack()
        self.section("Weapons")
        for name in p.weapons:
            d = WEAPONS[name]
            row = tk.Frame(self.body, bg=PANEL)
            row.pack(fill="x", pady=2)
            elem = f" [{d['element']}]" if d["element"] else ""
            tk.Label(row, text=f"{name}  ATK +{d['atk']}{elem}", bg=PANEL, fg=FG, font=FONT,
                     anchor="w").pack(side="left", padx=6, pady=4)
            if name == p.equipped:
                tk.Label(row, text="Equipped", bg=PANEL, fg=GOOD, font=FONT_B).pack(
                    side="right", padx=8)
            elif not self.in_battle:
                btn(row, "Equip", lambda n=name: self.equip(n), width=7).pack(
                    side="right", padx=6, pady=3)
        self.section("Items")
        for name, count in p.potions.items():
            row = tk.Frame(self.body, bg=PANEL)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"{name} x{count}  - {POTIONS[name]['desc']}", bg=PANEL, fg=FG,
                     font=FONT, anchor="w").pack(side="left", padx=6, pady=4)
            b = btn(row, "Use", lambda n=name: self.use(n), width=7)
            if count == 0:
                b.config(state="disabled", disabledforeground="#555")
            b.pack(side="right", padx=6, pady=3)

    def equip(self, name):
        self.player.equipped = name
        self.refresh()
        self.on_change()

    def use(self, name):
        p, d = self.player, POTIONS[name]
        p.potions[name] -= 1
        p.hp = min(p.max_hp, p.hp + d.get("heal_hp", 0))
        p.mp = min(p.max_mp, p.mp + d.get("heal_mp", 0))
        self.on_change()
        if self.on_use:  # using an item in battle costs your turn
            self.on_use(f"You drink a {name}.")
            self.close()
        else:
            self.refresh()


# --------------------------------------------------------------- battle ----
class BattleWindow(Popup):
    def __init__(self, root, player, enemy_name, enemy, is_boss=False):
        super().__init__(root, f"{'BOSS: ' if is_boss else 'ELITE: ' if enemy.get('elite') else ''}{enemy_name}", 540, 760)
        self.root, self.player = root, player
        self.name, self.enemy, self.is_boss = enemy_name, enemy, is_boss
        self.ehp = enemy["hp"]
        self.enraged = False
        self.stolen = 0       # Thief: gold it has taken this fight
        self.burned = False   # Slime: fire this turn stops it reforming
        self.eturns = 0       # Iron Hound: counts turns for the furnace lunge
        self.charged = False
        self.result = None  # "win", "lose", "flee"

        frames = sprites(enemy.get("sprite", ""))
        # Monsters stand idle and only animate when they act (see enemy_pose).
        self.sprite = SpriteView(self, frames, 500, 320, delay=160, loop=False)
        self.sprite.pack()

        self.ebar = Bar(self, HP_C, 360, 22)
        self.ebar.pack(pady=4)
        self.weak_lbl = tk.Label(self, text="", bg=BG, fg=WEAK, font=("Segoe UI", 22, "bold"))
        self.weak_lbl.pack()

        self.log = tk.Text(self, height=5, width=54, bg=PANEL, fg=FG, font=("Consolas", 10),
                           relief="flat", wrap="word", state="disabled", padx=8, pady=6)
        self.log.tag_config("weak", foreground=WEAK, font=("Consolas", 10, "bold"))
        self.log.tag_config("crit", foreground=ACCENT, font=("Consolas", 10, "bold"))
        self.log.tag_config("bad", foreground="#e57373")
        self.log.pack(pady=6)

        stats = tk.Frame(self, bg=BG)
        stats.pack()
        self.php = Bar(stats, HP_C)
        self.pmp = Bar(stats, MP_C)
        self.php.pack(pady=2)
        self.pmp.pack(pady=2)
        tk.Label(self, text=f"Weapon: {player.equipped}", bg=BG, fg=MUTED, font=FONT).pack()

        self.actions = tk.Frame(self, bg=BG)
        self.actions.pack(pady=10)
        self.buttons = [
            btn(self.actions, "Attack", self.attack, color=HP_C, width=8),
            btn(self.actions, "Fireball", self.fireball, color=MP_C, width=8),
            btn(self.actions, "Item", self.item, width=8),
        ]
        if not is_boss and not enemy.get("elite"):
            self.buttons.append(btn(self.actions, "Flee", self.flee, width=8))
        for b in self.buttons:
            b.pack(side="left", padx=4)

        article = "An" if self.name[0] in "AEIOU" else "A"
        self.write(f"{article} {self.name} appears!" if not is_boss else "The Werewolf blocks the path!")
        if is_boss:
            play_howl("power")
        elif enemy.get("howl"):
            play_howl("short")
        intro = sprites(enemy.get("intro_sprite", ""))
        if intro:
            self.sprite.show_pose(intro[0], 2600 if is_boss else 1200)
        else:
            self.enemy_pose("intro", 1200)
        self.update_bars()

    # -- ui helpers
    def write(self, text, tag=None):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n", tag)
        self.log.see("end")
        self.log.config(state="disabled")

    def update_bars(self):
        self.ebar.set(self.ehp, self.enemy["hp"], self.name)
        self.php.set(self.player.hp, self.player.max_hp, "HP")
        self.pmp.set(self.player.mp, self.player.max_mp, "MP")

    def lock(self, locked):
        for b in self.buttons:
            b.config(state="disabled" if locked else "normal")

    def flash_weak(self, n=6):
        """Flash 'WEAK!' and shake the window."""
        self.weak_lbl.config(text="WEAK!" if n % 2 == 0 else "")
        x, y = self.winfo_x(), self.winfo_y()
        self.geometry(f"+{x + (6 if n % 2 else -6)}+{y}")
        if n > 0:
            self.after(70, lambda: self.flash_weak(n - 1))
        else:
            self.weak_lbl.config(text="")

    # -- player actions
    def hit_enemy(self, dmg, element, weapon=False):
        """Apply damage, checking for weaknesses and crits."""
        if element == "fire":
            self.burned = True
        if weapon and self.enemy.get("armor"):
            dmg = max(1, dmg - self.enemy["armor"])
            self.write(f"Its armor plating blunts the blow (-{self.enemy['armor']}).")
        if element and element in self.enemy["weak"]:
            dmg *= 2
            self.write(f"WEAKNESS! {dmg} damage!", "weak")
            wt = self.enemy["weak_text"]
            wt = wt.get(element, "") if isinstance(wt, dict) else wt
            if wt:
                self.write(wt, "weak")
            self.flash_weak()
        elif random.randint(1, 100) <= 10:
            dmg = int(dmg * 1.5)
            self.write(f"Critical hit! {dmg} damage!", "crit")
        else:
            self.write(f"You deal {dmg} damage.")
        self.ehp -= dmg
        hurt = sprites(self.enemy.get("hurt_sprite", ""))
        if hurt and self.ehp > 0 and self.enemy.get("trait") == "regen":
            # the Slime stays split while hurt, until it merges back together
            self.sprite.pose = None
            self.sprite.frames = [hurt[0]]
        elif hurt and self.ehp > 0:
            self.sprite.show_pose(hurt[0], 600)
        else:
            self.sprite.blink()

    def attack(self):
        self.lock(True)
        w = self.player.weapon
        self.write(f"You swing your {self.player.equipped}...")
        if random.randint(1, 100) <= 8:
            self.write("You miss!", "bad")
        else:
            self.hit_enemy(BASE_ATK + w["atk"], w["element"], weapon=True)
            # Secret: the Hero Sword sometimes strikes twice. Not mentioned in the shop.
            if (w.get("double_strike") and self.ehp > 0
                    and random.randint(1, 100) <= w["double_strike"]):
                self.write("The Hero Sword blazes with light... it strikes again!", "crit")
                self.hit_enemy(BASE_ATK + w["atk"], w["element"], weapon=True)
        self.after(700, self.after_player)

    def fireball(self):
        if self.player.mp < FIREBALL["mp"]:
            self.write("Not enough MP!", "bad")
            return
        self.lock(True)
        self.player.mp -= FIREBALL["mp"]
        self.write("You cast Fireball!")
        if random.randint(1, 100) <= FIREBALL["hit"]:
            self.hit_enemy(FIREBALL["dmg"], FIREBALL["element"])
        else:
            self.write("The fireball goes wide!", "bad")
        self.after(700, self.after_player)

    def item(self):
        InventoryWindow(self, self.player, self.update_bars, in_battle=True,
                        on_use=self.used_item).wait_window()
        if self.winfo_exists():
            self.grab_set()  # take the modal grab back from the inventory popup

    def used_item(self, text):
        self.lock(True)
        self.write(text)
        self.after(700, self.after_player)

    def flee(self):
        self.lock(True)
        if random.randint(1, 100) <= 50:
            self.write("You got away!")
            self.result = "flee"
            self.after(800, self.close)
        else:
            self.write("Couldn't escape!", "bad")
            self.after(700, self.enemy_turn)

    # -- turn flow
    def after_player(self):
        self.update_bars()
        if self.ehp <= 0:
            self.write(f"The {self.name} is defeated! +{self.enemy['gold']}g, +{self.enemy['xp']} XP",
                       "crit")
            if self.stolen:
                self.write(f"You take back the {self.stolen}g it stole!", "crit")
            self.player.gold += self.enemy["gold"] + self.stolen
            self.player.xp += self.enemy["xp"]
            self.result = "win"
            self.after(1400, self.close)
        else:
            self.after(400, self.enemy_turn)

    def enemy_turn(self):
        # Werewolf twist: at half HP it transforms and starts slashing harder
        if self.is_boss and not self.enraged and self.ehp <= self.enemy["hp"] // 2:
            self.enraged = True
            self.enemy = dict(self.enemy, atk=self.enemy["atk"] + self.enemy.get("enrage_atk", 0))
            self.write("The Werewolf's eyes burn red. It transforms into a frenzy!", "weak")
            play_howl("transform")
        trait = self.enemy.get("trait")
        self.eturns += 1
        if trait == "regen":
            if self.burned:
                self.write("The scorched slime can't pull itself back together!", "crit")
            elif self.ehp < self.enemy["hp"]:
                heal = min(6, self.enemy["hp"] - self.ehp)
                self.ehp += heal
                self.sprite.frames = sprites(self.enemy["sprite"])  # back to idle once merged
                self.sprite.play([sprites(n)[0] for n in self.enemy.get("regen_sprite", [])[1:] if sprites(n)], 450)
                self.write(f"The slime oozes back together (+{heal} HP).")
                self.burned = False
                self.update_bars()
                # let the merge animation finish before it spits
                self.after(1100, lambda: self.winfo_exists() and self.resolve_attack(
                    0, self.enemy.get("attack_sprite")))
                return
            self.burned = False
            self.update_bars()
        elif trait == "steal" and self.player.gold > 0 and random.randint(1, 100) <= 30:
            if random.randint(1, 100) <= 25:
                self.sprite.show_pose(sprites("thief_hurt")[0], 700)
                self.write("The Thief grabs for your coin purse... you slap its hand away!", "crit")
            else:
                amount = min(self.player.gold, random.randint(10, 25))
                self.player.gold -= amount
                self.stolen += amount
                self.sprite.play([sprites("thief_steal")[0], sprites("thief_escape")[0]], 600)
                self.write(f"The Thief snatches {amount}g from your purse! Beat it to get it back.",
                           "weak")
                if random.randint(1, 100) <= THIEF_ESCAPE:
                    self.after(1300, self.thief_escapes)
                    return
            self.lock(False)
            return
        elif trait == "double_bite" and random.randint(1, 100) <= 25:
            self.write("The Wild Dog lunges twice!", "weak")
            bite = self.enemy.get("bite_sprite")
            self.resolve_attack(0, bite, final=False)
            if self.player.hp > 0:
                self.after(700, lambda: self.resolve_attack(0, bite))
            return
        elif trait == "furnace":
            if self.charged:
                self.charged = False
                self.resolve_attack(12, "lunge", "FURNACE LUNGE! The hound slams into you for {dmg}!",
                                    miss=10)
                return
            if self.eturns % 3 == 0:
                self.charged = True
                self.write("The hound's furnace core glows white-hot... it's about to lunge!",
                           "weak")
                self.enemy_pose("charge", 1200)
                self.lock(False)
                return
        bomb = self.enemy.get("bomb")
        if bomb and random.randint(1, 100) <= bomb["chance"]:
            # two-step attack: wind up with the bomb, then throw it
            self.sprite.show_pose(sprites("goblin_bombprep")[0], 900)
            self.write(f"The {self.name} lights a bomb!", "weak")
            self.after(900, lambda: self.resolve_attack(
                bomb["bonus"], "goblin_throw", "BOOM! The bomb explodes for {dmg}!", miss=10))
            return
        if self.enraged:
            self.resolve_attack(0, self.enemy.get("slash_sprite"))
        else:
            self.resolve_attack(0, self.enemy.get("attack_sprite"))

    def enemy_pose(self, name, total_ms=700):
        """Play a pose listed in the enemy's 'poses' (frame numbers of its sprite sheet)."""
        idx = self.enemy.get("poses", {}).get(name)
        frames = self.sprite.frames
        if not idx or not frames:
            return False
        imgs = [frames[i] for i in idx if i < len(frames)]
        self.sprite.play(imgs, max(1, total_ms // len(imgs)))
        return True

    def thief_escapes(self):
        """The Thief runs off with what it stole: the fight ends and the gold is gone."""
        if not self.winfo_exists():
            return
        self.write(f"The Thief bolts into the trees with your {self.stolen}g!", "bad")
        self.result = "escaped"
        run = sprites("thief_escape")
        if run:
            self.sprite.pose = run[0]
        self.sprite.slide_off()
        self.after(1800, self.close)

    def resolve_attack(self, bonus, pose=None, hit_text=None, miss=25, final=True):
        if not self.winfo_exists():
            return
        if isinstance(pose, list):  # a sequence of single-image poses
            imgs = [sprites(n)[0] for n in pose if sprites(n)]
            if imgs:
                self.sprite.play(imgs, 350)
            pose = "seq"
        imgs = sprites(pose) if pose and pose != "seq" else []
        if imgs:
            self.sprite.show_pose(imgs[0], 700)
        elif pose is None or pose == "lunge":
            self.enemy_pose(pose or "attack")
        if random.randint(1, 100) <= miss:
            self.write(f"The {self.name} attacks... and misses!")
        else:
            dmg = self.enemy["atk"] + bonus + random.randint(-2, 3)
            self.player.hp -= dmg
            self.write((hit_text or "The {name} hits you for {dmg}!").format(name=self.name, dmg=dmg),
                       "bad")
        self.update_bars()
        if self.player.hp <= 0:
            self.write("You collapse...", "bad")
            self.result = "lose"
            self.after(1400, self.close)
        elif final:
            self.lock(False)

    def close(self):
        if self.result is None:  # closing the window mid-fight counts as fleeing
            self.result = "flee"
        super().close()


# ------------------------------------------------------------- main game ----
class Game:
    def __init__(self):
        self.root = tk.Tk()
        prepare_howls()
        self.root.title("The Path: Origins - Preview")
        self.root.configure(bg=BG)
        self.root.geometry("560x420")
        self.player = Player()
        self.distance = 0
        self.turns = 0

        tk.Label(self.root, text="THE PATH", bg=BG, fg=ACCENT, font=("Segoe UI", 24, "bold")).pack(
            pady=(16, 0))
        tk.Label(self.root, text="Something waits at the end of the path...", bg=BG, fg=MUTED,
                 font=("Segoe UI", 10, "italic")).pack()

        self.path = tk.Canvas(self.root, width=480, height=50, bg=BG, highlightthickness=0)
        self.path.pack(pady=12)
        self.moon = tk.Label(self.root, bg=BG, fg=ACCENT, font=FONT_B)
        self.moon.pack()
        self.stats = tk.Label(self.root, bg=BG, fg=FG, font=FONT)
        self.stats.pack()
        self.hpbar = Bar(self.root, HP_C, 300)
        self.hpbar.pack(pady=4)
        self.status = tk.Label(self.root, text="You're on the path. What do you do?", bg=BG,
                               fg=FG, font=FONT, wraplength=480)
        self.status.pack(pady=8)

        moves = tk.Frame(self.root, bg=BG)
        moves.pack(pady=4)
        hints = {"Walk": "Safest", "Jog": "50/50", "Run": "Dangerous"}
        for name in MOVES:
            col = tk.Frame(moves, bg=BG)
            col.pack(side="left", padx=8)
            btn(col, name, lambda n=name: self.move(n), width=9).pack()
            tk.Label(col, text=hints[name], bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack()
        btn(self.root, "Inventory", lambda: InventoryWindow(self.root, self.player, self.refresh),
            color=ACCENT, width=12).pack(pady=10)
        self.refresh()

    @property
    def phase(self):
        return min(self.turns // MOVES_PER_PHASE, len(MOON_PHASES) - 1)

    def refresh(self):
        p = self.player
        name, icon = MOON_PHASES[self.phase]
        b = boss_for_phase(self.phase)
        left = MOVES_PER_PHASE - self.turns % MOVES_PER_PHASE
        nxt = "the moon is full!" if self.phase == len(MOON_PHASES) - 1 else f"new phase in {left} move(s)"
        self.moon.config(text=f"{icon} {name} - Werewolf HP {b['hp']}, ATK {b['atk']}  ({nxt})",
                         fg=HP_C if self.phase == len(MOON_PHASES) - 1 else ACCENT)
        self.stats.config(text=f"Gold {p.gold}g   |   XP {p.xp}   |   MP {p.mp}/{p.max_mp}   |   "
                               f"Weapon: {p.equipped}")
        self.hpbar.set(p.hp, p.max_hp, "HP")
        c = self.path
        c.delete("all")
        c.create_line(20, 25, 460, 25, fill=PANEL, width=8, capstyle="round")
        x = 20 + 440 * min(1, self.distance / PATH_LENGTH)
        c.create_line(20, 25, x, 25, fill=ACCENT, width=8, capstyle="round")
        c.create_oval(x - 9, 16, x + 9, 34, fill=FG, outline=ACCENT, width=2)
        c.create_text(470, 25, text=icon, fill=HP_C, font=("Segoe UI Emoji", 16))

    def move(self, name):
        dist, enc, gold, shop = MOVES[name]
        p = self.player
        self.distance += dist
        p.gold += gold
        old_phase = self.phase
        self.turns += 1
        self.status.config(text=f"You {name.lower()} ahead. (+{gold}g)")
        self.refresh()
        if self.phase > old_phase:
            name, icon = MOON_PHASES[self.phase]
            if self.phase == len(MOON_PHASES) - 1:
                play_howl()
            message(self.root, "A New Phase",
                    f"{icon}  {name}\n\nA howl echoes down the path.\nThe Werewolf grows stronger...")

        if random.randint(1, 100) <= shop:
            if ask(self.root, "A Wandering Salesman",
                   "A hooded salesman waves you over.\nLook at his wares?", "Shop", "Keep walking",
                   frames=sprites("salesman_walk")):
                ShopWindow(self.root, p, self.refresh).wait_window()

        if random.randint(1, 100) <= enc:
            names = list(MONSTERS)
            mname = random.choices(names, [MONSTERS[m].get("rarity", 3) for m in names])[0]
            self.fight(mname, MONSTERS[mname])

        if self.distance >= PATH_LENGTH and p.hp > 0:
            name, icon = MOON_PHASES[self.phase]
            message(self.root, "The End of the Path",
                    f"Up ahead there is a figure in the darkness...\n\nIT'S A WEREWOLF!\n"
                    f"{icon} It's a {name} tonight.", "Fight!")
            if self.fight(BOSS["name"], boss_for_phase(self.phase), is_boss=True) == "win":
                message(self.root, "Victory!",
                        "With the end of the path in sight, you trek on to the neighboring "
                        "village.\n\nYou won the Demo!", "Play again")
                self.reset(full=True)

    def fight(self, name, data, is_boss=False):
        w = BattleWindow(self.root, self.player, name, data, is_boss)
        w.wait_window()
        self.refresh()
        if w.result == "lose":
            message(self.root, "Defeated",
                    "You were struck down.\nYou wake up back at the start of the path.\n"
                    "(You keep your gold and gear.)", "Try again")
            self.reset()
        return w.result

    def reset(self, full=False):
        if full:
            self.player = Player()
        self.player.hp, self.player.mp = self.player.max_hp, self.player.max_mp
        self.distance = 0
        self.turns = 0
        self.status.config(text="You're on the path. What do you do?")
        self.refresh()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    Game().run()
