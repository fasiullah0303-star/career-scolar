"""Scholar Manager: a private, per-user workspace for managing the opportunities a student chose to apply for.

Separate from the Smart Scholarship Matcher (which discovers scholarships and keeps its data in the browser). The two share only
code that is pure logic (grading, countries, the profile schema); neither needs the other to work. See docs/scholar-manager.md."""


def register(app):
    """Attach Scholar Manager to the app: accounts, pages and the JSON API. Called once from create_app."""
    import os
    from .api import bp as api_bp
    from .auth import bp as account_bp
    from .pages import bp as pages_bp
    # MANAGER_MODE=local (default): no accounts; each browser keeps its own workspace (local.py). MANAGER_MODE=accounts: the original server-side accounts.
    app.config.setdefault("MANAGER_MODE", "accounts" if os.environ.get("MANAGER_MODE", "local").strip().lower() == "accounts" else "local")
    if app.config["MANAGER_MODE"] == "accounts":
        app.register_blueprint(account_bp)
    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp)

    @app.after_request
    def _private_account_pages(response):
        from flask import request
        if request.path.startswith("/account"):
            response.headers["Cache-Control"] = "private, no-store"
            response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response

    from .cli import register_cli
    register_cli(app)
