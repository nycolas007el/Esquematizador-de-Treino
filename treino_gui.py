from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from treino_app import (
    GRUPOS_MUSCULARES,
    calcular_progresso_cardio,
    calcular_progresso_series_mensal,
    carregar_dados,
    chave_dia,
    chave_mes,
    chave_semana_iso,
    definir_meta_cardio,
    definir_meta_series_mensal,
    registrar_cardio,
    registrar_series,
    salvar_dados,
)

# Paleta 60% / 30% / 10%: Preto (#0A0A0A), Cinza Grafite (#1E2028), Dourado Brilhante (#FFD700)
BG_APP = "#0A0A0A"        # 60% - Fundo principal (Preto)
BG_SIDEBAR = "#1E2028"    # 30% - Sidebar e superficies secundarias (Cinza Grafite)
BG_CARD = "#1E2028"       # 30% - Cards (Cinza Grafite)
BG_INPUT = "#0A0A0A"      # 60% - Campos de entrada (Preto)
BORDER_COLOR = "#FFD700"  # 10% - Bordas e detalhes (Dourado Brilhante)
TEXT_PRIMARY = "#F8FAFC"  # Texto principal nitido sobre cinza grafite
TEXT_MUTED = "#CBD5E1"    # Texto secundario prata suave
ACCENT = "#FFD700"        # 10% - Botoes e destaques (Dourado Brilhante)
ACCENT_HOVER = "#FFE55C"
SUCCESS = "#10B981"


def _draw_rounded_rect(
    canvas: tk.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    r: float,
    **kwargs: object,
) -> int:
    """Desenha um retangulo com cantos arredondados em um Canvas."""
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


class RoundedCard(tk.Canvas):
    """Card com cantos arredondados e borda sutil."""

    def __init__(
        self,
        parent: tk.Widget,
        bg_outer: str = BG_APP,
        bg_inner: str = BG_CARD,
        border: str = BORDER_COLOR,
        radius: int = 10,
        padx: int = 18,
        pady: int = 16,
    ) -> None:
        super().__init__(parent, bg=bg_outer, highlightthickness=0, bd=0)
        self.bg_inner = bg_inner
        self.border = border
        self.radius = radius
        self.inner = tk.Frame(self, bg=bg_inner, padx=padx, pady=pady)
        self._window_id = self.create_window(0, 0, window=self.inner, anchor="nw")
        self.bind("<Configure>", self._on_resize)
        self.inner.bind("<Configure>", self._on_inner_resize)

    def _on_inner_resize(self, _event: tk.Event) -> None:
        req_w = self.inner.winfo_reqwidth()
        req_h = self.inner.winfo_reqheight()
        if self.winfo_height() < req_h:
            self.configure(height=req_h)
        if self.winfo_width() < req_w:
            self.configure(width=req_w)

    def _on_resize(self, event: tk.Event) -> None:
        w, h = event.width, event.height
        self.delete("bg_shape")
        if w > 12 and h > 12:
            _draw_rounded_rect(
                self,
                2,
                2,
                w - 3,
                h - 3,
                self.radius,
                fill=self.bg_inner,
                outline=self.border,
                width=1.5,
                tags="bg_shape",
            )
            self.tag_lower("bg_shape")
            self.itemconfigure(self._window_id, width=w - 12, height=h - 12)
            self.coords(self._window_id, 6, 6)


