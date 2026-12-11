from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
from database import db
from flask_jwt_extended import JWTManager
import os
from urllib.parse import quote_plus
from models import personaModel, usuarioModel

load_dotenv(override=True)


api = Flask(__name__)

api.config['UPLOAD_FOLDER'] = './static/fotos/'

CORS(api, resources={
    r"/static/*": {"origins": "*"},
    r"/api/*": {"origins": "*"}
})

DB_USER = os.getenv("DB_USER")
DB_NAME = os.getenv("DB_NAME") 
DB_PORT = os.getenv("DB_PORT", "5432")
DB_PASSWORD = quote_plus(os.getenv("DB_PASSWORD") or "")
DB_HOST = os.getenv("DB_HOST")

api.config['SQLALCHEMY_DATABASE_URI'] = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

api.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(api)

api.config['JWT_SECRET_KEY'] = os.getenv("JWT_SECRET_KEY")
jwt = JWTManager(api)

# Importar modelos
with api.app_context():
    db.create_all()

# Registrar rutas
from routers.usuarioRouter import usuarioRuta

api.register_blueprint(usuarioRuta)

@api.route('/')
def inicio_api():
    return "API Flask funcionando correctamente"

if __name__ == '__main__':
    api.run(port=5000, debug=True)