import os
from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def index():
    return """
    <!DOCTYPE html>
    <html lang="sl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>PlanTogether</title>
        <style>
            body {
                font-family: system-ui, -apple-system, sans-serif;
                max-width: 680px;
                margin: 4rem auto;
                padding: 0 1.5rem;
                color: #1f2937;
                line-height: 1.6;
            }
            .badge {
                display: inline-block;
                background: #dcfce7;
                color: #166534;
                padding: 0.25rem 0.75rem;
                border-radius: 9999px;
                font-size: 0.875rem;
                font-weight: 600;
            }
        </style>
    </head>
    <body>
        <span class="badge">Docker okolje deluje</span>
        <h1>PlanTogether</h1>
        <p>Spletna aplikacija za organizacijo skupinskih dogodkov in deljenje stroškov.</p>
        <p>Status API: <a href="/health">/health</a></p>
    </body>
    </html>
    """


@app.route("/health")
def health():
    return jsonify({"status": "ok", "app": "PlanTogether"}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
