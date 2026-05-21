from __future__ import annotations

import random
import sqlite3
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

try:
    from PIL import Image, ImageTk
except ImportError:  # Pillow is optional at runtime, but recommended for the cover.
    Image = None
    ImageTk = None


BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
DB_PATH = BASE_DIR / "jogo_mochila.db"

CAPACITY = 22
ITEMS = [
    {"name": "Caneta", "weight": 1, "value": 3},
    {"name": "Lupa", "weight": 2, "value": 6},
    {"name": "Botas", "weight": 5, "value": 8},
    {"name": "Chinelo", "weight": 2, "value": 2},
    {"name": "Camiseta", "weight": 2, "value": 4},
    {"name": "Caderno", "weight": 4, "value": 7},
    {"name": "Lapis", "weight": 1, "value": 3},
    {"name": "Borracha", "weight": 1, "value": 2},
    {"name": "Bussola", "weight": 2, "value": 6},
    {"name": "Martelo", "weight": 6, "value": 7},
    {"name": "Faca", "weight": 3, "value": 7},
    {"name": "Tesoura", "weight": 2, "value": 5},
    {"name": "Chapeu", "weight": 2, "value": 4},
    {"name": "Casaco", "weight": 6, "value": 9},
]

DEFAULT_POPULATION = 30
DEFAULT_GENERATIONS = 60
DEFAULT_MUTATION = 0.08
SELECTION_OPTIONS = ["Roleta", "Torneio", "Ranking"]


@dataclass
class RunResult:
    chromosome: list[int]
    fitness: int
    weight: int
    selected_items: list[dict]
    history: list[int]
    elapsed_ms: int
    processing_cost: int
    score: int
    mutation_rate: float
    population_size: int
    generations: int
    selection_model: str


class GameDatabase:
    def __init__(self, db_path: Path) -> None:
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id INTEGER NOT NULL,
                player_name TEXT NOT NULL,
                score INTEGER NOT NULL,
                fitness INTEGER NOT NULL,
                weight INTEGER NOT NULL,
                capacity INTEGER NOT NULL,
                elapsed_ms INTEGER NOT NULL,
                processing_cost INTEGER NOT NULL,
                population_size INTEGER NOT NULL,
                generations INTEGER NOT NULL,
                mutation_rate REAL NOT NULL,
                selection_model TEXT NOT NULL,
                selected_items TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (player_id) REFERENCES players(id)
            )
            """
        )
        self.conn.commit()

    def get_or_create_player(self, name: str) -> tuple[int, str]:
        normalized = name.strip()
        row = self.conn.execute(
            "SELECT id, name FROM players WHERE lower(name) = lower(?)",
            (normalized,),
        ).fetchone()
        if row:
            return int(row["id"]), str(row["name"])

        now = datetime.now().isoformat(timespec="seconds")
        cursor = self.conn.execute(
            "INSERT INTO players (name, created_at) VALUES (?, ?)",
            (normalized, now),
        )
        self.conn.commit()
        return int(cursor.lastrowid), normalized

    def save_score(self, player_id: int, player_name: str, result: RunResult) -> None:
        now = datetime.now().isoformat(timespec="seconds")
        selected_text = ", ".join(item["name"] for item in result.selected_items)
        self.conn.execute(
            """
            INSERT INTO scores (
                player_id, player_name, score, fitness, weight, capacity,
                elapsed_ms, processing_cost, population_size, generations,
                mutation_rate, selection_model, selected_items, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                player_id,
                player_name,
                result.score,
                result.fitness,
                result.weight,
                CAPACITY,
                result.elapsed_ms,
                result.processing_cost,
                result.population_size,
                result.generations,
                result.mutation_rate,
                result.selection_model,
                selected_text,
                now,
            ),
        )
        self.conn.commit()

    def top_scores(self, limit: int = 10) -> list[sqlite3.Row]:
        query = """
            SELECT player_name, score, fitness, weight, elapsed_ms, selection_model, created_at
            FROM scores
            ORDER BY score DESC, fitness DESC, elapsed_ms ASC
            LIMIT ?
        """
        return list(self.conn.execute(query, (limit,)).fetchall())


