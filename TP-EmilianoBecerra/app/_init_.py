from flask import Flask, jsonify
from .config import Config
from .extensions import db, migrate, redis_client
from .blueprints import users as users_bp, habitaciones as hab_bp, reservas as res_bp

def create_app():
    app = Flask(_name_)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    redis_client.init_app(app)

    # Registramos los blueprints usando la variable bluesprint
    app.register_blueprint(users_bp.bluesprint, url_prefix='/usuarios')
    app.register_blueprint(hab_bp.bluesprint, url_prefix='/habitaciones')
    app.register_blueprint(res_bp.bluesprint, url_prefix='/reservas')

    @app.route('/')
    def index():
        return jsonify({"mensaje":"API Hotel OK"})

    return app

# WSGI entrypoint
app = create_app()