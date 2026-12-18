"""Small SQLite data layer for Mirror."""

import hashlib
import secrets
import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).with_name("mirror.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            display_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            avatar_bytes BLOB,
            avatar_mime TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS wardrobe_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            colour TEXT NOT NULL,
            formality TEXT NOT NULL,
            image_bytes BLOB,
            image_mime TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS avatar_views (
            user_id INTEGER NOT NULL,
            view_name TEXT NOT NULL,
            image_bytes BLOB NOT NULL,
            image_mime TEXT NOT NULL,
            PRIMARY KEY (user_id, view_name),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS avatar_videos (
            user_id INTEGER PRIMARY KEY,
            video_bytes BLOB NOT NULL,
            video_mime TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS style_profiles (
            user_id INTEGER PRIMARY KEY,
            colour_palette TEXT NOT NULL DEFAULT 'Neutral and earthy',
            usual_size TEXT NOT NULL DEFAULT 'Prefer not to say',
            height_cm INTEGER,
            fit_preference TEXT NOT NULL DEFAULT 'Comfortable',
            style_notes TEXT NOT NULL DEFAULT '',
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """
    )
    item_columns = {row[1] for row in connection.execute("PRAGMA table_info(wardrobe_items)").fetchall()}
    if "availability" not in item_columns:
        connection.execute("ALTER TABLE wardrobe_items ADD COLUMN availability TEXT NOT NULL DEFAULT 'Clean'")
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS outfit_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            occasion TEXT NOT NULL,
            weather TEXT NOT NULL,
            item_names TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS outfit_ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            outfit_key TEXT NOT NULL,
            rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
            notes TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (user_id, outfit_key),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS planner_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            event_date TEXT NOT NULL,
            occasion TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """
    )
    connection.commit()
    connection.close()


def _password_hash(password):
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 120000)
    return f"{salt.hex()}${digest.hex()}"


def _password_matches(password, stored_hash):
    salt_hex, digest_hex = stored_hash.split("$", maxsplit=1)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 120000)
    return secrets.compare_digest(digest.hex(), digest_hex)


def create_user(email, display_name, password):
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO users (email, display_name, password_hash) VALUES (?, ?, ?)",
            (email.lower().strip(), display_name.strip(), _password_hash(password)),
        )
        connection.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        connection.close()


def authenticate_user(email, password):
    connection = get_connection()
    row = connection.execute("SELECT * FROM users WHERE email = ?", (email.lower().strip(),)).fetchone()
    connection.close()
    if row and _password_matches(password, row["password_hash"]):
        return dict(row)
    return None


def save_avatar(user_id, image_bytes, mime_type):
    connection = get_connection()
    connection.execute("UPDATE users SET avatar_bytes = ?, avatar_mime = ? WHERE id = ?", (image_bytes, mime_type, user_id))
    connection.commit()
    connection.close()


def get_avatar(user_id):
    connection = get_connection()
    row = connection.execute("SELECT avatar_bytes, avatar_mime FROM users WHERE id = ?", (user_id,)).fetchone()
    connection.close()
    return (row["avatar_bytes"], row["avatar_mime"]) if row and row["avatar_bytes"] else (None, None)


def save_avatar_view(user_id, view_name, image_bytes, mime_type):
    connection = get_connection()
    connection.execute(
        """INSERT INTO avatar_views (user_id, view_name, image_bytes, image_mime) VALUES (?, ?, ?, ?)
           ON CONFLICT(user_id, view_name) DO UPDATE SET image_bytes = excluded.image_bytes, image_mime = excluded.image_mime""",
        (user_id, view_name, image_bytes, mime_type),
    )
    connection.commit()
    connection.close()


def get_avatar_views(user_id):
    connection = get_connection()
    rows = connection.execute("SELECT view_name, image_bytes, image_mime FROM avatar_views WHERE user_id = ?", (user_id,)).fetchall()
    connection.close()
    return {row["view_name"]: dict(row) for row in rows}


def save_avatar_video(user_id, video_bytes, mime_type):
    connection = get_connection()
    connection.execute(
        """INSERT INTO avatar_videos (user_id, video_bytes, video_mime) VALUES (?, ?, ?)
           ON CONFLICT(user_id) DO UPDATE SET video_bytes = excluded.video_bytes, video_mime = excluded.video_mime""",
        (user_id, video_bytes, mime_type),
    )
    connection.commit()
    connection.close()