class GeneticKnapsack:
    def __init__(self, items: list[dict], capacity: int) -> None:
        self.items = items
        self.capacity = capacity
        self.chromosome_length = len(items)

    def fitness(self, chromosome: list[int]) -> int:
        total_weight = sum(item["weight"] for item, gene in zip(self.items, chromosome) if gene)
        total_value = sum(item["value"] for item, gene in zip(self.items, chromosome) if gene)
        if total_weight > self.capacity:
            return 0
        return total_value

    def weight_value(self, chromosome: list[int]) -> tuple[int, int]:
        total_weight = sum(item["weight"] for item, gene in zip(self.items, chromosome) if gene)
        total_value = sum(item["value"] for item, gene in zip(self.items, chromosome) if gene)
        return total_weight, total_value

    def generate_population(self, size: int) -> list[list[int]]:
        return [[random.randint(0, 1) for _ in range(self.chromosome_length)] for _ in range(size)]

    def crossover(self, parent_a: list[int], parent_b: list[int]) -> tuple[list[int], list[int]]:
        if self.chromosome_length < 2:
            return parent_a[:], parent_b[:]
        pivot = random.randint(1, self.chromosome_length - 1)
        return (
            parent_a[:pivot] + parent_b[pivot:],
            parent_b[:pivot] + parent_a[pivot:],
        )

    def mutate(self, chromosome: list[int], mutation_rate: float) -> None:
        for index in range(self.chromosome_length):
            if random.random() < mutation_rate:
                chromosome[index] = 1 - chromosome[index]

    def select(self, population: list[list[int]], fitnesses: list[int], model: str) -> list[int]:
        model = model.lower()
        if model == "torneio":
            return self._select_tournament(population, fitnesses)
        if model == "ranking":
            return self._select_rank(population, fitnesses)
        return self._select_roulette(population, fitnesses)

    def _select_roulette(self, population: list[list[int]], fitnesses: list[int]) -> list[int]:
        total = sum(fitnesses)
        if total <= 0:
            return random.choice(population)
        point = random.uniform(0, total)
        cumulative = 0
        for chromosome, fitness in zip(population, fitnesses):
            cumulative += fitness
            if cumulative >= point:
                return chromosome
        return population[-1]

    def _select_tournament(self, population: list[list[int]], fitnesses: list[int], size: int = 3) -> list[int]:
        sample_size = min(size, len(population))
        candidates = random.sample(list(range(len(population))), sample_size)
        winner_index = max(candidates, key=lambda index: fitnesses[index])
        return population[winner_index]

    def _select_rank(self, population: list[list[int]], fitnesses: list[int]) -> list[int]:
        ranked = sorted(zip(population, fitnesses), key=lambda pair: pair[1])
        chromosomes = [chromosome for chromosome, _ in ranked]
        weights = list(range(1, len(chromosomes) + 1))
        return random.choices(chromosomes, weights=weights, k=1)[0]

    def run(
        self,
        population_size: int,
        generations: int,
        mutation_rate: float,
        selection_model: str,
    ) -> RunResult:
        population_size = max(2, int(population_size))
        generations = max(1, int(generations))
        mutation_rate = max(0.0, min(1.0, float(mutation_rate)))

        start = time.perf_counter()
        population = self.generate_population(population_size)
        history: list[int] = []
        best_chromosome = population[0][:]
        best_fitness = -1

        for _ in range(generations):
            fitnesses = [self.fitness(chromosome) for chromosome in population]
            generation_best_index = max(range(len(population)), key=lambda index: fitnesses[index])
            generation_best = population[generation_best_index][:]
            generation_best_fitness = fitnesses[generation_best_index]
            history.append(generation_best_fitness)

            if generation_best_fitness > best_fitness:
                best_chromosome = generation_best[:]
                best_fitness = generation_best_fitness

            next_population = [generation_best]
            while len(next_population) < population_size:
                parent_a = self.select(population, fitnesses, selection_model)
                parent_b = self.select(population, fitnesses, selection_model)
                child_a, child_b = self.crossover(parent_a[:], parent_b[:])
                self.mutate(child_a, mutation_rate)
                self.mutate(child_b, mutation_rate)
                next_population.extend([child_a, child_b])
            population = next_population[:population_size]

        elapsed_ms = int((time.perf_counter() - start) * 1000)
        total_weight, total_value = self.weight_value(best_chromosome)
        processing_cost = generations * population_size * len(self.items)
        capacity_bonus = 250 if total_weight == self.capacity else 0
        score = max(
            0,
            int((best_fitness * 1000 + capacity_bonus) / (1 + (processing_cost / 120) + (elapsed_ms / 1500))),
        )

        selected_items = [item for item, gene in zip(self.items, best_chromosome) if gene]
        return RunResult(
            chromosome=best_chromosome,
            fitness=total_value if total_weight <= self.capacity else 0,
            weight=total_weight,
            selected_items=selected_items,
            history=history,
            elapsed_ms=elapsed_ms,
            processing_cost=processing_cost,
            score=score,
            mutation_rate=mutation_rate,
            population_size=population_size,
            generations=generations,
            selection_model=selection_model,
        )


