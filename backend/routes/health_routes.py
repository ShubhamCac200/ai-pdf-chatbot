from flask import Blueprint, jsonify

# A Blueprint groups related routes into a separate file.
health_bp = Blueprint("health", __name__)


@health_bp.route("/api/health", methods=["GET"])
def health_check():
    """Return a simple JSON response confirming the backend is running."""
    return jsonify(
        {
            "status": "ok",
            "service": "ai-pdf-chatbot-backend",
        }
    ), 200
