"""Flask web application and REST API for CampusQuery College Assistant."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request

from chatbot.response_handler import ResponseHandler
from config import Config, DATA_DIR


def create_app(data_dir: Path | str = DATA_DIR) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    handler = ResponseHandler(data_dir=data_dir)
    app.extensions["response_handler"] = handler

    @app.get("/")
    def index() -> str:
        return render_template(
            "index.html",
            app_name=Config.APP_NAME,
            institution_name=Config.INSTITUTION_NAME,
            tagline=Config.TAGLINE,
            motto=Config.MOTTO,
            location=Config.LOCATION,
            disclaimer=Config.DISCLAIMER,
        )

    @app.post("/api/chat")
    def chat() -> tuple[Any, int] | Any:
        if not request.is_json:
            return (
                jsonify(
                    {
                        "success": False,
                        "error": "Request body must be valid JSON with Content-Type: application/json.",
                    }
                ),
                400,
            )

        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"success": False, "error": "Invalid JSON payload."}), 400

        message = payload.get("message")
        if not isinstance(message, str) or not message.strip():
            return (
                jsonify(
                    {
                        "success": False,
                        "error": "Please enter a non-empty message before sending.",
                    }
                ),
                400,
            )

        if len(message.strip()) > Config.MAX_MESSAGE_LENGTH:
            return (
                jsonify(
                    {
                        "success": False,
                        "error": f"Message exceeds maximum length of {Config.MAX_MESSAGE_LENGTH} characters.",
                    }
                ),
                400,
            )

        session_id = payload.get("session_id")
        if session_id is not None and not isinstance(session_id, str):
            return jsonify({"success": False, "error": "Invalid session_id format."}), 400

        result = handler.handle_message(message=message, session_id=session_id)
        return jsonify(result), 200

    @app.post("/api/chat/reset")
    def reset_chat() -> tuple[Any, int]:
        payload = request.get_json(silent=True) if request.is_json else {}
        session_id = payload.get("session_id") if isinstance(payload, dict) else None
        if session_id is not None and not isinstance(session_id, str):
            return jsonify({"success": False, "error": "Invalid session_id format."}), 400
        new_session_id = handler.reset_session(session_id)
        return jsonify({"success": True, "session_id": new_session_id}), 200

    @app.get("/api/categories")
    def categories() -> tuple[Any, int]:
        return jsonify({"success": True, "categories": handler.get_categories()}), 200

    @app.get("/api/suggestions")
    def suggestions() -> tuple[Any, int]:
        data = handler.get_suggestions()
        return jsonify({"success": True, **data}), 200

    @app.get("/api/health")
    def health() -> tuple[Any, int]:
        return jsonify({"success": True, **handler.get_health()}), 200

    @app.errorhandler(400)
    def handle_bad_request(_err: Exception) -> tuple[Any, int]:
        return jsonify({"success": False, "error": "Bad request."}), 400

    @app.errorhandler(404)
    def handle_not_found(_err: Exception) -> tuple[Any, int]:
        if request.path.startswith("/api/"):
            return jsonify({"success": False, "error": "API endpoint not found."}), 404
        return render_template(
            "index.html",
            app_name=Config.APP_NAME,
            institution_name=Config.INSTITUTION_NAME,
            tagline=Config.TAGLINE,
            motto=Config.MOTTO,
            location=Config.LOCATION,
            disclaimer=Config.DISCLAIMER,
        ), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_err: Exception) -> tuple[Any, int]:
        return jsonify({"success": False, "error": "HTTP method not allowed."}), 405

    @app.errorhandler(500)
    def handle_internal_error(_err: Exception) -> tuple[Any, int]:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "An unexpected internal error occurred. Please try again.",
                }
            ),
            500,
        )

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5001"))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="127.0.0.1", port=port, debug=debug)
