from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime
from typing import Optional

DB_SCHEMA = '''
CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_id INTEGER,
    player_name TEXT,
    score INTEGER,
    fitness INTEGER,
    weight INTEGER,
    capacity INTEGER,
    elapsed_ms INTEGER,
    processing_cost INTEGER,
    population_size INTEGER,
    generations INTEGER,
    mutation_rate REAL,
    selection_model TEXT,
    selected_items TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    game_mode TEXT NOT NULL DEFAULT 'knapsack',
    evaporation_rate REAL NOT NULL DEFAULT 0,
    pheromone_intensity REAL NOT NULL DEFAULT 0,
    FOREIGN KEY(player_id) REFERENCES players(id)
);

CREATE TABLE IF NOT EXISTS charles_lineages (
    biome TEXT PRIMARY KEY,
    biome_label TEXT NOT NULL,
    best_score INTEGER NOT NULL,
    average_score INTEGER NOT NULL,
    generation INTEGER NOT NULL,
    protected_count INTEGER NOT NULL,
    focus TEXT NOT NULL,
    pressure INTEGER NOT NULL,
    mutation INTEGER NOT NULL,
    lineage_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
'''

class GameDatabase:
    def __init__(self, path: str) -> None:
        self.path = path
        self.lock = threading.Lock()
        self._ensure_schema()

    def _conn(self):
        return sqlite3.connect(self.path, check_same_thread=False)

    def _ensure_schema(self) -> None:
        with self.lock:
            conn = self._conn()
            cur = conn.cursor()
            cur.executescript(DB_SCHEMA)
            conn.commit()
            # Migration: add player_name to charles_lineages if missing
            try:
                cur.execute('ALTER TABLE charles_lineages ADD COLUMN player_name TEXT DEFAULT ""')
                conn.commit()
            except Exception:
                pass
            conn.close()

    def get_or_create_player(self, name: str) -> int:
        with self.lock:
            conn = self._conn()
            cur = conn.cursor()
            cur.execute('SELECT id FROM players WHERE lower(name) = lower(?)', (name.strip(),))
            row = cur.fetchone()
            if row:
                conn.close()
                return row[0]
            cur.execute('INSERT INTO players(name, created_at) VALUES(?, ?)', (name.strip(), datetime.now().isoformat(timespec='seconds')))
            conn.commit()
            player_id = cur.lastrowid
            conn.close()
            return player_id

    def save_charles_lineage(
        self,
        biome: str,
        biome_label: str,
        best_score: int,
        average_score: int,
        generation: int,
        protected_count: int,
        focus: str,
        pressure: int,
        mutation: int,
        lineage: list[dict],
        player_name: str = "",
    ) -> dict[str, object]:
        now = datetime.now().isoformat(timespec='seconds')
        lineage_json = json.dumps(lineage, ensure_ascii=False)

        with self.lock:
            conn = self._conn()
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute('SELECT biome, best_score, updated_at FROM charles_lineages WHERE biome = ?', (biome,))
            current = cur.fetchone()

            saved = False
            if current is None or int(best_score) > int(current['best_score']):
                if current is None:
                    cur.execute(
                        '''INSERT INTO charles_lineages (
                            biome, biome_label, best_score, average_score, generation, protected_count,
                            focus, pressure, mutation, lineage_json, created_at, updated_at, player_name
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                        (
                            biome,
                            biome_label,
                            int(best_score),
                            int(average_score),
                            int(generation),
                            int(protected_count),
                            focus,
                            int(pressure),
                            int(mutation),
                            lineage_json,
                            now,
                            now,
                            player_name,
                        ),
                    )
                else:
                    cur.execute(
                        '''UPDATE charles_lineages
                           SET biome_label = ?, best_score = ?, average_score = ?, generation = ?,
                               protected_count = ?, focus = ?, pressure = ?, mutation = ?, lineage_json = ?,
                               updated_at = ?, player_name = ?
                           WHERE biome = ?''',
                        (
                            biome_label,
                            int(best_score),
                            int(average_score),
                            int(generation),
                            int(protected_count),
                            focus,
                            int(pressure),
                            int(mutation),
                            lineage_json,
                            now,
                            player_name,
                            biome,
                        ),
                    )
                conn.commit()
                saved = True

            cur.execute(
                '''SELECT biome, biome_label, best_score, average_score, generation, protected_count,
                          focus, pressure, mutation, lineage_json, created_at, updated_at, player_name
                   FROM charles_lineages
                   ORDER BY best_score DESC, updated_at DESC'''
            )
            rows = cur.fetchall()
            conn.close()

            leaderboard = [
                {
                    'biome': row['biome'],
                    'biome_label': row['biome_label'],
                    'best_score': row['best_score'],
                    'average_score': row['average_score'],
                    'generation': row['generation'],
                    'protected_count': row['protected_count'],
                    'focus': row['focus'],
                    'pressure': row['pressure'],
                    'mutation': row['mutation'],
                    'lineage': json.loads(row['lineage_json']) if row['lineage_json'] else [],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at'],
                    'player_name': row['player_name'] or '',
                }
                for row in rows
            ]

            return {
                'saved': saved,
                'leaderboard': leaderboard,
                'current': leaderboard[0] if leaderboard else None,
            }

    def charles_leaderboard(self):
        with self.lock:
            conn = self._conn()
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute(
                '''SELECT biome, biome_label, best_score, average_score, generation, protected_count,
                          focus, pressure, mutation, lineage_json, created_at, updated_at, player_name
                   FROM charles_lineages
                   ORDER BY best_score DESC, updated_at DESC'''
            )
            rows = cur.fetchall()
            conn.close()

            return [
                {
                    'biome': row['biome'],
                    'biome_label': row['biome_label'],
                    'best_score': row['best_score'],
                    'average_score': row['average_score'],
                    'generation': row['generation'],
                    'protected_count': row['protected_count'],
                    'focus': row['focus'],
                    'pressure': row['pressure'],
                    'mutation': row['mutation'],
                    'lineage': json.loads(row['lineage_json']) if row['lineage_json'] else [],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at'],
                    'player_name': row['player_name'] or '',
                }
                for row in rows
            ]

    def save_score(self, player_id: int, player_name: str, result, mode: str) -> int:
        with self.lock:
            conn = self._conn()
            cur = conn.cursor()
            capacity_value = getattr(result, 'capacity', None)
            if capacity_value is None:
                capacity_value = 35 if mode == 'knapsack' else len(getattr(result, 'selected_items', []))

            cur.execute(
                '''INSERT INTO scores (
                    player_id, player_name, score, fitness, weight, capacity,
                    elapsed_ms, processing_cost, population_size, generations,
                    mutation_rate, selection_model, selected_items, created_at,
                    game_mode, evaporation_rate, pheromone_intensity
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''',
                (
                    player_id,
                    player_name,
                    result.score,
                    getattr(result, 'fitness', None),
                    getattr(result, 'weight', None),
                    capacity_value,
                    getattr(result, 'elapsed_ms', None),
                    getattr(result, 'processing_cost', None),
                    getattr(result, 'population_size', None),
                    getattr(result, 'generations', None),
                    getattr(result, 'mutation_rate', None),
                    getattr(result, 'selection_model', None),
                    ', '.join(item['name'] for item in getattr(result, 'selected_items', [])),
                    datetime.now().isoformat(timespec='seconds'),
                    mode,
                    getattr(result, 'evaporation_rate', None),
                    getattr(result, 'pheromone_intensity', None),
                ),
            )
            conn.commit()
            score_id = cur.lastrowid
            conn.close()
            return score_id

    def score_history(self, mode: Optional[str] = None, player: Optional[str] = None):
        with self.lock:
            conn = self._conn()
            cur = conn.cursor()
            query = '''SELECT s.id, s.player_name, s.score, s.game_mode, s.population_size, s.generations,
                       s.mutation_rate, s.selection_model, s.elapsed_ms, s.processing_cost,
                       s.selected_items, s.capacity, s.weight, s.fitness, s.evaporation_rate,
                       s.pheromone_intensity, s.created_at
                       FROM scores s'''
            params = []
            clauses = []
            if mode:
                clauses.append('s.game_mode = ?')
                params.append(mode)
            if player:
                clauses.append('lower(s.player_name) = lower(?)')
                params.append(player)
            if clauses:
                query += ' WHERE ' + ' AND '.join(clauses)
            query += ' ORDER BY s.created_at DESC LIMIT 200'
            cur.execute(query, params)
            rows = cur.fetchall()
            conn.close()
            keys = [
                'id', 'player_name', 'score', 'game_mode', 'population_size', 'generations', 'mutation_rate',
                'selection_model', 'elapsed_ms', 'processing_cost', 'selected_items', 'capacity', 'weight',
                'fitness', 'evaporation_rate', 'pheromone_intensity', 'created_at'
            ]
            return [dict(zip(keys, row)) for row in rows]

    def top_scores(self, limit: int = 10):
        with self.lock:
            conn = self._conn()
            cur = conn.cursor()
            cur.execute(
                '''SELECT s.id, s.player_name, s.score, s.fitness, s.elapsed_ms, s.game_mode
                   FROM scores s
                   ORDER BY s.score DESC, s.fitness DESC, s.elapsed_ms ASC
                   LIMIT ?''',
                (limit,)
            )
            rows = cur.fetchall()
            conn.close()
            keys = ['id', 'player_name', 'score', 'fitness', 'elapsed_ms', 'game_mode']
            return [dict(zip(keys, row)) for row in rows]

    def get_score_detail(self, score_id: int):
        with self.lock:
            conn = self._conn()
            cur = conn.cursor()
            cur.execute(
                '''SELECT s.id, s.player_name, s.score, s.fitness, s.weight, s.population_size,
                          s.generations, s.mutation_rate, s.selection_model, s.elapsed_ms,
                         s.processing_cost, s.selected_items, s.capacity, s.game_mode, s.pheromone_intensity,
                          s.evaporation_rate, s.created_at
                   FROM scores s
                   WHERE s.id = ?''',
                (score_id,)
            )
            row = cur.fetchone()
            conn.close()
            if not row:
                return None
            keys = [
                'id', 'player_name', 'score', 'fitness', 'weight', 'population_size',
                'generations', 'mutation_rate', 'selection_model', 'elapsed_ms', 'processing_cost',
                'selected_items', 'capacity', 'game_mode', 'pheromone_intensity', 'evaporation_rate', 'created_at'
            ]
            return dict(zip(keys, row))

    def ranking_stats(self) -> dict:
        with self.lock:
            conn = self._conn()
            cur = conn.cursor()
            cur.execute('SELECT COUNT(*) FROM scores')
            total_scores = cur.fetchone()[0]
            cur.execute('SELECT game_mode, COUNT(*) FROM scores GROUP BY game_mode')
            by_mode = dict(cur.fetchall())
            cur.execute('SELECT COUNT(*) FROM players')
            total_players = cur.fetchone()[0]
            cur.execute('SELECT COUNT(*) FROM charles_lineages')
            charles_count = cur.fetchone()[0]
            conn.close()
            return {
                'total_scores': total_scores,
                'by_mode': by_mode,
                'total_players': total_players,
                'charles_lineages': charles_count,
            }

    def delete_scores(self, mode: Optional[str] = None) -> int:
        with self.lock:
            conn = self._conn()
            cur = conn.cursor()
            if mode:
                cur.execute('DELETE FROM scores WHERE game_mode = ?', (mode,))
            else:
                cur.execute('DELETE FROM scores')
            count = cur.rowcount
            conn.commit()
            conn.close()
            return count

    def delete_charles_lineages(self) -> int:
        with self.lock:
            conn = self._conn()
            cur = conn.cursor()
            cur.execute('DELETE FROM charles_lineages')
            count = cur.rowcount
            conn.commit()
            conn.close()
            return count
