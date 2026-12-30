from flask import Flask
from flask_cors import CORS


def create_app():
    app = Flask(__name__)
    CORS(app)

    from app.routes.transactions import transactions_bp
    app.register_blueprint(transactions_bp, url_prefix="/api/transactions")

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    return app
