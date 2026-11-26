from datetime import datetime, timezone, timezone, timedelta
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mac_telemetry.db")


def col_name(key_path):
    return key_path.replace(".", "__").replace(" ", "_")


# WAL mode for concurrent read/write
def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def ensure_schema(conn: sqlite3.Connection, row_data: dict):
    conn.execute("""
      CREATE TABLE IF NOT EXISTS telemetry_logs (
          id INTEGER PRIMARY KEY AUTOINCREMENT, recorded_at_utc TEXT NOT NULL)
      """)
    existing = {row[1] for row in conn.execute("PRAGMA table_info(telemetry_logs)")}

    for key, val in row_data.items():
        col = col_name(key)
        if col not in existing:
            sql_type = (
                "REAL"
                if isinstance(val, float)
                else ("INTEGER" if isinstance(val, int) else "TEXT")
            )
            conn.execute(f"ALTER TABLE telemetry_logs ADD COLUMN {col} {sql_type}")
    conn.commit()


def insert_row(conn: sqlite3.Connection, row_data: dict) -> None:
    now = datetime.now(timezone.utc).isoformat()
    cols = ["recorded_at_utc"] + [col_name(k) for k in row_data.keys()]
    vals = [now] + list(row_data.values())
    join_cols = ", ".join(["?"] * len(cols))

    conn.execute(
        f"INSERT INTO telemetry_logs ({', '.join(cols)}) VALUES ({join_cols})",
        vals,
    )
    conn.commit()


def get_numeric_columns(conn: sqlite3.Connection) -> list[str]:
    cur = conn.execute("PRAGMA table_info(telemetry_logs)")
    return [
        row[1]
        for row in cur.fetchall()
        if row[1] != "id" and row[2].upper() in ("REAL", "INTEGER")
    ]


def fetch_series(conn: sqlite3.Connection, metric_col: str, minutes: int) -> list[dict]:
    allowed = set(get_numeric_columns(conn))
    if metric_col not in allowed:
        raise ValueError(f"Unknown or non-numeric metric: {metric_col}")

    cutoff = (datetime.now(timezone.utc) - timedelta(minutes=minutes)).isoformat()
    query = f"""
        SELECT recorded_at_utc, {metric_col}
        FROM telemetry_logs
        WHERE recorded_at_utc >= ? AND {metric_col} IS NOT NULL
        ORDER BY recorded_at_utc ASC
    """
    rows = conn.execute(query, (cutoff,)).fetchall()
    return [{"timestamp": r[0], "value": r[1]} for r in rows]
