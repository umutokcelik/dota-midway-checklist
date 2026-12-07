"""Dota 2 Antique Items checklist - small always-on-top tracker.

Double-click to run (uses pythonw, no console). Progress is saved to state.json.
Icons come from the Dota 2 Fandom wiki (dota2.fandom.com).
"""
import json
import os
import tkinter as tk

BASE = os.path.dirname(os.path.abspath(__file__))
ICON_DIR = os.path.join(BASE, "icons")
STATE_FILE = os.path.join(BASE, "state.json")

# (display name, icon file) for ingredients
R = ("Recipe", "recipe")
ITEMS = [
    ("Khanda", "khanda", [("Phylactery", "phylactery"), ("Crystalys", "crystalys")]),
    ("Dagon 6", "dagon_5", [("Dagon 5", "dagon_5"), R]),
    ("Timeless Relic", "timeless_relic", [("Fairy's Trinket", "fairy_s_trinket"), ("Mystic Staff", "mystic_staff"), R]),
    ("Force Boots", "force_boots", [("Force Staff", "force_staff"), ("Brown Boots", "boots_of_speed"), ("Aether Lens", "aether_lens")]),
    ("Ballista", "ballista", [("Ench. Quiver", "enchanted_quiver"), ("Dragon Lance", "dragon_lance")]),
    ("Elven Tunic", "elven_tunic", [("Wolf Pelt", "wolf_pelt"), ("Hyperstone", "hyperstone"), ("Tal. of Evasion", "talisman_of_evasion"), R]),
    ("Prince's Knife", "prince_s_knife", [("Mage Slayer", "mage_slayer"), ("Falcon Blade", "falcon_blade")]),
    ("Treads of Ermacor", "treads_of_ermacor", [("Power Treads", "power_treads"), ("Vambrace", "vambrace")]),
    ("Minotaur Horn", "minotaur_horn", [("Vanguard", "vanguard"), ("Wind Lace", "wind_lace"), ("Sange", "sange"), R]),
    ("Giant's Ring", "giant_s_ring", [("Ring of Health", "ring_of_health"), ("Reaver", "reaver"), ("Ogre Axe", "ogre_axe"), R]),
    ("Havoc Hammer", "havoc_hammer", [("Reaver", "reaver"), ("Chasm Stone", None), ("Mithril Hammer", "mithril_hammer")]),
    ("Paladin's Sword", "paladin_sword", [("Vampire Fangs", "vampire_fangs"), ("Sange", "sange")]),
    ("Penta-Edge Sword", "penta_edged_sword", [("Broom Handle", "broom_handle"), ("Sacred Relic", "sacred_relic"), ("Broadsword", "broadsword"), R]),
    ("Spell Prism", "spell_prism", [("Quick. Charm", "quickening_charm"), ("Ultimate Orb", "ultimate_orb")]),
    ("Telescope", "telescope", [("Aether Lens", "aether_lens"), ("Keen Optic", "keen_optic"), ("Ultimate Orb", "ultimate_orb")]),
    ("Book of the Dead", "book_of_the_dead", [("Necronomicon 3", "necronomicon_3"), R]),
    ("Vambrace", "vambrace", [("Null/Wraith/Bracer", "null_talisman"), ("Null/Wraith/Bracer", "wraith_band"), R]),
    ("Trickster Cape", "trickster_cloak", [("Solar Crest", "solar_crest"), ("Glimmer Cape", "glimmer_cape")]),
    ("Wand of Brine", "wand_of_brine", [("Kaya", "kaya"), ("Mystic Staff", "mystic_staff")]),
    ("Watcher's Gaze", "watcher_s_gaze", [("Desolator", "desolator"), ("Helm of Iron Will", "helm_of_iron_will")]),
    ("Slippers of the Abyss", "slippers_of_the_abyss", [("Mask", "morbid_mask"), ("Phase Boots", "phase_boots"), ("Tal. of Evasion", "talisman_of_evasion"), R]),
]

BG = "#14161a"
ROW_BG = "#1d2026"
ROW_BG_DONE = "#17251b"
FG = "#e6e6e6"
DIM = "#8a8f98"
GOLD = "#d9a441"
GREEN = "#5fbf6a"


def load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


