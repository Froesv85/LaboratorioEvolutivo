from __future__ import annotations

import hashlib
import os
from pathlib import Path
from flask import Flask, jsonify, redirect, render_template, request, send_from_directory, session, url_for

from jogo.constants import (
    ITEMS,
    CAPACITY,
    DEFAULT_POPULATION,
    DEFAULT_GENERATIONS,
    DEFAULT_MUTATION,
    DEFAULT_EVAPORATION,
    DEFAULT_PHEROMONE,
    SELECTION_OPTIONS,
    ANT_NODES,
    THERMAL_ZONES,
    DEFAULT_FLOCK_SIZE,
    DEFAULT_SOCIAL_WEIGHT,
    DEFAULT_COGNITIVE_WEIGHT,
    DEFAULT_FLIGHT_MUTATION,
    DEFAULT_INERTIA,
)
from jogo.solvers import GeneticKnapsack, AntColonyOptimizer, BirdFlockOptimizer
from jogo.db import GameDatabase

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"
DB_PATH = BASE_DIR / "jogo_mochila.db"
app = Flask(__name__, template_folder=str(TEMPLATES_DIR), static_folder=str(STATIC_DIR))
app.secret_key = os.environ.get("FLASK_SECRET", "jogo_mochila_evolutivo_2025")
database = GameDatabase(str(DB_PATH))

ADMIN_USER = "froes.admin"
_raw_pwd = os.environ.get("ADMIN_PASSWORD", "froes@AG2025")
ADMIN_PASSWORD_HASH = hashlib.sha256(_raw_pwd.encode()).hexdigest()


def _check_admin():
    if not session.get("is_admin"):
        return jsonify({"ok": False, "error": "Acesso não autorizado."}), 403
    return None


@app.context_processor
def inject_globals() -> dict[str, object]:
    return {
        "items": ITEMS,
        "ant_nodes": ANT_NODES,
        "capacity": CAPACITY,
        "default_population": DEFAULT_POPULATION,
        "default_generations": DEFAULT_GENERATIONS,
        "default_mutation": DEFAULT_MUTATION,
        "default_evaporation": DEFAULT_EVAPORATION,
        "default_pheromone": DEFAULT_PHEROMONE,
        "selection_options": SELECTION_OPTIONS,
        "thermals": THERMAL_ZONES,
        "default_flock_size": DEFAULT_FLOCK_SIZE,
        "default_social_weight": DEFAULT_SOCIAL_WEIGHT,
        "default_cognitive_weight": DEFAULT_COGNITIVE_WEIGHT,
        "default_flight_mutation": DEFAULT_FLIGHT_MUTATION,
        "default_inertia": DEFAULT_INERTIA,
    }


@app.route("/")
def index() -> str:
    return render_template("registro.html")


@app.route("/inicio")
def inicio() -> str:
    leaderboard = database.top_scores(20)
    charles_leaderboard = database.charles_leaderboard()
    return render_template("index.html", leaderboard=leaderboard, charles_leaderboard=charles_leaderboard)


@app.route("/assets/<path:filename>")
def assets(filename: str):
    try:
        return send_from_directory(ASSETS_DIR, filename)
    except Exception:
        return "Arquivo não encontrado", 404


@app.route("/api/register", methods=["POST"])
def register_player():
    payload = request.get_json(force=True, silent=True) or {}
    name = str(payload.get("name", "")).strip()
    if not name:
        return jsonify({"ok": False, "error": "Informe o nome do jogador."}), 400

    if name.lower() == ADMIN_USER.lower():
        password = str(payload.get("password", "")).strip()
        if not password:
            return jsonify({"ok": False, "error": "Informe a senha do administrador."}), 401
        if hashlib.sha256(password.encode()).hexdigest() != ADMIN_PASSWORD_HASH:
            return jsonify({"ok": False, "error": "Senha incorreta."}), 401
        session["is_admin"] = True
        return jsonify({"ok": True, "player_id": 0, "player_name": name, "is_admin": True, "redirect": "/admin"})

    player_id = database.get_or_create_player(name)
    return jsonify({"ok": True, "player_id": player_id, "player_name": name})