class CoverPanel(ttk.Frame):
    def __init__(self, master: tk.Widget) -> None:
        super().__init__(master)
        self.configure(style="Cover.TFrame")
        self.image_label = ttk.Label(self, style="CoverImage.TLabel")
        self.image_label.pack(fill="both", expand=True)
        self.photo = None
        self._load_cover()

    def _load_cover(self) -> None:
        candidate_files = [
            ASSETS_DIR / "capa.png",
            ASSETS_DIR / "capa.jpg",
            ASSETS_DIR / "capa.jpeg",
            ASSETS_DIR / "capa.webp",
        ]
        for path in candidate_files:
            if path.exists() and Image is not None and ImageTk is not None:
                image = Image.open(path)
                image = image.resize((520, 330), Image.LANCZOS)
                self.photo = ImageTk.PhotoImage(image)
                self.image_label.configure(image=self.photo, text="")
                return

        self.image_label.configure(
            text=(
                "Mochila Evolutiva\n"
                "\n"
                "Coloque a capa em assets/capa.jpg\n"
                "ou assets/capa.png para exibir a imagem do Darwin."
            ),
            anchor="center",
            justify="center",
            padding=18,
            style="FallbackCover.TLabel",
        )


class HomeFrame(ttk.Frame):
    def __init__(self, master: tk.Widget, app: "KnapsackApp") -> None:
        super().__init__(master, style="Page.TFrame")
        self.app = app

        wrapper = ttk.Frame(self, style="Page.TFrame", padding=20)
        wrapper.pack(fill="both", expand=True)

        left = ttk.Frame(wrapper, style="Panel.TFrame")
        left.pack(side="left", fill="both", expand=True, padx=(0, 14))

        right = ttk.Frame(wrapper, style="Panel.TFrame", padding=20)
        right.pack(side="right", fill="y")

        cover = CoverPanel(left)
        cover.pack(fill="both", expand=True, padx=18, pady=18)

        title_box = ttk.Frame(right, style="Panel.TFrame")
        title_box.pack(fill="x", pady=(0, 16))

        ttk.Label(
            title_box,
            text="Mochila Evolutiva",
            style="Title.TLabel",
            justify="left",
        ).pack(anchor="w")
        ttk.Label(
            title_box,
            text="O desafio de Darwin",
            style="Subtitle.TLabel",
            justify="left",
        ).pack(anchor="w", pady=(4, 0))

        ttk.Label(
            right,
            text=(
                "Teste diferentes taxas de mutação, tamanhos de população, "
                "gerações e modelos de seleção para encontrar a melhor combinação."
            ),
            wraplength=320,
            style="Body.TLabel",
            justify="left",
        ).pack(anchor="w", pady=(0, 18))

        form = ttk.Frame(right, style="Panel.TFrame")
        form.pack(fill="x", pady=(0, 10))

        ttk.Label(form, text="Cadastrar jogador", style="Section.TLabel").pack(anchor="w")
        ttk.Label(form, text="Nome", style="Field.TLabel").pack(anchor="w", pady=(12, 4))
        self.player_name = tk.StringVar()
        ttk.Entry(form, textvariable=self.player_name, width=28).pack(anchor="w", fill="x")

        ttk.Label(form, text="Dica: a mesma pessoa pode voltar e tentar superar o próprio score.",
                  style="Hint.TLabel", wraplength=320, justify="left").pack(anchor="w", pady=(10, 0))

        ttk.Button(right, text="Cadastrar e jogar", style="Accent.TButton", command=self._start_game).pack(
            anchor="w", pady=(18, 12), fill="x"
        )

        leaderboard_label = ttk.Label(right, text="Top scores", style="Section.TLabel")
        leaderboard_label.pack(anchor="w", pady=(10, 6))

        self.leaderboard = ttk.Treeview(
            right,
            columns=("player", "score"),
            show="headings",
            height=8,
        )
        self.leaderboard.heading("player", text="Jogador")
        self.leaderboard.heading("score", text="Score")
        self.leaderboard.column("player", width=180, anchor="w")
        self.leaderboard.column("score", width=70, anchor="e")
        self.leaderboard.pack(fill="both", expand=False)

    def refresh_leaderboard(self) -> None:
        for row in self.leaderboard.get_children():
            self.leaderboard.delete(row)
        for record in self.app.database.top_scores(8):
            self.leaderboard.insert("", "end", values=(record["player_name"], record["score"]))

    def _start_game(self) -> None:
        name = self.player_name.get().strip()
        if not name:
            messagebox.showwarning("Cadastro", "Informe o nome do jogador para continuar.")
            return
        self.app.set_player(name)
        self.app.show_frame("game")


