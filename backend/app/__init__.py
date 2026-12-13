"""PantryPal Flask application factory."""

from flask_migrate import Migrate
from flask import Flask
from flask_cors import CORS

from .config import Config
from .models import db

migrate = Migrate()



def create_app(config_object=Config):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app, origins = app.config["CORS_ORIGINS"])

    from .routes import api
    from .recipes import recipes_api
    from .shopping import shopping_api
    app.register_blueprint(api, url_prefix="/api")
    app.register_blueprint(recipes_api, url_prefix="/api")
    app.register_blueprint(shopping_api, url_prefix="/api")

    return app
