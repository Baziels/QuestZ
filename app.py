import sys, threading, queue
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import engine, library

BG = "#0e131e"
PANEL = "#192232"
WHITE = "#f6f8ff"
MUTED = "#adbbcf"
GOLD = "#ffb537"
GREEN = "#63dfbc"
MODES = [
    ("1", "Completo", "Rank Z, trajes completos e prévia compacta"),
    ("5", "Detalhado", "Mesmas recompensas, com cada peça na lista"),
    ("4", "Clássico", "Rank Z e recompensas com sorteio de peças"),
    ("2", "Só chances", "Chance de 100% com as condições originais"),
]


def main():
    app = tk.Tk()
    app.title("Quest Z   /   Xenoverse 1")
    app.iconbitmap(str(Path(__file__).with_name("quest.ico")))
    app.configure(bg=BG)
    app.resizable(False, False)
    app.tk.call("tk", "scaling", 4 / 3)
    folder = library.detect()
    mode = tk.StringVar(value="1")
    results = queue.Queue()
    busy = False

    def label(parent, text, size=10, color=WHITE, bg=BG, bold=False):
        return tk.Label(
            parent,
            text=text,
            fg=color,
            bg=bg,
            font=("Segoe UI", size, "bold" if bold else "normal"),
            bd=0,
            anchor="w",
        )

    def button(parent, text, cmd, primary=False):
        return tk.Button(
            parent,
            text=text,
            command=cmd,
            cursor="hand2",
            bg=GOLD if primary else PANEL,
            fg=BG if primary else WHITE,
            activebackground="#ffcf75" if primary else "#30405a",
            activeforeground=BG if primary else WHITE,
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            pady=10,
            disabledforeground="#717d90",
        )

    hero = tk.Canvas(
        app, width=740, height=127, bg="#192436", bd=0, highlightthickness=0
    )
    hero.pack()
    for x in range(395, 760, 19):
        hero.create_line(x, 127, x + 96, 0, fill="#233149", width=2)
    for x, col in [(550, "#674a2c"), (564, "#b87725"), (578, GOLD)]:
        hero.create_polygon(
            x,
            0,
            x + 170,
            0,
            x + 148,
            38,
            x + 44,
            94,
            x + 133,
            94,
            x + 111,
            127,
            x - 55,
            127,
            x - 35,
            93,
            x + 67,
            35,
            x - 22,
            35,
            fill=col,
        )
    hero.create_text(
        32,
        24,
        text="XENOVERSE  1     /     MISSÕES PARALELAS",
        anchor="w",
        fill=GOLD,
        font=("Segoe UI", 9, "bold"),
    )
    hero.create_text(
        29,
        68,
        text="QUEST Z",
        font=("Segoe UI Black", 34, "bold italic"),
        anchor="w",
        fill=WHITE,
    )
    hero.create_text(
        33,
        106,
        text="Windows   •   Jogo 1.08   •   Uso offline",
        anchor="w",
        fill=MUTED,
        font=("Segoe UI", 10),
    )
    body = tk.Frame(app, bg=BG)
    body.pack(fill="x", padx=32, pady=(17, 20))

    def choose():
        nonlocal folder
        value = filedialog.askdirectory(
            title="Selecione a pasta que contém DBXV.exe", parent=app
        )
        if not value:
            return
        if not library.valid(Path(value)):
            messagebox.showerror(
                "Pasta inválida", "Selecione a pasta com DBXV.exe e data2.cpk."
            )
            return
        folder = Path(value)
        try:
            library.SETTINGS.parent.mkdir(exist_ok=True, parents=True)
            library.SETTINGS.write_text(value, encoding="utf8")
        except OSError:
            messagebox.showwarning(
                "Preferência", "A pasta será usada apenas nesta sessão."
            )
        refresh()
        status.config(text="Pasta selecionada. Escolha um modo.", fg=MUTED)

    top = tk.Frame(body, bg=BG)
    top.pack(fill="x")
    browse = button(top, "  Escolher pasta  ", choose)
    browse.pack(side="right")
    label(top, "INSTALAÇÃO", 9, MUTED, bold=True).pack(anchor="w")
    path = label(top, "", 10)
    path.pack(anchor="w", pady=(3, 0))
    label(body, "MODO DE RECOMPENSA", 9, MUTED, bold=True).pack(
        anchor="w", pady=(18, 7)
    )
    cards = []

    def refresh():
        name = str(folder) if folder else "Localize o Xenoverse para começar"
        path.config(text=name if len(name) < 66 else "…" + name[-64:])
        for key, card, title, desc, dot in cards:
            active = key == mode.get()
            bg = "#2e2922" if active else PANEL
            card.config(bg=bg, highlightbackground=GOLD if active else "#253144")
            title.config(bg=bg, fg=GOLD if active else WHITE)
            desc.config(bg=bg)
            dot.config(bg=bg, fg=GOLD if active else MUTED, text="●" if active else "○")
        for w in [browse, start, restore]:
            w.config(
                state="disabled" if busy or (not folder and w != browse) else "normal"
            )

    def select(key):
        if not busy:
            mode.set(key)
            refresh()

    for key, name, info in MODES:
        card = tk.Frame(body, highlightthickness=1, cursor="hand2", height=53)
        card.pack(fill="x", pady=(0, 6))
        card.pack_propagate(False)
        dot = label(card, "", 15)
        dot.pack(side="left", padx=(15, 12))
        title = label(card, name, 11, bold=True)
        title.config(width=14)
        title.pack(side="left")
        desc = label(card, info, 10, MUTED)
        desc.pack(side="left")
        for w in (card, title, desc, dot):
            w.bind("<Button-1>", lambda e, k=key: select(k))
        cards.append((key, card, title, desc, dot))

    def perform(key):
        nonlocal busy
        if busy or not folder:
            return
        busy = True
        refresh()
        status.config(text="Aguardando o jogo e verificando as missões…", fg=GOLD)

        def worker():
            try:
                engine.run(folder, key)
                name = dict((k, n) for k, n, _ in MODES).get(key)
                results.put(
                    (
                        GREEN,
                        (
                            f"Modo {name} aplicado nesta sessão."
                            if name
                            else "Valores originais restaurados nesta sessão."
                        ),
                    )
                )
            except Exception as e:
                results.put(("#ff998b", str(e)))

        threading.Thread(target=worker).start()
        app.after(120, poll)

    def poll():
        nonlocal busy
        if results.empty():
            app.after(120, poll)
            return
        color, msg = results.get()
        busy = False
        refresh()
        status.config(text=msg, fg=color)

    status = label(
        body,
        "Pronto para aplicar. Se o jogo estiver fechado, a Steam será aberta.",
        10,
        MUTED,
    )
    status.config(wraplength=665, justify="left")
    status.pack(anchor="w", pady=(9, 12))
    actions = tk.Frame(body, bg=BG)
    actions.pack(fill="x")
    restore = button(actions, "Restaurar originais", lambda: perform("3"))
    restore.pack(side="right", ipadx=22, padx=(12, 0))
    start = button(actions, "Aplicar modo", lambda: perform(mode.get()), True)
    start.pack(side="left", fill="x", expand=True)
    label(
        body,
        "Aplique fora de combate. Fechar o jogo encerra o efeito do mod.",
        9,
        MUTED,
    ).pack(side="left", pady=(12, 0))
    label(body, "baziels   •   v1.0.0", 10, GOLD, bold=True).pack(side="right", pady=(12, 0))
    app.protocol(
        "WM_DELETE_WINDOW",
        lambda: (
            messagebox.showinfo("Quest Z", "Aguarde a operação terminar.")
            if busy
            else app.destroy()
        ),
    )
    refresh()
    app.mainloop()


if __name__ == "__main__":
    main()
