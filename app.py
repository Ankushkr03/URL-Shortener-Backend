"""
app.py — Flask application for the URL Shortener Backend.

Routes:
    GET  /                     →  Health-check / status message
    POST /shorten              →  Create a shortened URL
    GET  /<short_code>         →  Redirect to the original URL
    GET  /analytics            →  Aggregate analytics (JSON)
    GET  /analytics/<short_code>  →  Single-link details (JSON)
"""

from datetime import datetime, timedelta

from flask import Flask, jsonify, redirect, request

from database import get_analytics, get_link_details, get_url, init_db, save_url, code_exists
from utils import generate_short_code, is_valid_url

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Initialise the database on startup
# ---------------------------------------------------------------------------
init_db()

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.route("/")
def home():
    """Simple health-check endpoint."""
    return jsonify({
        "status": "running",
        "message": "🔗 URL Shortener Backend is live!",
    })


@app.route("/shorten", methods=["POST"])
def shorten():
    """
    Create a shortened URL.

    Expected JSON body:
        {
            "url": "https://example.com/some/long/path",
            "custom_code": "mylink",       // optional
            "expires_in_days": 30           // optional, default = no expiry
        }

    Returns:
        { "short_url": "http://localhost:5000/aB12x" }
    """
    data = request.get_json(force=True)

    # --- validate URL ---
    long_url = data.get("url")
    if not long_url or not is_valid_url(long_url):
        return jsonify({"error": "A valid URL starting with http:// or https:// is required."}), 400

    # --- decide on short code ---
    custom_code = data.get("custom_code")
    if custom_code:
        if code_exists(custom_code):
            return jsonify({"error": f"The custom code '{custom_code}' is already taken."}), 409
        short_code = custom_code
    else:
        short_code = generate_short_code()

    # --- optional expiration ---
    expires_at = None
    expires_in_days = data.get("expires_in_days")
    if expires_in_days is not None:
        expires_at = (datetime.utcnow() + timedelta(days=int(expires_in_days))).isoformat()

    # --- persist & respond ---
    save_url(short_code, long_url, expires_at)

    short_url = f"{request.host_url}{short_code}"
    return jsonify({"short_url": short_url}), 201


@app.route("/analytics")
def analytics():
    """Return aggregate analytics as JSON."""
    return jsonify(get_analytics())


@app.route("/analytics/<short_code>")
def link_details(short_code):
    """Return details for a single shortened link."""
    details = get_link_details(short_code)
    if details is None:
        return jsonify({"error": "Short code not found."}), 404
    return jsonify(details)


@app.route("/<short_code>")
def redirect_url(short_code):
    """
    Look up the original URL for <short_code> and redirect.

    Returns 404 if the code does not exist or has expired.
    """
    original_url = get_url(short_code)
    if original_url is None:
        return jsonify({"error": "URL not found or has expired."}), 404
    return redirect(original_url)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)
