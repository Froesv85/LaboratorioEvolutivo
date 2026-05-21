from __future__ import annotations

import random
import math
import time
from dataclasses import dataclass, field
from typing import List

from jogo.constants import (
    CAPACITY,
    ITEMS,
    ANT_NODES,
    DEFAULT_MUTATION,
    DEFAULT_INERTIA,
    DEFAULT_COGNITIVE_WEIGHT,
    THERMAL_ZONES,
)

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
    mode: str = "knapsack"
    evaporation_rate: float = 0.0
    pheromone_intensity: float = 0.0
    route_steps: list[dict] = field(default_factory=list)
    route_text: str = ""
    distance: int = 0
    convergence_iter: int = 0
    quality_pct: float = 0.0
    inertia_weight: float = 0.0
    cognitive_weight: float = 0.0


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
            mode="knapsack",
        )


class AntColonyOptimizer:
    def __init__(self, nodes: list[dict]) -> None:
        self.nodes = nodes
        self.node_count = len(nodes)
        self.distances = self._build_distance_matrix(nodes)

    def _build_distance_matrix(self, nodes: list[dict]) -> list[list[int]]:
        matrix: list[list[int]] = []
        for left in nodes:
            row: list[int] = []
            for right in nodes:
                distance = math.dist((left["x"], left["y"]), (right["x"], right["y"]))
                row.append(max(1, int(round(distance))))
            matrix.append(row)
        return matrix

    def _route_distance(self, route: list[int]) -> int:
        total = 0
        for current, nxt in zip(route, route[1:]):
            total += self.distances[current][nxt]
        return total

    def _choose_next(
        self,
        current: int,
        candidates: list[int],
        pheromone: list[list[float]],
        alpha: float,
        beta: float,
    ) -> int:
        weights = []
        for candidate in candidates:
            trail = pheromone[current][candidate] ** alpha
            visibility = (1 / self.distances[current][candidate]) ** beta
            weights.append(max(1e-6, trail * visibility))
        return random.choices(candidates, weights=weights, k=1)[0]

    def run(
        self,
        population_size: int,
        generations: int,
        evaporation_rate: float,
        pheromone_intensity: float,
        selection_model: str,
    ) -> RunResult:
        population_size = max(2, int(population_size))
        generations = max(1, int(generations))
        evaporation_rate = max(0.05, min(0.9, float(evaporation_rate)))
        pheromone_intensity = max(0.1, float(pheromone_intensity))

        alpha = 1.0
        beta = 3.0
        model = selection_model.lower()
        if model == "torneio":
            alpha = 1.25
            beta = 3.5
        elif model == "ranking":
            alpha = 1.4
            beta = 4.0

        start = time.perf_counter()
        pheromone = [[1.0 for _ in range(self.node_count)] for _ in range(self.node_count)]
        best_route = list(range(self.node_count)) + [0]
        best_distance = self._route_distance(best_route)
        history: list[int] = []

        for _ in range(generations):
            routes: list[list[int]] = []
            distances: list[int] = []

            for _ in range(population_size):
                route = [0]
                unvisited = list(range(1, self.node_count))
                current = 0
                while unvisited:
                    next_node = self._choose_next(current, unvisited, pheromone, alpha, beta)
                    route.append(next_node)
                    unvisited.remove(next_node)
                    current = next_node
                route.append(0)

                distance = self._route_distance(route)
                routes.append(route)
                distances.append(distance)

                if distance < best_distance:
                    best_route = route[:]
                    best_distance = distance

            for i in range(self.node_count):
                for j in range(self.node_count):
                    pheromone[i][j] = max(0.05, pheromone[i][j] * (1 - evaporation_rate))

            for route, distance in zip(routes, distances):
                deposit = pheromone_intensity / max(1, distance)
                for current, nxt in zip(route, route[1:]):
                    pheromone[current][nxt] += deposit
                    pheromone[nxt][current] += deposit

            history.append(best_distance)

        elapsed_ms = int((time.perf_counter() - start) * 1000)
        fitness = max(1, int(10000 / max(1, best_distance)))
        processing_cost = generations * population_size * self.node_count
        score = max(0, int((fitness * 1000) / (1 + (processing_cost / 120) + (elapsed_ms / 1500))))

        route_nodes = [self.nodes[index]["name"] for index in best_route]
        selected_items = [{"name": node_name, "weight": idx, "value": 1} for idx, node_name in enumerate(route_nodes)]
        route_steps = []
        for current, nxt in zip(best_route, best_route[1:]):
            route_steps.append(
                {
                    "from": self.nodes[current]["name"],
                    "to": self.nodes[nxt]["name"],
                    "distance": self.distances[current][nxt],
                }
            )

        return RunResult(
            chromosome=best_route,
            fitness=fitness,
            weight=best_distance,
            selected_items=selected_items,
            history=history,
            elapsed_ms=elapsed_ms,
            processing_cost=processing_cost,
            score=score,
            mutation_rate=evaporation_rate,
            population_size=population_size,
            generations=generations,
            selection_model=selection_model,
            mode="ants",
            evaporation_rate=evaporation_rate,
            pheromone_intensity=pheromone_intensity,
            route_steps=route_steps,
            route_text=" -> ".join(route_nodes),
            distance=best_distance,
        )


