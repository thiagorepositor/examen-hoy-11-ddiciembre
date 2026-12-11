from flask import Blueprint, request, jsonify
from controllers.usuarioController import UsuarioController
from flask_jwt_extended import create_access_token

usuarioRuta = Blueprint('usuarioRuta', __name__)

@usuarioRuta.route('/api/usuarios', methods=['POST'])
def registrarUsuario():

    if request.content_type and 'multipart/form-data' in request.content_type:
        data = request.form.to_dict()
        fileFoto = request.files.get('fileFoto')
    else:
        data = request.get_json() or {}
        fileFoto = None

    resultado, status_code = UsuarioController.registrarUsuario(data, fileFoto)

    return jsonify(resultado), status_code

@usuarioRuta.route('/api/auth/login', methods=['POST'])
def login():

    data = request.get_json() or {}

    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({
            "error": "Se requiere username y password"
        }), 400

    resultado = UsuarioController.validarCredenciales(
        username,
        password
    )

    if isinstance(resultado, tuple):
        return jsonify(resultado[0]), resultado[1]

    usuario = resultado

    # Crear token de acceso
    tokenAcceso = create_access_token(
        identity=str(usuario.idUsuario)
    )

    return jsonify({
        "mensaje": "Inicio de sesión exitoso",
        "tokenAcceso": tokenAcceso,
        "usuario": usuario.toDict()
    }), 200
#recuperar contraseña
@usuarioRuta.route('/api/auth/recuperar-password', methods=['POST'])
def recuperarPassword():
    data = request.get_json() or {}
    identificacion = data.get('identificacion')
    correo = data.get('correo')

    resultado, status_code = UsuarioController.recuperarPassword(identificacion, correo)
    return jsonify(resultado), status_code

#verificacion de rol
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

# Opción A: Consultar el rol por username (GET /api/usuarios/rol/andres)
@usuarioRuta.route('/api/usuarios/rol/<string:username>', methods=['GET'])
def obtenerRolUsuario(username):
    resultado, status_code = UsuarioController.verificarTipoUsuario(username)
    return jsonify(resultado), status_code