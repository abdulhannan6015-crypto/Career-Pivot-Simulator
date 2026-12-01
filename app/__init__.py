from flask import Flask
from pathlib import Path
from .db import init_db

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="career-pivot-local-dev-key-change-before-deployment",
        MAX_CONTENT_LENGTH=4 * 1024 * 1024,
        DATABASE=str(Path(app.instance_path) / "career_pivot.sqlite"),
    )
    if test_config:
        app.config.update(test_config)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    init_db(app)
    from .routes import bp
    app.register_blueprint(bp)
    return app