@app.route("/api/run", methods=["POST"])
def run_algorithm():
    payload = request.get_json(force=True, silent=True) or {}
    name = str(payload.get("name", "")).strip()
    if not name:
        return jsonify({"ok": False, "error": "Cadastre um jogador antes de iniciar."}), 400

    mode = str(payload.get("mode", "knapsack")).strip().lower()
    if mode not in {"knapsack", "ants", "birds"}:
        return jsonify({"ok": False, "error": "Modo de jogo inválido."}), 400

    if mode == "ants":
        solver = AntColonyOptimizer(ANT_NODES)
        result = solver.run(
            population_size=payload.get("population_size", DEFAULT_POPULATION),
            generations=payload.get("generations", DEFAULT_GENERATIONS),
            evaporation_rate=payload.get("evaporation_rate", DEFAULT_EVAPORATION),
            pheromone_intensity=payload.get("pheromone_intensity", DEFAULT_PHEROMONE),
            selection_model=str(payload.get("selection_model", SELECTION_OPTIONS[0])),
        )
    elif mode == "birds":
        solver = BirdFlockOptimizer(THERMAL_ZONES)
        result = solver.run(
            flock_size=payload.get("population_size", DEFAULT_FLOCK_SIZE),
            generations=payload.get("generations", DEFAULT_GENERATIONS),
            social_weight=payload.get("social_weight", DEFAULT_SOCIAL_WEIGHT),
            cognitive_weight=payload.get("cognitive_weight", DEFAULT_COGNITIVE_WEIGHT),
            flight_mutation=payload.get("flight_mutation", DEFAULT_FLIGHT_MUTATION),
            selection_model=str(payload.get("selection_model", SELECTION_OPTIONS[0])),
            inertia_weight=payload.get("inertia_weight", DEFAULT_INERTIA),
        )
    else:
        solver = GeneticKnapsack(ITEMS, CAPACITY)
        result = solver.run(
            population_size=payload.get("population_size", DEFAULT_POPULATION),
            generations=payload.get("generations", DEFAULT_GENERATIONS),
            mutation_rate=payload.get("mutation_rate", DEFAULT_MUTATION),
            selection_model=str(payload.get("selection_model", SELECTION_OPTIONS[0])),
        )

    player_id = database.get_or_create_player(name)
    try:
        database.save_score(player_id, name, result, mode)
    except Exception:
        # best-effort: do not fail the run if saving fails
        pass

    return jsonify(
        {
            "ok": True,
            "result": {
                "chromosome": result.chromosome,
                "fitness": result.fitness,
                "weight": result.weight,
                "selected_items": result.selected_items,
                "history": result.history,
                "elapsed_ms": result.elapsed_ms,
                "processing_cost": result.processing_cost,
                "score": result.score,
                "mutation_rate": result.mutation_rate,
                "population_size": result.population_size,
                "generations": result.generations,
                "selection_model": result.selection_model,
                "mode": result.mode,
                "distance": getattr(result, "distance", None),
                "route_text": getattr(result, "route_text", ""),
                "route_steps": getattr(result, "route_steps", []),
                "evaporation_rate": getattr(result, "evaporation_rate", 0),
                "pheromone_intensity": getattr(result, "pheromone_intensity", 0),
                "convergence_iter": getattr(result, "convergence_iter", 0),
                "quality_pct": getattr(result, "quality_pct", 0.0),
                "inertia_weight": getattr(result, "inertia_weight", 0.0),
                "social_weight": getattr(result, "evaporation_rate", 0.0),
                "cognitive_weight": getattr(result, "cognitive_weight", 0.0),
            },
            "leaderboard": database.top_scores(10),
        }
    )