class BirdFlockOptimizer:
    """PSO (Particle Swarm Optimization) — bando de pássaros buscando correntes térmicas."""

    LO = 0.0
    HI = 50.0

    def __init__(self, thermals: list[dict]) -> None:
        self.thermals = thermals

    def _altitude(self, x: float, y: float) -> float:
        total = 0.0
        for zone in self.thermals:
            dist_sq = (x - zone["x"]) ** 2 + (y - zone["y"]) ** 2
            total += zone["height"] * math.exp(-dist_sq / (2.0 * zone["spread"] ** 2))
        return total

    def run(
        self,
        flock_size: int,
        generations: int,
        social_weight: float,
        flight_mutation: float,
        selection_model: str,
        inertia_weight: float = DEFAULT_INERTIA,
        cognitive_weight: float = DEFAULT_COGNITIVE_WEIGHT,
    ) -> RunResult:
        flock_size = max(2, int(flock_size))
        generations = max(1, int(generations))
        social_weight = max(0.0, min(1.0, float(social_weight)))
        cognitive_weight = max(0.0, min(1.0, float(cognitive_weight)))
        flight_mutation = max(0.0, min(0.5, float(flight_mutation)))
        inertia_weight = max(0.30, min(0.95, float(inertia_weight)))

        # c1 e c2 são agora configuráveis independentemente
        c1 = 2.05 * cognitive_weight         # cognitivo (memória individual)
        c2 = 2.05 * social_weight            # social (inteligência coletiva)
        w_base = inertia_weight

        # Topologia PSO baseada na estratégia de seleção:
        # "Roleta"  → gbest global (todos compartilham o melhor global)
        # "Torneio" → lbest anel  (cada pássaro segue o melhor de 3 vizinhos)
        # "Ranking" → inércia adaptativa (w decresce de 0.9→0.4 ao longo do voo)
        model = selection_model.lower()
        topology = "global"
        if model == "torneio":
            topology = "ring"
        elif model == "ranking":
            topology = "adaptive"

        start = time.perf_counter()
        lo, hi = self.LO, self.HI

        positions = [[random.uniform(lo, hi), random.uniform(lo, hi)] for _ in range(flock_size)]
        velocities = [[random.uniform(-3.0, 3.0), random.uniform(-3.0, 3.0)] for _ in range(flock_size)]
        pbest_pos = [pos[:] for pos in positions]
        pbest_fit = [self._altitude(p[0], p[1]) for p in positions]

        gbest_idx = max(range(flock_size), key=lambda i: pbest_fit[i])
        gbest_pos = pbest_pos[gbest_idx][:]
        gbest_fit = pbest_fit[gbest_idx]

        history: list[int] = []
        no_improve = 0
        convergence_iter = generations  # geração em que o gbest parou de melhorar

        for gen_idx in range(generations):
            # Inércia adaptativa: diminui linearmente de w_start até w_end
            if topology == "adaptive":
                w_start = min(0.9, w_base + 0.18)
                w_end = max(0.4, w_base - 0.22)
                w = w_start - (w_start - w_end) * (gen_idx / max(1, generations - 1))
            else:
                w = w_base

            # Topologia anel: cada pássaro usa o melhor local (3 vizinhos)
            if topology == "ring":
                local_best = []
                for i in range(flock_size):
                    neighbors = [(i - 1) % flock_size, i, (i + 1) % flock_size]
                    best_n = max(neighbors, key=lambda k: pbest_fit[k])
                    local_best.append(pbest_pos[best_n][:])
            else:
                local_best = [gbest_pos] * flock_size

            prev_gbest = gbest_fit

            for i in range(flock_size):
                r1 = random.random()
                r2 = random.random()
                for d in range(2):
                    cog = c1 * r1 * (pbest_pos[i][d] - positions[i][d])
                    soc = c2 * r2 * (local_best[i][d] - positions[i][d])
                    velocities[i][d] = w * velocities[i][d] + cog + soc
                    if flight_mutation > 0.0 and random.random() < flight_mutation:
                        velocities[i][d] += random.gauss(0, 1.5)
                    velocities[i][d] = max(-6.0, min(6.0, velocities[i][d]))
                    positions[i][d] = max(lo, min(hi, positions[i][d] + velocities[i][d]))

                fit = self._altitude(positions[i][0], positions[i][1])
                if fit > pbest_fit[i]:
                    pbest_fit[i] = fit
                    pbest_pos[i] = positions[i][:]
                if fit > gbest_fit:
                    gbest_fit = fit
                    gbest_pos = positions[i][:]

            history.append(int(gbest_fit))

            # Rastreia convergência: quantas gerações sem melhora no gbest
            if gbest_fit > prev_gbest + 0.01:
                no_improve = 0
            else:
                no_improve += 1
                if no_improve >= 10 and convergence_iter == generations:
                    convergence_iter = gen_idx + 1

        elapsed_ms = int((time.perf_counter() - start) * 1000)
        fitness = int(gbest_fit)
        processing_cost = generations * flock_size * len(self.thermals)

        # ── Score melhorado ──────────────────────────────────────────────────
        # quality: quão perto o bando chegou do melhor centro de térmica
        thermal_center_max = max(self._altitude(z["x"], z["y"]) for z in self.thermals)
        quality = min(1.0, gbest_fit / max(1.0, thermal_center_max))

        # peak_bonus: bônus se convergiu na térmica mais alta (análogo ao
        # bônus de peso exato da Mochila)
        top_thermal = max(self.thermals, key=lambda z: z["height"])
        dist_sq_top = (
            (gbest_pos[0] - top_thermal["x"]) ** 2
            + (gbest_pos[1] - top_thermal["y"]) ** 2
        )
        peak_bonus = 500 if dist_sq_top <= top_thermal["spread"] ** 2 else 0

        score = max(
            0,
            int(
                (quality * fitness * 1000 + peak_bonus)
                / (1 + (processing_cost / 120) + (elapsed_ms / 1500))
            ),
        )

        # Térmica mais próxima do melhor ponto encontrado
        closest_zone = min(
            self.thermals,
            key=lambda z: (z["x"] - gbest_pos[0]) ** 2 + (z["y"] - gbest_pos[1]) ** 2,
        )

        # Ranking de térmicas por altitude real no centro delas
        sorted_thermals = sorted(
            self.thermals, key=lambda z: self._altitude(z["x"], z["y"]), reverse=True
        )
        selected_items = [
            {"name": z["name"], "weight": int(z["x"]), "value": int(self._altitude(z["x"], z["y"]))}
            for z in sorted_thermals
        ]

        route_steps = [
            {"from": z["name"], "to": f"{int(self._altitude(z['x'], z['y']))}", "distance": int(z["height"])}
            for z in sorted_thermals
        ]

        return RunResult(
            chromosome=[int(gbest_pos[0] * 100), int(gbest_pos[1] * 100)],
            fitness=fitness,
            weight=0,
            selected_items=selected_items,
            history=history,
            elapsed_ms=elapsed_ms,
            processing_cost=processing_cost,
            score=score,
            mutation_rate=flight_mutation,
            population_size=flock_size,
            generations=generations,
            selection_model=selection_model,
            mode="birds",
            evaporation_rate=social_weight,
            pheromone_intensity=c2,
            route_text=f"{closest_zone['name']} ({gbest_pos[0]:.1f}, {gbest_pos[1]:.1f})",
            route_steps=route_steps,
            distance=fitness,
            convergence_iter=convergence_iter,
            quality_pct=round(quality * 100, 1),
            inertia_weight=inertia_weight,
            cognitive_weight=cognitive_weight,
        )
