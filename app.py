import os
import secrets
from flask import Flask, jsonify
from db import init_app, init_db

def create_app(test_config=None):
    """Ustvari in konfigurira skupno Flask aplikacijo."""

    app = Flask(__name__, instance_relative_config=True)

    # Skupne nastavitve aplikacije
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY")
        or secrets.token_hex(32),

        DATABASE=os.environ.get("DATABASE_PATH")
        or os.path.join(app.instance_path, "plantogether.db"),

        SESSION_COOKIE_SAMESITE="Lax",
    )

    # Nastavitve za testiranje
    if test_config is not None:
        app.config.update(test_config)

    # Inicializacija skupne podatkovne baze
    init_app(app)
    init_db(app)

    # Registracija Blueprintov posameznih modulov

    # Zacetna stran aplikacije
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

    # Preverjanje stanja aplikacije
    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "app": "PlanTogether"}), 200
    return app

# Zagon aplikacije
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    create_app().run(host="0.0.0.0", port=port, debug=debug)
