import os
from typing import Any, Optional

from flask import Flask, jsonify, render_template

from expenses import expenses_bp, init_db
from expenses.repository import CATEGORIES


def create_app(test_config: Optional[dict[str, Any]] = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    default_db = os.environ.get(
        "DATABASE_PATH",
        os.path.join(app.instance_path, "plantogether.db"),
    )
    app.config.from_mapping(
        DATABASE=default_db,
        JSON_AS_ASCII=False,
    )

    if test_config is not None:
        app.config.update(test_config)

    init_db(app)
    app.register_blueprint(expenses_bp)

    @app.route("/")
    def index():
        return render_template("expenses.html", categories=CATEGORIES)

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "app": "PlanTogether"}), 200

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
