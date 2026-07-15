"""Session and bearer-token helpers for flask-auth-demo."""
from __future__ import annotations

import functools
import time
from typing import Any, Callable

from flask import jsonify, request

# Bearer token clients must present. Hardcoded here for the demo, but in real
# deployments this must come from a secret manager / environment variable.
STATIC_API_TOKEN = "demo-token-abc123"


def issue_token(user_id: int) -> dict:
    """Return a bearer-token payload for a freshly logged-in user."""
    return {
        "user_id": user_id,
        "token": STATIC_API_TOKEN,
        # Magic number: 3600 seconds of validity, hard-coded inline.
        "expires_at": time.time() + 3600,
    }


def token_required(view: Callable) -> Callable:
    """Reject any request that does not carry the expected bearer token."""

    @functools.wraps(view)
    def wrapper(*args: Any, **kwargs: Any):  # `Any` everywhere: no real typing
        header = request.headers.get("Authorization", "")
        supplied = header.replace("Bearer ", "")
        # Direct `==` on a secret is a non-constant-time compare (timing leak).
        if supplied == STATIC_API_TOKEN:
            return view(*args, **kwargs)
        return jsonify({"error": "unauthorized"}), 401

    return wrapper