class RoundedButton(tk.Canvas):
    """Botao moderno com cantos arredondados e efeito hover."""

    def __init__(
        self,
        parent: tk.Widget,
        text: str,
        command: object,
        bg_outer: str = BG_CARD,
        bg_btn: str = ACCENT,
        bg_hover: str = ACCENT_HOVER,
        fg: str = TEXT_PRIMARY,
        height: int = 40,
        radius: int = 12,
        font: tuple[str, int, str] = ("Segoe UI", 10, "bold"),
    ) -> None:
        super().__init__(
            parent, bg=bg_outer, height=height, highlightthickness=0, bd=0, cursor="hand2"
        )
        self.command = command
        self.bg_btn = bg_btn
        self.bg_hover = bg_hover
        self.fg = fg
        self.radius = radius
        self.text_str = text
        self.font = font
        self._current_bg = bg_btn

        self.bind("<Configure>", self._redraw)
        self.bind("<Enter>", lambda _e: self._set_bg(self.bg_hover))
        self.bind("<Leave>", lambda _e: self._set_bg(self.bg_btn))
        self.bind("<Button-1>", lambda _e: self.command())

    def _set_bg(self, color: str) -> None:
        self._current_bg = color
        self._redraw()

    def _redraw(self, _event: tk.Event | None = None) -> None:
        w = self.winfo_width()
        h = self.winfo_height()
        self.delete("all")
        if w > 4 and h > 4:
            _draw_rounded_rect(
                self, 1, 1, w - 1, h - 1, self.radius, fill=self._current_bg, outline=""
            )
            self.create_text(
                w / 2, h / 2, text=self.text_str, fill=self.fg, font=self.font
            )


class RoundedProgressBar(tk.Canvas):
    """Barra de progresso arredondada."""

    def __init__(
        self,
        parent: tk.Widget,
        percent: float,
        bg_outer: str = BG_CARD,
        track_color: str = BG_INPUT,
        fill_color: str = ACCENT,
        height: int = 12,
    ) -> None:
        super().__init__(parent, bg=bg_outer, height=height, highlightthickness=0, bd=0)
        self.percent = max(0.0, min(100.0, percent))
        self.track_color = track_color
        self.fill_color = fill_color
        self.bind("<Configure>", self._redraw)

    def _draw_pill(self, x1: float, y1: float, x2: float, y2: float, color: str) -> None:
        h = y2 - y1
        if x2 - x1 <= h:
            self.create_oval(x1, y1, x1 + h, y2, fill=color, outline="")
            return
        self.create_oval(x1, y1, x1 + h, y2, fill=color, outline="")
        self.create_oval(x2 - h, y1, x2, y2, fill=color, outline="")
        self.create_rectangle(x1 + h / 2, y1, x2 - h / 2, y2, fill=color, outline="")

    def _redraw(self, _event: tk.Event | None = None) -> None:
        w = self.winfo_width()
        h = self.winfo_height()
        self.delete("all")
        if w > 4 and h > 4:
            self._draw_pill(0, 0, w, h, self.track_color)
            if self.percent > 0:
                fill_w = max(float(h), w * (self.percent / 100.0))
                self._draw_pill(0, 0, min(float(w), fill_w), h, self.fill_color)


class TreinoAppGUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Esquematizador de Treino")
        self.geometry("1140x740")
        self.minsize(980, 640)
        self.configure(bg=BG_APP)

        self.dados = carregar_dados()
        self.data_ref = date.today()
        self.paginas: dict[str, tk.Frame] = {}
        self.botoes_nav: dict[str, RoundedButton] = {}

        self._configurar_estilos()
        self._construir_layout()
        self._mostrar_pagina("dashboard")

    def _configurar_estilos(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Dark.TCombobox",
            fieldbackground=BG_INPUT,
            background=BG_CARD,
            foreground=TEXT_PRIMARY,
            arrowcolor=TEXT_PRIMARY,
        )

    def _construir_layout(self) -> None:
        # Sidebar esquerda
        sidebar_wrap = tk.Frame(self, bg=BG_APP, padx=16, pady=20)
        sidebar_wrap.pack(side=tk.LEFT, fill=tk.Y)

        sidebar_card = RoundedCard(
            sidebar_wrap, bg_outer=BG_APP, bg_inner=BG_SIDEBAR, radius=20, padx=14, pady=20
        )
        sidebar_card.configure(width=220)
        sidebar_card.pack(fill=tk.Y, expand=True)
        sidebar = sidebar_card.inner

        tk.Label(
            sidebar,
            text="ESQUEMATIZADOR",
            font=("Segoe UI", 13, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_SIDEBAR,
        ).pack(anchor="w", padx=6)
        tk.Label(
            sidebar,
            text="Volume & Cardio",
            font=("Segoe UI", 9),
            fg=TEXT_MUTED,
            bg=BG_SIDEBAR,
        ).pack(anchor="w", padx=6, pady=(2, 22))

        nav_itens = [
            ("hoje", "Treino de Hoje"),
            ("dashboard", "Dashboard"),
            ("registrar", "Registrar Treino"),
            ("metas", "Configurar Metas"),
        ]
        for chave, texto in nav_itens:
            btn = RoundedButton(
                sidebar,
                text=texto,
                command=lambda c=chave: self._mostrar_pagina(c),
                bg_outer=BG_SIDEBAR,
                bg_btn=BG_SIDEBAR,
                bg_hover=ACCENT_HOVER,
                height=42,
                radius=12,
            )
            btn.pack(fill=tk.X, pady=4)
            self.botoes_nav[chave] = btn

        rodape = tk.Frame(sidebar, bg=BG_SIDEBAR, pady=10)
        rodape.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Label(
            rodape,
            text=f"Hoje: {self.data_ref.strftime('%d/%m/%Y')}",
            font=("Segoe UI", 9),
            fg=TEXT_MUTED,
            bg=BG_SIDEBAR,
        ).pack(anchor="w", padx=6)

        # Area principal
        self.container = tk.Frame(self, bg=BG_APP)
        self.container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(4, 24), pady=20)

        self._criar_pagina_hoje()
        self._criar_pagina_dashboard()
        self._criar_pagina_registrar()
        self._criar_pagina_metas()

    def _mostrar_pagina(self, chave: str) -> None:
        for nome, frame in self.paginas.items():
            frame.pack_forget()
            btn = self.botoes_nav[nome]
            btn.bg_btn = BG_SIDEBAR
            btn._set_bg(BG_SIDEBAR)

        self.paginas[chave].pack(fill=tk.BOTH, expand=True)
        ativo = self.botoes_nav[chave]
        ativo.bg_btn = ACCENT
        ativo._set_bg(ACCENT)

        if chave == "dashboard":
            self._atualizar_dashboard()

    # ---------------- TREINO DE HOJE ----------------
    def _criar_pagina_hoje(self) -> None:
        frame = tk.Frame(self.container, bg=BG_APP)
        self.paginas["hoje"] = frame

        tk.Label(
            frame,
            text="Treino de Hoje (Upper / Lower 6x)",
            font=("Segoe UI", 20, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_APP,
        ).pack(anchor="w", pady=(0, 14))

        card = RoundedCard(frame, bg_outer=BG_APP, bg_inner=BG_CARD, radius=18)
        card.pack(fill=tk.BOTH, expand=True)

        self.rotinas_6x = {
            "Segunda - Superior A": [
                ("Peito", "Supino Reto + Inclinado", 6),
                ("Costas", "Puxada Frontal + Remada", 6),
                ("Ombro - Anterior", "Desenvolvimento", 2),
                ("Ombro - Lateral", "Elevacao Lateral", 2),
                ("Ombro - Posterior", "Crucifixo Inverso", 2),
                ("Biceps", "Rosca Direta", 3),
                ("Triceps", "Triceps Corda", 3),
                ("Antebraco", "Rosca Punho", 2),
            ],
            "Terca - Inferior A": [
                ("Quadriceps", "Agachamento + Extensora", 9),
                ("Posterior", "Stiff + Mesa Flexora", 9),
                ("Gluteo", "Elevacao Pelvica + Abdutora", 9),
                ("Panturrilha", "Panturrilha em Pe + Sentado", 8),
                ("Abdomem", "Abdominal Supra", 3),
            ],
            "Quarta - Superior B": [
                ("Peito", "Supino Inclinado + Crossover", 6),
                ("Costas", "Remada Baixa + Puxada Triangulo", 6),
                ("Ombro - Anterior", "Desenvolvimento Arnold", 2),
                ("Ombro - Lateral", "Elevacao Lateral Polia", 2),
                ("Ombro - Posterior", "Face Pull", 2),
                ("Biceps", "Rosca Martelo", 3),
                ("Triceps", "Triceps Frances", 3),
                ("Antebraco", "Rosca Inversa", 2),
            ],
            "Quinta - Inferior B": [
                ("Quadriceps", "Leg Press 45 + Extensora", 8),
                ("Posterior", "Terra Romeno + Cadeira Flexora", 8),
                ("Gluteo", "Bulgaro + Coice na Polia", 8),
                ("Panturrilha", "Panturrilha no Leg Press", 7),
                ("Abdomem", "Abdominal Infra", 3),
            ],
            "Sexta - Superior C": [
                ("Peito", "Supino Maquina + Peck Deck", 6),
                ("Costas", "Barra Fixa + Remada Unilateral", 6),
                ("Ombro - Anterior", "Elevacao Frontal", 1),
                ("Ombro - Lateral", "Elevacao Lateral", 1),
                ("Ombro - Posterior", "Crucifixo Inverso", 1),
                ("Biceps", "Rosca Scott", 2),
                ("Triceps", "Triceps Testa", 2),
            ],
            "Sabado - Inferior C": [
                ("Quadriceps", "Hack Machine + Afundo", 8),
                ("Posterior", "Mesa Flexora + Flexora em Pe", 8),
                ("Gluteo", "Elevacao Pelvica + Abdutora", 8),
                ("Panturrilha", "Panturrilha em Pe + Sentado", 7),
                ("Abdomem", "Prancha / Polia", 2),
            ],
        }

        self.hoje_combo = self._campo_combo(card.inner, "Dia da Rotina", list(self.rotinas_6x.keys()))
        self.hoje_combo.bind("<<ComboboxSelected>>", lambda _e: self._render_lista_hoje())

        self.hoje_lista_frame = tk.Frame(card.inner, bg=BG_CARD, pady=10)
        self.hoje_lista_frame.pack(fill=tk.BOTH, expand=True)

        RoundedButton(
            card.inner,
            "Concluir & Registrar Treino de Hoje",
            self._acao_concluir_hoje,
        ).pack(fill=tk.X, pady=(10, 0))
        self._render_lista_hoje()

    def _render_lista_hoje(self) -> None:
        for w in self.hoje_lista_frame.winfo_children():
            w.destroy()
        dia = self.hoje_combo.get()
        for grupo, exercicio, series in self.rotinas_6x.get(dia, []):
            tk.Label(
                self.hoje_lista_frame,
                text=f"• {grupo}: {series} series  ({exercicio})",
                font=("Segoe UI", 10),
                fg=TEXT_PRIMARY,
                bg=BG_CARD,
                anchor="w",
            ).pack(fill=tk.X, pady=3)

    def _mostrar_alerta(self, titulo: str, mensagem: str) -> None:
        """Exibe uma janela flutuante arredondada no tema do app."""
        popup = tk.Toplevel(self)
        popup.overrideredirect(True)
        popup.configure(bg=BG_APP)
        popup.transient(self)
        popup.grab_set()

        card = RoundedCard(popup, bg_outer=BG_APP, bg_inner=BG_CARD, radius=12, padx=22, pady=18)
        card.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            card.inner, text=titulo, font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=BG_CARD
        ).pack(anchor="w")
        tk.Label(
            card.inner, text=mensagem, font=("Segoe UI", 10), fg=TEXT_PRIMARY, bg=BG_CARD, wraplength=280
        ).pack(anchor="w", pady=(6, 14))
        RoundedButton(card.inner, "OK", popup.destroy, height=34, radius=10).pack(fill=tk.X)

        popup.update_idletasks()
        pw, ph = popup.winfo_reqwidth(), popup.winfo_reqheight()
        px = self.winfo_x() + (self.winfo_width() - pw) // 2
        py = self.winfo_y() + (self.winfo_height() - ph) // 2
        popup.geometry(f"{pw}x{ph}+{px}+{py}")

    def _acao_concluir_hoje(self) -> None:
        dia = self.hoje_combo.get()
        hoje_str = chave_dia(self.data_ref)
        for grupo, exercicio, series in self.rotinas_6x.get(dia, []):
            registrar_series(self.dados, hoje_str, grupo, exercicio, series)
        salvar_dados(self.dados)
        self._mostrar_alerta("Sucesso", f"{dia} registrado com sucesso!")

    # ---------------- DASHBOARD ----------------
    def _criar_pagina_dashboard(self) -> None:
        frame = tk.Frame(self.container, bg=BG_APP)
        self.paginas["dashboard"] = frame

        header = tk.Frame(frame, bg=BG_APP)
        header.pack(fill=tk.X, pady=(0, 16))
        tk.Label(
            header,
            text="Visao Geral de Progresso",
            font=("Segoe UI", 20, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_APP,
        ).pack(side=tk.LEFT)
        tk.Label(
            header,
            text=f"Mes: {chave_mes(self.data_ref)}  |  Semana: {chave_semana_iso(self.data_ref)}",
            font=("Segoe UI", 10),
            fg=TEXT_MUTED,
            bg=BG_APP,
        ).pack(side=tk.RIGHT, pady=6)

        self.cardio_row = tk.Frame(frame, bg=BG_APP)
        self.cardio_row.pack(fill=tk.X, pady=(0, 18))

        tk.Label(
            frame,
            text="Volume Mensal de Series por Grupo Muscular",
            font=("Segoe UI", 13, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_APP,
        ).pack(anchor="w", pady=(0, 10))

        card_lista = RoundedCard(frame, bg_outer=BG_APP, bg_inner=BG_CARD, radius=18, padx=14, pady=12)
        card_lista.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(card_lista.inner, bg=BG_CARD, highlightthickness=0)
        scrollbar = ttk.Scrollbar(card_lista.inner, orient="vertical", command=canvas.yview)
        self.lista_series_frame = tk.Frame(canvas, bg=BG_CARD)

        self.lista_series_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.create_window((0, 0), window=self.lista_series_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _atualizar_dashboard(self) -> None:
        for w in self.cardio_row.winfo_children():
            w.destroy()

        resumo_cardio = calcular_progresso_cardio(self.dados, self.data_ref)
        unidade = self.dados["metas_cardio"].get("unidade", "minutos")
        niveis = [
            ("diaria", "Cardio Diario"),
            ("semanal", "Cardio Semanal"),
            ("mensal", "Cardio Mensal"),
        ]
        for idx, (nivel, titulo) in enumerate(niveis):
            info = resumo_cardio[nivel]
            card = RoundedCard(self.cardio_row, bg_outer=BG_APP, bg_inner=BG_CARD, radius=16, padx=16, pady=14)
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 10, 0))
            self.cardio_row.columnconfigure(idx, weight=1)

            tk.Label(
                card.inner, text=titulo, font=("Segoe UI", 10, "bold"), fg=TEXT_MUTED, bg=BG_CARD
            ).pack(anchor="w")
            tk.Label(
                card.inner,
                text=f"{info['realizado']} / {info['meta']} {unidade}",
                font=("Segoe UI", 16, "bold"),
                fg=TEXT_PRIMARY,
                bg=BG_CARD,
            ).pack(anchor="w", pady=(6, 10))

            RoundedProgressBar(card.inner, float(info["percentual"])).pack(fill=tk.X)
            tk.Label(
                card.inner,
                text=f"{info['percentual']}% concluido ({info['periodo']})",
                font=("Segoe UI", 9),
                fg=TEXT_MUTED,
                bg=BG_CARD,
            ).pack(anchor="w", pady=(8, 0))

        for w in self.lista_series_frame.winfo_children():
            w.destroy()

        resumo_series = calcular_progresso_series_mensal(
            self.dados, chave_mes(self.data_ref)
        )
        for grupo in GRUPOS_MUSCULARES:
            info = resumo_series[grupo]
            linha = tk.Frame(self.lista_series_frame, bg=BG_CARD, pady=7, padx=8)
            linha.pack(fill=tk.X)

            tk.Label(
                linha,
                text=grupo,
                font=("Segoe UI", 10, "bold"),
                fg=TEXT_PRIMARY,
                bg=BG_CARD,
                width=20,
                anchor="w",
            ).pack(side=tk.LEFT)

            pb = RoundedProgressBar(linha, float(info["percentual"]), height=11)
            pb.configure(width=340)
            pb.pack(side=tk.LEFT, padx=12)

            cor_pct = SUCCESS if float(info["percentual"]) >= 100 else TEXT_MUTED
            tk.Label(
                linha,
                text=f"{info['realizado']} / {info['meta']} series ({info['percentual']}%)",
                font=("Segoe UI", 10),
                fg=cor_pct,
                bg=BG_CARD,
                width=26,
                anchor="e",
            ).pack(side=tk.RIGHT)

    # ---------------- REGISTRAR ----------------
    def _criar_pagina_registrar(self) -> None:
        frame = tk.Frame(self.container, bg=BG_APP)
        self.paginas["registrar"] = frame

        tk.Label(
            frame,
            text="Registrar Treino",
            font=("Segoe UI", 20, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_APP,
        ).pack(anchor="w", pady=(0, 16))

        grid = tk.Frame(frame, bg=BG_APP)
        grid.pack(fill=tk.BOTH, expand=True)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        card_s = RoundedCard(grid, bg_outer=BG_APP, bg_inner=BG_CARD, radius=18)
        card_s.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(
            card_s.inner,
            text="Registrar Series",
            font=("Segoe UI", 13, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        ).pack(anchor="w", pady=(0, 12))

        self.reg_s_data = self._campo_texto(card_s.inner, "Data (YYYY-MM-DD)", chave_dia(self.data_ref))
        self.reg_s_grupo = self._campo_combo(card_s.inner, "Grupo Muscular", GRUPOS_MUSCULARES)
        self.reg_s_exercicio = self._campo_texto(card_s.inner, "Exercicio", "")
        self.reg_s_qtd = self._campo_texto(card_s.inner, "Quantidade de Series", "4")

        RoundedButton(card_s.inner, "Salvar Series", self._acao_registrar_series).pack(
            fill=tk.X, pady=(16, 0)
        )

        card_c = RoundedCard(grid, bg_outer=BG_APP, bg_inner=BG_CARD, radius=18)
        card_c.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        tk.Label(
            card_c.inner,
            text="Registrar Cardio",
            font=("Segoe UI", 13, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        ).pack(anchor="w", pady=(0, 12))

        self.reg_c_data = self._campo_texto(card_c.inner, "Data (YYYY-MM-DD)", chave_dia(self.data_ref))
        self.reg_c_tipo = self._campo_texto(card_c.inner, "Tipo (ex: Corrida, Bike)", "Corrida")
        self.reg_c_valor = self._campo_texto(card_c.inner, "Duracao / Valor", "30")

        RoundedButton(card_c.inner, "Salvar Cardio", self._acao_registrar_cardio).pack(
            fill=tk.X, pady=(16, 0)
        )

    def _acao_registrar_series(self) -> None:
        try:
            registrar_series(
                self.dados,
                self.reg_s_data.get().strip(),
                self.reg_s_grupo.get().strip(),
                self.reg_s_exercicio.get().strip() or "Exercicio",
                int(self.reg_s_qtd.get().strip()),
            )
            salvar_dados(self.dados)
            self._mostrar_alerta("Sucesso", "Series registradas com sucesso!")
            self.reg_s_exercicio.delete(0, tk.END)
        except ValueError as err:
            self._mostrar_alerta("Erro", str(err))

    def _acao_registrar_cardio(self) -> None:
        try:
            registrar_cardio(
                self.dados,
                self.reg_c_data.get().strip(),
                self.reg_c_tipo.get().strip() or "Cardio",
                float(self.reg_c_valor.get().strip()),
            )
            salvar_dados(self.dados)
            self._mostrar_alerta("Sucesso", "Cardio registrado com sucesso!")
        except ValueError as err:
            self._mostrar_alerta("Erro", str(err))

    # ---------------- METAS ----------------
    def _criar_pagina_metas(self) -> None:
        frame = tk.Frame(self.container, bg=BG_APP)
        self.paginas["metas"] = frame

        tk.Label(
            frame,
            text="Configurar Metas",
            font=("Segoe UI", 20, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_APP,
        ).pack(anchor="w", pady=(0, 16))

        grid = tk.Frame(frame, bg=BG_APP)
        grid.pack(fill=tk.BOTH, expand=True)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        card_ms = RoundedCard(grid, bg_outer=BG_APP, bg_inner=BG_CARD, radius=18)
        card_ms.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(
            card_ms.inner,
            text="Meta Mensal de Series",
            font=("Segoe UI", 13, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        ).pack(anchor="w", pady=(0, 12))

        self.meta_s_mes = self._campo_texto(card_ms.inner, "Mes (YYYY-MM)", chave_mes(self.data_ref))
        self.meta_s_grupo = self._campo_combo(card_ms.inner, "Grupo Muscular", GRUPOS_MUSCULARES)
        self.meta_s_valor = self._campo_texto(card_ms.inner, "Meta de Series no Mes", "40")

        RoundedButton(card_ms.inner, "Salvar Meta de Series", self._acao_meta_series).pack(
            fill=tk.X, pady=(16, 0)
        )

        card_mc = RoundedCard(grid, bg_outer=BG_APP, bg_inner=BG_CARD, radius=18)
        card_mc.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        tk.Label(
            card_mc.inner,
            text="Meta de Cardio",
            font=("Segoe UI", 13, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        ).pack(anchor="w", pady=(0, 12))

        self.meta_c_nivel = self._campo_combo(card_mc.inner, "Nivel", ["diaria", "semanal", "mensal"])
        self.meta_c_periodo = self._campo_texto(
            card_mc.inner, "Periodo (YYYY-MM-DD, YYYY-Www ou YYYY-MM)", chave_dia(self.data_ref)
        )
        self.meta_c_valor = self._campo_texto(card_mc.inner, "Meta (minutos/sessoes)", "30")

        RoundedButton(card_mc.inner, "Salvar Meta de Cardio", self._acao_meta_cardio).pack(
            fill=tk.X, pady=(16, 0)
        )

    def _acao_meta_series(self) -> None:
        try:
            definir_meta_series_mensal(
                self.dados,
                self.meta_s_mes.get().strip(),
                self.meta_s_grupo.get().strip(),
                int(self.meta_s_valor.get().strip()),
            )
            salvar_dados(self.dados)
            self._mostrar_alerta("Sucesso", "Meta mensal de series salva!")
        except ValueError as err:
            self._mostrar_alerta("Erro", str(err))

    def _acao_meta_cardio(self) -> None:
        try:
            definir_meta_cardio(
                self.dados,
                self.meta_c_nivel.get().strip(),
                self.meta_c_periodo.get().strip(),
                float(self.meta_c_valor.get().strip()),
            )
            salvar_dados(self.dados)
            self._mostrar_alerta("Sucesso", "Meta de cardio salva!")
        except ValueError as err:
            self._mostrar_alerta("Erro", str(err))

    # ---------------- HELPERS DE UI ----------------
    def _campo_texto(self, parent: tk.Widget, label: str, valor_inicial: str) -> tk.Entry:
        tk.Label(parent, text=label, font=("Segoe UI", 9), fg=TEXT_MUTED, bg=BG_CARD).pack(
            anchor="w", pady=(6, 2)
        )
        entry = tk.Entry(
            parent,
            font=("Segoe UI", 10),
            bg=BG_INPUT,
            fg=TEXT_PRIMARY,
            insertbackground=TEXT_PRIMARY,
            relief=tk.FLAT,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        entry.insert(0, valor_inicial)
        entry.pack(fill=tk.X, ipady=6)
        return entry

    def _campo_combo(
        self, parent: tk.Widget, label: str, opcoes: list[str]
    ) -> ttk.Combobox:
        tk.Label(parent, text=label, font=("Segoe UI", 9), fg=TEXT_MUTED, bg=BG_CARD).pack(
            anchor="w", pady=(6, 2)
        )
        combo = ttk.Combobox(parent, values=opcoes, state="readonly", style="Dark.TCombobox")
        combo.current(0)
        combo.pack(fill=tk.X, ipady=4)
        return combo


if __name__ == "__main__":
    app = TreinoAppGUI()
    app.mainloop()
