# Flask Concepts (Phase 2)

This document explains the actual Flask backend setup created in `ai-pdf-chatbot/backend/`.

## 1. Files Created in Phase 2

| File | Purpose |
| --- | --- |
| `backend/requirements.txt` | Lists the Python packages needed for Phase 2 (`Flask`, `Flask-CORS`, `python-dotenv`). |
| `backend/.env.example` | Safe template showing which environment variables exist (safe to commit to Git). |
| `backend/.env` | Local runtime configuration values loaded by `python-dotenv` (never commit secrets here). |
| `backend/config.py` | Centralized `Config` class that reads environment variables and converts them to proper Python types. |
| `backend/routes/__init__.py` | Makes `routes/` a Python package. |
| `backend/routes/health_routes.py` | Defines `health_bp` Blueprint with `GET /api/health`. |
| `backend/app.py` | Builds the Flask app (`create_app()`), enables CORS, registers blueprints, adds JSON error handlers, and runs the server. |

## 2. Key Concepts

### Flask Application Object & App Factory
- `app = Flask(__name__)` creates the core Flask server object. `__name__` helps Flask locate files relative to the module.
- Wrapping setup inside `create_app() -> Flask` is called the **application factory pattern**. It makes testing with `pytest` easier later because tests can spin up fresh app instances.

### Blueprints
- A `Blueprint` groups related routes outside `app.py`.
- `health_bp = Blueprint("health", __name__)` defines the group.
- `app.register_blueprint(health_bp)` attaches those routes to the main app.

### Routes & HTTP Methods
- `@health_bp.route("/api/health", methods=["GET"])` maps the URL path `/api/health` and HTTP method `GET` to the Python function `health_check()`.
- Calling it with `POST` returns `405 Method Not Allowed`.

### JSON Responses & HTTP Status Codes
- `jsonify({...})` converts a Python `dict` into a JSON HTTP response with `Content-Type: application/json`.
- Returning `(response, status_code)` sets the HTTP status code:
  - `200 OK`: request succeeded.
  - `404 Not Found`: URL path does not exist.
  - `405 Method Not Allowed`: URL exists, HTTP method does not match.
  - `500 Internal Server Error`: unhandled server-side exception.

### Environment Variables
- `load_dotenv()` reads `backend/.env` into `os.environ`.
- `os.getenv("PORT", "5003")` reads `PORT` or falls back to `"5003"` if missing.
- Keeping settings in `.env` means you can change ports, origins, and later API keys without editing Python code.

### CORS (Cross-Origin Resource Sharing)
- Browsers block JavaScript on `http://localhost:3003` from calling `http://localhost:5003` unless the backend explicitly allows that origin.
- `CORS(app, resources={r"/api/*": {"origins": Config.CORS_ORIGINS}})` adds the required response headers for `/api/*` endpoints.

## 3. Common Errors & Debugging

- **Port already in use:** Change `PORT` in `backend/.env` (e.g., to `5004`) and restart.
- **`ModuleNotFoundError: No module named 'flask'`:** Your virtual environment is not activated or `pip install -r requirements.txt` was not run inside it.
- **404 on `/api/health`:** Check that `app.register_blueprint(health_bp)` is called in `app.py`.
- **Browser CORS error:** Confirm the frontend origin matches `CORS_ORIGINS` in `backend/.env` exactly (including `http://` and port, no trailing slash).
