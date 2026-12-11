import os
import random
import string
import yagmail

from controllers.storageController import StorageController
from database import db
from models.personaModel import Persona
from models.usuarioModel import Usuario


class UsuarioController:

    @staticmethod
    def generarPasswordTemporal(longitud=8):
        caracteres = string.ascii_letters + string.digits + "!@#$*"
        return "".join(random.choice(caracteres) for _ in range(longitud))

    @staticmethod
    def enviarCredencialesAlCorreo(destinatario, username, password):
        try:
            userCorreo = os.getenv('USER_EMAIL')
            passwordCorreo = os.getenv('PASSWORD_EMAIL')

            if not userCorreo or not passwordCorreo:
                print("Advertencia: Credenciales de correo no configuradas en .env")
                return False

            email = yagmail.SMTP(
                user=userCorreo,
                password=passwordCorreo
            )

            asunto = "Credenciales de Acceso - Sistema"

            mensaje = f"""
            Hola,

            Se ha registrado exitosamente en el sistema.

            Usuario: {username}
            Contraseña temporal: {password}

            Por favor, ingrese a la plataforma y cambie su contraseña.
            """

            email.send(
                to=destinatario,
                subject=asunto,
                contents=mensaje
            )

            return True

        except Exception as e:
            print(f"Error al enviar correo: {str(e)}")
            return False

    @staticmethod
    def registrarUsuario(data, fileFoto=None):

        identificacion = data.get('identificacion')
        nombres = data.get('nombres')
        apellidos = data.get('apellidos')
        correo = data.get('correo')
        username = data.get('username')
        tipo = data.get('tipo')

        # Validar campos obligatorios
        if not all([identificacion, nombres, apellidos, correo, username, tipo]):
            return {"error": "Faltan campos obligatorios para el registro"}, 400

        # Validar identificación duplicada
        if Persona.query.filter_by(identificacion=identificacion).first():
            return {"error": "La identificación ya se encuentra registrada"}, 400

        # Validar correo duplicado
        if Persona.query.filter_by(correo=correo).first():
            return {"error": "El correo electrónico ya se encuentra registrado"}, 400

        # Validar username duplicado
        if Usuario.query.filter_by(username=username).first():
            return {"error": "El nombre de usuario ya existe"}, 400

        try:
            # Procesar fotografía opcional en Supabase
            rutaFoto = None

            if fileFoto and fileFoto.filename:
                try:
                    rutaFoto = StorageController.subirFotoUsuario(
                        fileFoto, identificacion
                    )
                except Exception as e:
                    return {
                        "error": f"Error al subir la foto a Supabase Storage: {str(e)}"
                    }, 500

            # Crear persona
            nuevaPersona = Persona(
                identificacion=identificacion,
                nombres=nombres,
                apellidos=apellidos,
                correo=correo,
                foto=rutaFoto
            )

            db.session.add(nuevaPersona)
            db.session.flush()

            # Generar contraseña temporal
            passwordTemporal = UsuarioController.generarPasswordTemporal()

            # Crear usuario
            nuevoUsuario = Usuario(
                idPersona=nuevaPersona.idPersona,
                username=username,
                tipo=tipo,
                estado='Activo'
            )

            # Encriptar contraseña
            nuevoUsuario.setPassword(passwordTemporal)

            db.session.add(nuevoUsuario)

            # Guardar en PostgreSQL
            db.session.commit()

            # Enviar credenciales
            correoEnviado = UsuarioController.enviarCredencialesAlCorreo(
                correo,
                username,
                passwordTemporal
            )

            mensaje = "Usuario registrado correctamente."

            if correoEnviado:
                mensaje += " Las credenciales fueron enviadas al correo."
            else:
                mensaje += " No se pudo enviar el correo."

            return {
                "mensaje": mensaje,
                "usuario": nuevoUsuario.toDict()
            }, 201

        except Exception as e:
            db.session.rollback()

            return {
                "error": f"Error interno al registrar usuario: {str(e)}"
            }, 500

    @staticmethod
    def validarCredenciales(username, password):

        usuario = Usuario.query.filter_by(username=username).first()

        if not usuario or not usuario.checkPassword(password):
            return {"error": "Credenciales inválidas"}, 401

        if usuario.estado != 'Activo':
            return {"error": "El usuario se encuentra inactivo"}, 403

        return usuario
#recuperar contraseña
    @staticmethod
    def recuperarPassword(identificacion, correo):
        if not identificacion or not correo:
            return {"error": "Se requiere la identificación y el correo electrónico"}, 400

        try:
            # Buscar la persona validando ambos datos por seguridad
            persona = Persona.query.filter_by(
                identificacion=identificacion,
                correo=correo
            ).first()

            if not persona or not persona.usuarios:
                return {"error": "Los datos no coinciden con ningún usuario registrado"}, 404

            usuario = persona.usuarios

            if usuario.estado != 'Activo':
                return {"error": "El usuario se encuentra inactivo"}, 403

            # Generar y encriptar nueva contraseña temporal
            nuevaPassword = UsuarioController.generarPasswordTemporal()
            usuario.setPassword(nuevaPassword)
            db.session.commit()

            # Enviar al correo registrado
            correoEnviado = UsuarioController.enviarCredencialesAlCorreo(
                destinatario=persona.correo,
                username=usuario.username,
                password=nuevaPassword
            )

            return {
                "mensaje": "Se ha enviado una nueva contraseña temporal a tu correo",
                "correoEnviado": correoEnviado
            }, 200

        except Exception as e:
            db.session.rollback()
            return {"error": f"Error al recuperar contraseña: {str(e)}"}, 500
        
        #verificacion de rol
    @staticmethod
    def verificarTipoUsuario(username):
        if not username:
            return {"error": "Se requiere el nombre de usuario"}, 400

        try:
            usuario = Usuario.query.filter_by(username=username).first()

            if not usuario:
                return {"error": "Usuario no encontrado"}, 404

            es_instructor = usuario.tipo == 'Instructor'
            es_aprendiz = usuario.tipo == 'Aprendiz'

            return {
                "username": usuario.username,
                "tipo": usuario.tipo,
                "esInstructor": es_instructor,
                "esAprendiz": es_aprendiz
            }, 200

        except Exception as e:
            return {"error": f"Error al consultar el tipo de usuario: {str(e)}"}, 500