class GameFrame(ttk.Frame):
    def __init__(self, master: tk.Widget, app: "KnapsackApp") -> None:
        super().__init__(master, style="Page.TFrame")
        self.app = app

        outer = ttk.Frame(self, style="Page.TFrame", padding=18)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer, style="Panel.TFrame", padding=16)
        header.pack(fill="x", pady=(0, 14))

        self.player_label = ttk.Label(header, text="Jogador: -", style="Subtitle.TLabel")
        self.player_label.pack(side="left")

        ttk.Button(header, text="Voltar", command=lambda: app.show_frame("home")).pack(side="right")

        body = ttk.Frame(outer, style="Page.TFrame")
        body.pack(fill="both", expand=True)

        left = ttk.Frame(body, style="Panel.TFrame", padding=16)
        left.pack(side="left", fill="y", padx=(0, 14))

        middle = ttk.Frame(body, style="Panel.TFrame", padding=16)
        middle.pack(side="left", fill="both", expand=True, padx=(0, 14))

        right = ttk.Frame(body, style="Panel.TFrame", padding=16)
        right.pack(side="right", fill="both", expand=True)

        ttk.Label(left, text="Parâmetros do AG", style="Section.TLabel").pack(anchor="w")
        ttk.Label(left, text="População", style="Field.TLabel").pack(anchor="w", pady=(12, 4))
        self.population = tk.IntVar(value=DEFAULT_POPULATION)
        ttk.Spinbox(left, from_=2, to=500, textvariable=self.population, width=12).pack(anchor="w")

        ttk.Label(left, text="Gerações", style="Field.TLabel").pack(anchor="w", pady=(12, 4))
        self.generations = tk.IntVar(value=DEFAULT_GENERATIONS)
        ttk.Spinbox(left, from_=1, to=1000, textvariable=self.generations, width=12).pack(anchor="w")

        ttk.Label(left, text="Taxa de mutação", style="Field.TLabel").pack(anchor="w", pady=(12, 4))
        self.mutation = tk.DoubleVar(value=DEFAULT_MUTATION)
        ttk.Scale(left, from_=0.0, to=0.5, variable=self.mutation, orient="horizontal").pack(fill="x")
        self.mutation_value = ttk.Label(left, text="0.08", style="Hint.TLabel")
        self.mutation_value.pack(anchor="w", pady=(4, 0))
        self.mutation.trace_add("write", self._sync_mutation_label)

        ttk.Label(left, text="Seleção", style="Field.TLabel").pack(anchor="w", pady=(12, 4))
        self.selection = tk.StringVar(value=SELECTION_OPTIONS[0])
        ttk.Combobox(left, textvariable=self.selection, values=SELECTION_OPTIONS, state="readonly", width=14).pack(
            anchor="w"
        )

        ttk.Label(left, text="Capacidade da mochila", style="Field.TLabel").pack(anchor="w", pady=(12, 4))
        ttk.Label(left, text=str(CAPACITY), style="Body.TLabel").pack(anchor="w")

        ttk.Button(left, text="Executar AG", style="Accent.TButton", command=self.run_algorithm).pack(
            anchor="w", pady=(18, 0), fill="x"
        )

        ttk.Label(middle, text="Itens disponíveis", style="Section.TLabel").pack(anchor="w")
        self.items_tree = ttk.Treeview(
            middle,
            columns=("item", "weight", "value"),
            show="headings",
            height=14,
        )
        self.items_tree.heading("item", text="Item")
        self.items_tree.heading("weight", text="Peso")
        self.items_tree.heading("value", text="Valor")
        self.items_tree.column("item", width=200, anchor="w")
        self.items_tree.column("weight", width=80, anchor="center")
        self.items_tree.column("value", width=80, anchor="center")
        self.items_tree.pack(fill="both", expand=True, pady=(10, 0))

        ttk.Label(middle, text="Evolução do melhor fitness", style="Section.TLabel").pack(anchor="w", pady=(14, 6))
        self.chart = tk.Canvas(middle, width=520, height=220, bg="#efe4d4", highlightthickness=0)
        self.chart.pack(fill="x", expand=False)

        ttk.Label(right, text="Resultado", style="Section.TLabel").pack(anchor="w")
        self.result_text = tk.StringVar(value="Execute o AG para ver o melhor cromossomo.")
        ttk.Label(right, textvariable=self.result_text, style="Body.TLabel", wraplength=360, justify="left").pack(
            anchor="w", pady=(10, 10)
        )

        ttk.Label(right, text="Itens escolhidos", style="Field.TLabel").pack(anchor="w")
        self.selected_tree = ttk.Treeview(
            right,
            columns=("item", "weight", "value"),
            show="headings",
            height=8,
        )
        self.selected_tree.heading("item", text="Item")
        self.selected_tree.heading("weight", text="Peso")
        self.selected_tree.heading("value", text="Valor")
        self.selected_tree.column("item", width=180, anchor="w")
        self.selected_tree.column("weight", width=70, anchor="center")
        self.selected_tree.column("value", width=70, anchor="center")
        self.selected_tree.pack(fill="both", expand=False, pady=(6, 14))

        ttk.Label(right, text="Ranking salvo no banco", style="Field.TLabel").pack(anchor="w")
        self.score_tree = ttk.Treeview(
            right,
            columns=("player", "score", "fitness", "time"),
            show="headings",
            height=8,
        )
        for col, text, width in (
            ("player", "Jogador", 140),
            ("score", "Score", 70),
            ("fitness", "Fitness", 70),
            ("time", "Tempo ms", 80),
        ):
            self.score_tree.heading(col, text=text)
            self.score_tree.column(col, width=width, anchor="center" if col != "player" else "w")
        self.score_tree.pack(fill="both", expand=True)

        self._populate_items()

    def _sync_mutation_label(self, *_: object) -> None:
        self.mutation_value.configure(text=f"{self.mutation.get():.2f}")

    def _populate_items(self) -> None:
        for row in self.items_tree.get_children():
            self.items_tree.delete(row)
        for item in ITEMS:
            self.items_tree.insert("", "end", values=(item["name"], item["weight"], item["value"]))

    def refresh_player(self) -> None:
        self.player_label.configure(text=f"Jogador: {self.app.player_name or '-'}")

    def run_algorithm(self) -> None:
        if not self.app.player_name:
            messagebox.showwarning("Cadastro", "Cadastre um jogador antes de iniciar.")
            return

        solver = GeneticKnapsack(ITEMS, CAPACITY)
        result = solver.run(
            population_size=self.population.get(),
            generations=self.generations.get(),
            mutation_rate=self.mutation.get(),
            selection_model=self.selection.get(),
        )

        player_id, player_name = self.app.database.get_or_create_player(self.app.player_name)
        self.app.database.save_score(player_id, player_name, result)

        self.result_text.set(
            " | ".join(
                [
                    f"Melhor fitness: {result.fitness}",
                    f"Peso: {result.weight}/{CAPACITY}",
                    f"Score: {result.score}",
                    f"Tempo: {result.elapsed_ms} ms",
                    f"Custo: {result.processing_cost}",
                    f"Seleção: {result.selection_model}",
                ]
            )
        )

        for row in self.selected_tree.get_children():
            self.selected_tree.delete(row)
        for item in result.selected_items:
            self.selected_tree.insert("", "end", values=(item["name"], item["weight"], item["value"]))

        self._draw_chart(result.history)
        self._refresh_scores()
        self.app.home_frame.refresh_leaderboard()

    def _draw_chart(self, history: list[int]) -> None:
        self.chart.delete("all")
        width = int(self.chart.winfo_width() or 520)
        height = int(self.chart.winfo_height() or 220)
        self.chart.create_rectangle(30, 20, width - 20, height - 30, outline="#a67845")
        self.chart.create_text(50, 14, text="Fitness", anchor="w", fill="#5b442d", font=("Segoe UI", 9, "bold"))

        if not history:
            self.chart.create_text(width / 2, height / 2, text="Sem dados ainda.", fill="#5b442d")
            return

        max_value = max(history)
        min_value = min(history)
        span = max(1, max_value - min_value)
        left_margin = 40
        right_margin = 20
        top_margin = 25
        bottom_margin = 35
        usable_width = max(1, width - left_margin - right_margin)
        usable_height = max(1, height - top_margin - bottom_margin)
        points: list[tuple[float, float]] = []
        for index, value in enumerate(history):
            x = left_margin + (usable_width * index / max(1, len(history) - 1))
            y = top_margin + usable_height - ((value - min_value) / span) * usable_height
            points.append((x, y))

        for index in range(1, len(points)):
            self.chart.create_line(points[index - 1], points[index], fill="#6c4d2a", width=3)

        for x, y in points:
            self.chart.create_oval(x - 3, y - 3, x + 3, y + 3, fill="#c48b2c", outline="")

        self.chart.create_text(
            width - 30,
            height - 18,
            text=f"{history[-1]}",
            anchor="e",
            fill="#5b442d",
            font=("Segoe UI", 9, "bold"),
        )

    def _refresh_scores(self) -> None:
        for row in self.score_tree.get_children():
            self.score_tree.delete(row)
        for record in self.app.database.top_scores(8):
            self.score_tree.insert(
                "",
                "end",
                values=(
                    record["player_name"],
                    record["score"],
                    record["fitness"],
                    record["elapsed_ms"],
                ),
            )


class KnapsackApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Mochila Evolutiva - O Desafio de Darwin")
        self.geometry("1360x860")
        self.minsize(1240, 780)

        self.database = GameDatabase(DB_PATH)
        self.player_name: str = ""

        self._setup_style()

        container = ttk.Frame(self, style="Root.TFrame")
        container.pack(fill="both", expand=True)

        self.frames: dict[str, ttk.Frame] = {}
        self.home_frame = HomeFrame(container, self)
        self.game_frame = GameFrame(container, self)
        self.frames["home"] = self.home_frame
        self.frames["game"] = self.game_frame

        for frame in self.frames.values():
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.show_frame("home")

    def _setup_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Root.TFrame", background="#251b14")
        style.configure("Page.TFrame", background="#251b14")
        style.configure("Panel.TFrame", background="#f2e8d8")
        style.configure("Cover.TFrame", background="#3c2c21")
        style.configure("CoverImage.TLabel", background="#3c2c21", foreground="#f4e7c8", font=("Segoe UI", 12))
        style.configure("FallbackCover.TLabel", background="#3c2c21", foreground="#f4e7c8", font=("Georgia", 18, "bold"))
        style.configure("Title.TLabel", background="#f2e8d8", foreground="#392516", font=("Georgia", 28, "bold"))
        style.configure("Subtitle.TLabel", background="#f2e8d8", foreground="#6d4f35", font=("Georgia", 16, "bold"))
        style.configure("Section.TLabel", background="#f2e8d8", foreground="#392516", font=("Segoe UI", 13, "bold"))
        style.configure("Field.TLabel", background="#f2e8d8", foreground="#5f4733", font=("Segoe UI", 10, "bold"))
        style.configure("Body.TLabel", background="#f2e8d8", foreground="#4c3828", font=("Segoe UI", 10))
        style.configure("Hint.TLabel", background="#f2e8d8", foreground="#806651", font=("Segoe UI", 9, "italic"))
        style.configure("Accent.TButton", background="#a46f29", foreground="#ffffff", font=("Segoe UI", 10, "bold"), padding=8)
        style.map(
            "Accent.TButton",
            background=[("active", "#bf8836"), ("pressed", "#83561f")],
        )

        style.configure("Treeview", rowheight=24, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def set_player(self, name: str) -> None:
        self.player_name = name.strip()
        self.game_frame.refresh_player()

    def show_frame(self, name: str) -> None:
        frame = self.frames[name]
        frame.tkraise()
        if name == "home":
            self.home_frame.refresh_leaderboard()
        else:
            self.game_frame.refresh_player()
            self.game_frame._refresh_scores()


def main() -> None:
    app = KnapsackApp()
    app.mainloop()


if __name__ == "__main__":
    main()