@app.route("/api/scores")
def scores():
    mode = str(request.args.get("mode", "all")).strip().lower()
    player_name = str(request.args.get("player", "")).strip()
    if mode == "all":
        mode = ""

    rows = database.score_history(mode=mode or None, player=player_name or None)
    # normalize keys expected by frontend
    out = []
    for r in rows:
        out.append(
            {
                "id": r.get("id"),
                "player_name": r.get("player") or r.get("player_name"),
                "score": r.get("score"),
                "fitness": r.get("fitness"),
                "weight": r.get("weight"),
                "capacity": r.get("capacity"),
                "elapsed_ms": r.get("elapsed_ms"),
                "selection_model": r.get("selection"),
                "created_at": r.get("created_at"),
                "game_mode": r.get("mode") or r.get("game_mode"),
                "evaporation_rate": r.get("evaporation"),
                "pheromone_intensity": r.get("pheromone"),
            }
        )
    return jsonify(out)


@app.route("/api/score/<int:score_id>")
def score_detail(score_id: int):
    row = database.get_score_detail(score_id)
    if not row:
        return jsonify({"ok": False, "error": "Score não encontrado"}), 404

    return jsonify({"ok": True, "score": row})


@app.route("/api/charles/save", methods=["POST"])
def save_charles_lineage():
    payload = request.get_json(force=True, silent=True) or {}
    biome = str(payload.get("biome", "savana")).strip().lower()
    biome_label = str(payload.get("biome_label", "Savana quente")).strip()
    lineage = payload.get("lineage", [])

    if biome not in {"savana", "floresta", "gelo", "vulcao"}:
        return jsonify({"ok": False, "error": "Bioma inválido."}), 400

    player_name = str(payload.get("player_name", "")).strip()
    try:
        result = database.save_charles_lineage(
            biome=biome,
            biome_label=biome_label or biome,
            best_score=int(payload.get("best_score", 0)),
            average_score=int(payload.get("average_score", 0)),
            generation=int(payload.get("generation", 1)),
            protected_count=int(payload.get("protected_count", 0)),
            focus=str(payload.get("focus", "balance")).strip(),
            pressure=int(payload.get("pressure", 0)),
            mutation=int(payload.get("mutation", 0)),
            lineage=lineage if isinstance(lineage, list) else [],
            player_name=player_name,
        )
    except Exception:
        return jsonify({"ok": False, "error": "Não foi possível salvar a linhagem."}), 500

    return jsonify({"ok": True, **result})


@app.route("/api/charles/leaderboard")
def charles_leaderboard():
    return jsonify({"ok": True, "leaderboard": database.charles_leaderboard()})


@app.route("/admin")
def admin_panel():
    if not session.get("is_admin"):
        return redirect(url_for("index"))
    stats = database.ranking_stats()
    return render_template("admin.html", stats=stats)


@app.route("/api/admin/stats")
def admin_stats():
    err = _check_admin()
    if err:
        return err
    return jsonify({"ok": True, "stats": database.ranking_stats()})


@app.route("/api/admin/delete-scores", methods=["POST"])
def admin_delete_scores():
    err = _check_admin()
    if err:
        return err
    payload = request.get_json(force=True, silent=True) or {}
    mode = payload.get("mode")  # None/"all" = tudo, ou "knapsack","ants","birds","charles"

    if mode == "charles":
        count = database.delete_charles_lineages()
    elif mode in (None, "all"):
        count = database.delete_scores() + database.delete_charles_lineages()
    else:
        count = database.delete_scores(mode=mode)

    return jsonify({"ok": True, "deleted": count, "stats": database.ranking_stats()})


@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("is_admin", None)
    return jsonify({"ok": True})


@app.route("/mochila")
def mochila() -> str:
    return render_template("mochila.html", leaderboard=database.top_scores(20))


@app.route("/formigas")
def formigas() -> str:
    return render_template("formigas.html", leaderboard=database.top_scores(20))


@app.route("/passaros")
def passaros() -> str:
    return render_template("passaros.html", leaderboard=database.top_scores(20))


@app.route("/charles")
def charles() -> str:
    return render_template("charles.html")


def main() -> None:
    app.run(host="127.0.0.1", port=5000, debug=True)


if __name__ == "__main__":
    main()
