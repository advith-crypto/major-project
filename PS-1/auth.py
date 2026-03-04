"""
auth.py — User registration, login, token management, and history storage.
Uses MySQL (via mysql-connector-python) with configuration from db_config.py.
"""

import json, hashlib, hmac, uuid
from datetime import datetime
import mysql.connector
from db_config import DB_CONFIG

# ── Secret key ────────────────────────────────────────────
SECRET_KEY = "agrisense-secret-key-2026"

# ── DB connection helper ───────────────────────────────────
def _get_conn():
    return mysql.connector.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        auth_plugin="mysql_native_password",
    )

# ── Password hashing ──────────────────────────────────────
def _hash_password(password: str) -> str:
    return hashlib.sha256((password + SECRET_KEY).encode()).hexdigest()

# ── Token ─────────────────────────────────────────────────
def _make_token(user_id: str) -> str:
    msg = f"{user_id}:{SECRET_KEY}".encode()
    sig = hmac.new(SECRET_KEY.encode(), msg, hashlib.sha256).hexdigest()
    return f"{sig}.{user_id}"

def _verify_token(token: str):
    """Returns user_id if valid, None otherwise."""
    try:
        sig, user_id = token.rsplit(".", 1)
        expected = hmac.new(
            SECRET_KEY.encode(),
            f"{user_id}:{SECRET_KEY}".encode(),
            hashlib.sha256,
        ).hexdigest()
        if hmac.compare_digest(sig, expected):
            return user_id
    except Exception:
        pass
    return None

# ── Safe user (strips password hash) ─────────────────────
def _safe_user(row: dict) -> dict:
    return {k: v for k, v in row.items() if k != "password_hash"}

# ── User operations ───────────────────────────────────────
def register_user(name: str, email: str, password: str):
    """Returns (user_dict, token) or raises ValueError."""
    email = email.lower().strip()

    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters.")

    conn = _get_conn()
    cursor = conn.cursor(dictionary=True)
    try:
        # Check duplicate email
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            raise ValueError("An account with this email already exists.")

        user_id = str(uuid.uuid4())
        created_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute(
            """INSERT INTO users (id, name, email, password_hash, created_at, recommendations_count)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (user_id, name.strip(), email, _hash_password(password), created_at, 0),
        )
        conn.commit()

        user = {
            "id": user_id,
            "name": name.strip(),
            "email": email,
            "created_at": created_at,
            "recommendations_count": 0,
        }
        token = _make_token(user_id)
        return user, token
    finally:
        cursor.close()
        conn.close()


def login_user(email: str, password: str):
    """Returns (user_dict, token) or raises ValueError."""
    email = email.lower().strip()
    conn = _get_conn()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        if not user or user["password_hash"] != _hash_password(password):
            raise ValueError("Invalid email or password.")
        token = _make_token(user["id"])
        return _safe_user(user), token
    finally:
        cursor.close()
        conn.close()


def get_user_by_token(token: str):
    """Returns safe user dict or None."""
    if not token:
        return None
    user_id = _verify_token(token)
    if not user_id:
        return None
    conn = _get_conn()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        return _safe_user(user) if user else None
    finally:
        cursor.close()
        conn.close()


# ── History operations ────────────────────────────────────
def save_history(token: str, inputs: dict, result: dict):
    """Saves a recommendation to history. Returns entry or raises."""
    user_id = _verify_token(token)
    if not user_id:
        raise ValueError("Invalid token.")

    entry_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    ranking = [
        {"crop": r["crop"], "final_score": r["final_score"]}
        for r in (result.get("final_ranking") or [])
    ]

    conn = _get_conn()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO history (id, user_id, timestamp, inputs, winner, winner_score, ranking, weather)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (
                entry_id,
                user_id,
                timestamp,
                json.dumps(inputs),
                result.get("winner"),
                result.get("winner_score"),
                json.dumps(ranking),
                json.dumps(result.get("weather")),
            ),
        )
        # Increment user counter
        cursor.execute(
            "UPDATE users SET recommendations_count = recommendations_count + 1 WHERE id = %s",
            (user_id,),
        )
        conn.commit()

        return {
            "id": entry_id,
            "user_id": user_id,
            "timestamp": timestamp,
            "inputs": inputs,
            "winner": result.get("winner"),
            "winner_score": result.get("winner_score"),
            "ranking": ranking,
            "weather": result.get("weather"),
        }
    finally:
        cursor.close()
        conn.close()


def get_history(token: str):
    """Returns list of history entries for the user, most recent first."""
    user_id = _verify_token(token)
    if not user_id:
        raise ValueError("Invalid token.")

    conn = _get_conn()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT * FROM history WHERE user_id = %s ORDER BY timestamp DESC",
            (user_id,),
        )
        rows = cursor.fetchall()
        # Parse JSON columns
        for row in rows:
            for col in ("inputs", "ranking", "weather"):
                if row.get(col) and isinstance(row[col], str):
                    row[col] = json.loads(row[col])
        return rows
    finally:
        cursor.close()
        conn.close()


def update_profile(token: str, name: str = None, phone: str = None, farm_name: str = None):
    """Updates updatable profile fields. Returns updated safe user dict."""
    user_id = _verify_token(token)
    if not user_id:
        raise ValueError("Invalid token.")

    fields, values = [], []
    if name is not None:
        fields.append("name = %s"); values.append(name.strip())
    if phone is not None:
        fields.append("phone = %s"); values.append(phone.strip())
    if farm_name is not None:
        fields.append("farm_name = %s"); values.append(farm_name.strip())

    if not fields:
        raise ValueError("No fields to update.")

    values.append(user_id)
    conn = _get_conn()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(f"UPDATE users SET {', '.join(fields)} WHERE id = %s", values)
        conn.commit()
        cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        return _safe_user(cursor.fetchone())
    finally:
        cursor.close()
        conn.close()
