from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from routes.chat_routes import chat_bp
from routes.document_routes import document_bp
from routes.health_routes import health_bp


def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Allow only configured frontend origins to call /api/* routes from browsers
    CORS(app, resources={r"/api/*": {"origins": Config.CORS_ORIGINS}})

    # Register route blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(document_bp)
    app.register_blueprint(chat_bp)

    # Consistent JSON error responses for unknown routes and unexpected errors
    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify(
            {
                "error": "Not found",
                "message": "The requested endpoint does not exist.",
            }
        ), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_error):
        return jsonify(
            {
                "error": "Method not allowed",
                "message": "This HTTP method is not supported for the requested endpoint.",
            }
        ), 405

    @app.errorhandler(413)
    def handle_file_too_large(_error):
        max_mb = app.config["MAX_UPLOAD_SIZE_MB"]
        return jsonify(
            {
                "error": "File too large",
                "message": f"Uploaded file exceeds the maximum allowed size of {max_mb} MB.",
            }
        ), 413

    @app.errorhandler(500)
    def handle_internal_error(_error):
        return jsonify(
            {
                "error": "Internal server error",
                "message": "An unexpected error occurred on the server.",
            }
        ), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=Config.PORT, debug=Config.DEBUG)
