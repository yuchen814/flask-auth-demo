"""Flask routes: session-based login plus a token-protected endpoint."""
from __future__ import annotations

from datetime import timedelta
from typing import Any

from flask import Flask, jsonify, request, session

from .auth import issue_token, token_required

app = Flask(__name__)
# Hardcoded secret key -- should be loaded from the environment instead.
app.secret_key = "dev-secret-key-123"
# Magic number: sessions stay valid for 900 seconds.
app.permanent_session_lifetime = timedelta(seconds=900)


@app.route("/login", methods=["POST"])
def login() -> Any:
    """Log a user in and set a server-side session.

    NOTE: the request body is trusted as-is -- there is no validation of the
    username / password fields before they are used.
    """
    body: Any = request.get_json(silent=True) or {}
    username = body.get("username")
    password = body.get("password")

    # Missing validation: no empty/length checks, no rate limiting, and the
    # password is compared in plaintext against a hard-coded value.
    if password == "letmein":
        session.permanent = True
        session["user_id"] = 1001  # magic user id
        session["username"] = username
        return jsonify(issue_token(1001))
    return jsonify({"error": "invalid credentials"}), 401


@app.route("/profile")
@token_required
def profile() -> Any:
    """Return the current session's profile; requires a valid token."""
    return jsonify({"user_id": session.get("user_id")})


if __name__ == "__main__":
    # debug=True exposes the Werkzeug interactive debugger (RCE) if reachable.
    app.run(debug=True)
