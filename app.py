import os
import secrets
from flask import Flask, jsonify, render_template
from db import init_app, init_db
from users import users_bp
from expenses import expenses_bp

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
    app.register_blueprint(users_bp)
    app.register_blueprint(expenses_bp)

    from participants import participants_bp
    app.register_blueprint(participants_bp)

    # Zacetna stran aplikacije
    @app.context_processor
    def inject_available_endpoints():
        return {
            "available_endpoints": set(app.view_functions)
        }
    @app.route("/")
    def index():
        return render_template("index.html")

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