class App:
    def __init__(self, root):
        self.root = root
        st = load_state()
        self.done = {name: tk.BooleanVar(value=name in st.get("done", [])) for name, _, _ in ITEMS}
        self.topmost = tk.BooleanVar(value=st.get("topmost", True))
        self.hide_done = tk.BooleanVar(value=st.get("hide_done", False))
        self._img_cache = {}

        root.title("Antique Items")
        root.configure(bg=BG)
        root.geometry(st.get("geometry", "560x760"))
        root.minsize(380, 200)
        root.protocol("WM_DELETE_WINDOW", self.on_close)

        # --- header ---
        top = tk.Frame(root, bg=BG)
        top.pack(fill="x", padx=8, pady=(8, 4))
        self.progress = tk.Label(top, bg=BG, fg=GOLD, font=("Segoe UI", 13, "bold"))
        self.progress.pack(side="left")
        for text, var, cmd in (("Always on top", self.topmost, self.apply_topmost),
                               ("Hide completed", self.hide_done, self.refresh)):
            tk.Checkbutton(top, text=text, variable=var, command=cmd, bg=BG, fg=FG,
                           selectcolor="#2a2e36", activebackground=BG, activeforeground=FG,
                           font=("Segoe UI", 9), bd=0, highlightthickness=0).pack(side="right", padx=4)

        # --- scrollable list ---
        wrap = tk.Frame(root, bg=BG)
        wrap.pack(fill="both", expand=True, padx=(8, 0), pady=(0, 8))
        self.canvas = tk.Canvas(wrap, bg=BG, highlightthickness=0, bd=0)
        sb = tk.Scrollbar(wrap, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=BG)
        win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(win, width=e.width - 6))
        root.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-e.delta / 120), "units"))

        self.rows = [self.build_row(*item) for item in ITEMS]
        self.apply_topmost()
        self.refresh()

    def icon(self, key, height):
        if key is None:
            return None
        ck = (key, height)
        if ck not in self._img_cache:
            path = os.path.join(ICON_DIR, key + ".png")
            if not os.path.exists(path):
                self._img_cache[ck] = None
            else:
                img = tk.PhotoImage(file=path)
                # scale to roughly `height` px tall using integer zoom/subsample
                h = img.height()
                if h > height:
                    best = min(((z, s) for z in range(1, 5) for s in range(1, 9) if h * z / s <= height),
                               key=lambda zs: height - h * zs[0] / zs[1])
                    if best[0] > 1:
                        img = img.zoom(best[0])
                    img = img.subsample(best[1])
                self._img_cache[ck] = img
        return self._img_cache[ck]

    def build_row(self, name, icon_key, parts):
        var = self.done[name]
        row = tk.Frame(self.inner, bg=ROW_BG, padx=6, pady=4)
        widgets = [row]

        cb = tk.Checkbutton(row, variable=var, command=self.refresh, bg=ROW_BG, activebackground=ROW_BG,
                            selectcolor="#2a2e36", bd=0, highlightthickness=0)
        cb.pack(side="left")
        widgets.append(cb)

        img = self.icon(icon_key, 40)
        ic = tk.Label(row, image=img, bg=ROW_BG) if img else tk.Label(row, text="?", width=6, bg=ROW_BG, fg=DIM)
        ic.pack(side="left", padx=(2, 6))
        title = tk.Label(row, text=name, bg=ROW_BG, fg=FG, font=("Segoe UI", 10, "bold"), anchor="w")
        title.pack(side="left")
        widgets += [ic, title]

        # ingredients on the right
        right = tk.Frame(row, bg=ROW_BG)
        right.pack(side="right")
        widgets.append(right)
        for i, (pname, pkey) in enumerate(parts):
            if i:
                plus = tk.Label(right, text="+", bg=ROW_BG, fg=DIM, font=("Segoe UI", 9))
                plus.pack(side="left", padx=1)
                widgets.append(plus)
            cell = tk.Frame(right, bg=ROW_BG)
            cell.pack(side="left")
            pimg = self.icon(pkey, 26)
            if pimg:
                pl = tk.Label(cell, image=pimg, bg=ROW_BG)
            else:
                pl = tk.Label(cell, text=pname.split()[0][:6], bg="#2a2e36", fg=FG, width=5, height=1,
                              font=("Segoe UI", 9))
            pl.pack()
            tl = tk.Label(cell, text=pname, bg=ROW_BG, fg=DIM, font=("Segoe UI", 9))
            tl.pack()
            widgets += [cell, pl, tl]

        # clicking anywhere on the row (except the checkbox) toggles too
        def toggle(_e=None):
            var.set(not var.get())
            self.refresh()
        for w in widgets:
            if w is not cb:
                w.bind("<Button-1>", toggle)
        return name, row, widgets, title

    def refresh(self):
        count = sum(v.get() for v in self.done.values())
        self.progress.config(text=f"Antiques  {count}/{len(ITEMS)}", fg=GREEN if count == len(ITEMS) else GOLD)
        for name, row, widgets, title in self.rows:
            done = self.done[name].get()
            row.pack_forget()
            if done and self.hide_done.get():
                continue
            bg = ROW_BG_DONE if done else ROW_BG
            for w in widgets:
                try:
                    w.configure(bg=bg)
                    if isinstance(w, tk.Checkbutton):
                        w.configure(activebackground=bg)
                except tk.TclError:
                    pass
            title.configure(fg=GREEN if done else FG,
                            font=("Segoe UI", 10, "bold overstrike" if done else "bold"))
            row.pack(fill="x", pady=2, padx=(0, 4))
        self.save()

    def apply_topmost(self):
        self.root.attributes("-topmost", self.topmost.get())
        self.save()

    def save(self):
        data = {
            "done": [n for n, v in self.done.items() if v.get()],
            "topmost": self.topmost.get(),
            "hide_done": self.hide_done.get(),
            "geometry": self.root.geometry(),
        }
        try:
            with open(STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=1)
        except OSError:
            pass

    def on_close(self):
        self.save()
        self.root.destroy()


if __name__ == "__main__":
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    App(root)
    root.mainloop()
