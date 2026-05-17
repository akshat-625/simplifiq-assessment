from flask import Flask

from .config import Config
from .routes import bp as lead_bp


def create_app(config_object: type[Config] = Config) -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config_object)

    app.register_blueprint(lead_bp)

    return app