def get_avatar_video(user_id):
    connection = get_connection()
    row = connection.execute("SELECT video_bytes, video_mime FROM avatar_videos WHERE user_id = ?", (user_id,)).fetchone()
    connection.close()
    return dict(row) if row else None


def save_style_profile(user_id, profile):
    connection = get_connection()
    connection.execute(
        """INSERT INTO style_profiles (user_id, colour_palette, usual_size, height_cm, fit_preference, style_notes)
           VALUES (?, ?, ?, ?, ?, ?)
           ON CONFLICT(user_id) DO UPDATE SET colour_palette = excluded.colour_palette, usual_size = excluded.usual_size,
           height_cm = excluded.height_cm, fit_preference = excluded.fit_preference, style_notes = excluded.style_notes""",
        (user_id, profile["colour_palette"], profile["usual_size"], profile["height_cm"], profile["fit_preference"], profile["style_notes"]),
    )
    connection.commit()
    connection.close()


def get_style_profile(user_id):
    connection = get_connection()
    row = connection.execute("SELECT * FROM style_profiles WHERE user_id = ?", (user_id,)).fetchone()
    connection.close()
    return dict(row) if row else {
        "colour_palette": "Neutral and earthy",
        "usual_size": "Prefer not to say",
        "height_cm": None,
        "fit_preference": "Comfortable",
        "style_notes": "",
    }


def add_wardrobe_item(user_id, item, image_bytes=None, mime_type=None):
    connection = get_connection()
    cursor = connection.execute(
        """INSERT INTO wardrobe_items (user_id, name, category, colour, formality, image_bytes, image_mime)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (user_id, item["name"], item["category"], item["colour"], item["formality"], image_bytes, mime_type),
    )
    connection.commit()
    item_id = cursor.lastrowid
    connection.close()
    return item_id


def get_wardrobe_items(user_id):
    connection = get_connection()
    rows = connection.execute(
        "SELECT id, name, category, colour, formality, availability, image_bytes, image_mime FROM wardrobe_items WHERE user_id = ? ORDER BY id DESC",
        (user_id,),
    ).fetchall()
    connection.close()
    return [dict(row) for row in rows]


def update_item_availability(item_id, user_id, availability):
    connection = get_connection()
    connection.execute("UPDATE wardrobe_items SET availability = ? WHERE id = ? AND user_id = ?", (availability, item_id, user_id))
    connection.commit()
    connection.close()


def add_outfit_history(user_id, occasion, weather, item_names):
    connection = get_connection()
    connection.execute("INSERT INTO outfit_history (user_id, occasion, weather, item_names) VALUES (?, ?, ?, ?)", (user_id, occasion, weather, ", ".join(item_names)))
    connection.commit()
    connection.close()


def get_outfit_history(user_id):
    connection = get_connection()
    rows = connection.execute("SELECT occasion, weather, item_names, created_at FROM outfit_history WHERE user_id = ? ORDER BY id DESC LIMIT 10", (user_id,)).fetchall()
    connection.close()
    return [dict(row) for row in rows]


def save_outfit_rating(user_id, outfit_key, rating, notes):
    connection = get_connection()
    connection.execute(
        """INSERT INTO outfit_ratings (user_id, outfit_key, rating, notes) VALUES (?, ?, ?, ?)
           ON CONFLICT(user_id, outfit_key) DO UPDATE SET rating = excluded.rating, notes = excluded.notes""",
        (user_id, outfit_key, rating, notes),
    )
    connection.commit()
    connection.close()


def add_planner_event(user_id, title, event_date, occasion):
    connection = get_connection()
    connection.execute("INSERT INTO planner_events (user_id, title, event_date, occasion) VALUES (?, ?, ?, ?)", (user_id, title, event_date, occasion))
    connection.commit()
    connection.close()


def get_planner_events(user_id):
    connection = get_connection()
    rows = connection.execute("SELECT title, event_date, occasion FROM planner_events WHERE user_id = ? ORDER BY event_date LIMIT 10", (user_id,)).fetchall()
    connection.close()
    return [dict(row) for row in rows]


init_db()
