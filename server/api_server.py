from flask import Flask, jsonify, request, send_from_directory
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(BASE_DIR))

from sql_log import fetch_series, get_connection, get_numeric_columns

app = Flask(__name__)


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/api/metrics")
def api_metrics():
    with get_connection() as conn:
        cols = get_numeric_columns(conn)
    metrics = [{"id": c, "label": c.replace("__", ".")} for c in cols]
    return jsonify({"metrics": metrics})


@app.route("/api/metricsdata")
def api_metricsdata():
    metric = request.args.get("metric", "")
    try:
        minutes = max(1, int(request.args.get("minutes", 15)))
        with get_connection() as conn:
            if not metric:
                cols = get_numeric_columns(conn)
                metric = cols[0] if cols else ""
            points = fetch_series(conn, metric, minutes) if metric else []
        return jsonify(
            {
                "metric": metric,
                "label": metric.replace("__", "."),
                "minutes": minutes,
                "count": len(points),
                "readings": points,
            }
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=False)
