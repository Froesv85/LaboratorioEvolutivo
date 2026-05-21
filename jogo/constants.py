from __future__ import annotations

from typing import List

# Problem constants and defaults
CAPACITY = 35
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
    {"name": "Mochila", "weight": 3, "value": 5},
    {"name": "Binóculo", "weight": 4, "value": 8},
    {"name": "Corda", "weight": 3, "value": 6},
    {"name": "Lanterna", "weight": 3, "value": 7},
    {"name": "Garrafa", "weight": 2, "value": 3},
    {"name": "Tenda", "weight": 8, "value": 10},
    {"name": "Sleeping Bag", "weight": 5, "value": 9},
    {"name": "Acampamento Kit", "weight": 7, "value": 11},
    {"name": "Mapa", "weight": 1, "value": 4},
    {"name": "Apito", "weight": 1, "value": 2},
    {"name": "Fósforos", "weight": 1, "value": 3},
    {"name": "Fita Adesiva", "weight": 1, "value": 2},
    {"name": "Vitaminas", "weight": 2, "value": 5},
    {"name": "Remédios", "weight": 2, "value": 6},
    {"name": "Documentos", "weight": 1, "value": 8},
    {"name": "Telefone", "weight": 3, "value": 7},
]

DEFAULT_POPULATION = 30
DEFAULT_GENERATIONS = 60
DEFAULT_MUTATION = 0.08
# mais agressivos por padrão (ajustados previamente)
DEFAULT_EVAPORATION = 0.42
DEFAULT_PHEROMONE = 2.1
SELECTION_OPTIONS = ["Roleta", "Torneio", "Ranking"]

ANT_NODES = [
    {"name": "Formigueiro", "x": 0, "y": 0},
    {"name": "Folhas", "x": 12, "y": 4},
    {"name": "Sementes", "x": 22, "y": 10},
    {"name": "Frutas", "x": 18, "y": 26},
    {"name": "Água", "x": 4, "y": 24},
    {"name": "Poeira Doce", "x": 30, "y": 3},
    {"name": "Galhos", "x": 26, "y": 21},
    {"name": "Refúgio", "x": 10, "y": 32},
]

DEFAULT_FLOCK_SIZE = 30
DEFAULT_SOCIAL_WEIGHT = 0.70    # c2 social coefficient (0–1 normalizado)
DEFAULT_COGNITIVE_WEIGHT = 0.70 # c1 cognitive coefficient (0–1 normalizado)
DEFAULT_FLIGHT_MUTATION = 0.15  # perturbação aleatória no voo
DEFAULT_INERTIA = 0.72          # inércia w (exploração vs explotação)

THERMAL_ZONES = [
    {"name": "Pico do Trovão",   "x": 12.0, "y": 38.0, "height": 100, "spread": 8.0},
    {"name": "Vale Alto",        "x": 42.0, "y": 42.0, "height": 90,  "spread": 9.0},
    {"name": "Corrente Dourada", "x": 35.0, "y": 15.0, "height": 85,  "spread": 7.0},
    {"name": "Nuvem Quente",     "x": 25.0, "y": 28.0, "height": 80,  "spread": 10.0},
    {"name": "Crista Sul",       "x": 8.0,  "y": 10.0, "height": 70,  "spread": 6.0},
]

__all__ = [
    "CAPACITY",
    "ITEMS",
    "DEFAULT_POPULATION",
    "DEFAULT_GENERATIONS",
    "DEFAULT_MUTATION",
    "DEFAULT_EVAPORATION",
    "DEFAULT_PHEROMONE",
    "SELECTION_OPTIONS",
    "ANT_NODES",
    "DEFAULT_FLOCK_SIZE",
    "DEFAULT_SOCIAL_WEIGHT",
    "DEFAULT_COGNITIVE_WEIGHT",
    "DEFAULT_FLIGHT_MUTATION",
    "DEFAULT_INERTIA",
    "THERMAL_ZONES",
]
