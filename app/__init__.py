from flask import Flask, request, make_response
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from datetime import timedelta
from dotenv import load_dotenv
import os

db = SQLAlchemy()
bcrypt = Bcrypt()
jwt = JWTManager()

def create_app():
    load_dotenv()

    app = Flask(__name__, instance_relative_config=True)

    # BD dentro de instance/
    db_path = os.path.join(app.instance_path, 'appadel.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'cambia-esto-por-algo-seguro')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=4)

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)

    # ⭐ CORS PERFECTO
    CORS(
        app,
        resources={r"/*": {"origins": "*"}},
        supports_credentials=True,
        expose_headers=["Content-Type", "Authorization"],
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    )

    # ⭐ SOLUCIÓN CRÍTICA: permitir OPTIONS sin autenticación
    @app.before_request
    def handle_preflight():
        if request.method == "OPTIONS":
            response = make_response()
            response.headers["Access-Control-Allow-Origin"] = "*"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
            return response

    # Blueprints
    from .auth_routes import auth_bp
    from .court_routes import court_bp
    from .horario_routes import horario_bp
    from .extras_routes import extras_bp
    from .reservation_routes import reservation_bp
    from .admin_routes import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(court_bp, url_prefix='/pistas')
    app.register_blueprint(horario_bp, url_prefix='/horarios')
    app.register_blueprint(extras_bp, url_prefix='/extras')
    app.register_blueprint(reservation_bp, url_prefix='/reservas')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    with app.app_context():
        db.create_all()

    return app
