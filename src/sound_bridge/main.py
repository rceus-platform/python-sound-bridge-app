from flask import Flask

from config.settings import settings
from sound_bridge.api.auth_spotify import spotify_auth_bp
from sound_bridge.api.health import health_bp
from sound_bridge.api.spotify_liked_songs import spotify_liked_bp
from sound_bridge.api.sync import sync_bp
from sound_bridge.api.users import users_bp


def create_app():
    app = Flask(__name__)

    app.config["DEBUG"] = settings.DEBUG
    app.config["SECRET_KEY"] = settings.SECRET_KEY

    app.register_blueprint(health_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(spotify_auth_bp)
    app.register_blueprint(sync_bp)
    app.register_blueprint(spotify_liked_bp)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=3000)
correct
