import sqlite3
from flask import current_app, g

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT NOT NULL,
 email TEXT NOT NULL UNIQUE COLLATE NOCASE,
 password_hash TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 role TEXT NOT NULL DEFAULT 'user'
);
CREATE TABLE IF NOT EXISTS profiles (
 user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
 current_career TEXT DEFAULT '',
 education TEXT DEFAULT '',
 experience_years INTEGER DEFAULT 0,
 location TEXT DEFAULT 'Pakistan',
 updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
 phone TEXT DEFAULT '', headline TEXT DEFAULT '', portfolio_url TEXT DEFAULT '', linkedin_url TEXT DEFAULT '', career_goal TEXT DEFAULT '', preferred_work TEXT DEFAULT 'Any', preferred_language TEXT DEFAULT 'English'
);
CREATE TABLE IF NOT EXISTS user_skills (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 skill_name TEXT NOT NULL COLLATE NOCASE,
 category TEXT NOT NULL DEFAULT 'Technical',
 proficiency INTEGER NOT NULL CHECK(proficiency BETWEEN 1 AND 5),
 UNIQUE(user_id, skill_name)
);
CREATE TABLE IF NOT EXISTS simulations (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 current_career TEXT NOT NULL,
 target_career TEXT NOT NULL,
 location TEXT NOT NULL,
 match_score INTEGER NOT NULL,
 current_salary INTEGER,
 target_salary INTEGER,
 salary_currency TEXT NOT NULL DEFAULT 'PKR',
 result_json TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS career_assessments (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 answers_json TEXT NOT NULL, interests_json TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS career_goals (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 title TEXT NOT NULL, due_date TEXT DEFAULT '', completed INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS bookmarked_careers (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 career_name TEXT NOT NULL, UNIQUE(user_id,career_name)
);
CREATE TABLE IF NOT EXISTS notifications (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 message TEXT NOT NULL, read INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS achievements (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 badge TEXT NOT NULL, earned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(user_id,badge)
);
CREATE TABLE IF NOT EXISTS resumes (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 filename TEXT NOT NULL, extracted_text TEXT NOT NULL, analysis_json TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS roadmap_progress (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 simulation_id INTEGER NOT NULL REFERENCES simulations(id) ON DELETE CASCADE,
 step_index INTEGER NOT NULL,
 completed INTEGER NOT NULL DEFAULT 0,
 UNIQUE(simulation_id, step_index)
);
"""

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

def close_db(_=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db(app):
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        db.executescript(SCHEMA)
        # Safe, additive migrations for databases created by earlier versions.
        migrations = {
          "users": [("role", "TEXT NOT NULL DEFAULT 'user'")],
          "profiles": [("phone", "TEXT DEFAULT ''"), ("headline", "TEXT DEFAULT ''"), ("portfolio_url", "TEXT DEFAULT ''"), ("linkedin_url", "TEXT DEFAULT ''"), ("career_goal", "TEXT DEFAULT ''"), ("preferred_work", "TEXT DEFAULT 'Any'"), ("preferred_language", "TEXT DEFAULT 'English'")]
        }
        for table, columns in migrations.items():
            existing = {row[1] for row in db.execute(f"PRAGMA table_info({table})")}
            for column, definition in columns:
                if column not in existing:
                    db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
        db.commit()
        db.close()
    app.teardown_appcontext(close_db)
