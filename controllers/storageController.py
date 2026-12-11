
import os
import uuid
from werkzeug.utils import secure_filename
from supabase import create_client, Client


class StorageController:
    BUCKET_NAME = os.getenv("SUPABASE_BUCKET", "fotosSENA")

    @staticmethod
    def getCliente() -> Client:
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")

        if not url or not key:
            raise ValueError("Faltan SUPABASE_URL o SUPABASE_KEY en las variables de entorno")

        return create_client(url, key)

    @staticmethod
    def subirFotoUsuario(fileFoto, identificacion: str) -> str:
        """
        Sube un archivo de imagen al bucket fotosSENA
        y retorna su URL pública.
        """

        if not fileFoto or not fileFoto.filename:
            return None

        supabase = StorageController.getCliente()

        nombreSeguro = secure_filename(fileFoto.filename)
        extension = os.path.splitext(nombreSeguro)[1].lower()
        rutaEnBucket = f"{identificacion}_{uuid.uuid4().hex[:8]}{extension}"

        contenidoBytes = fileFoto.read()
        contentType = fileFoto.mimetype or "application/octet-stream"

        supabase.storage.from_(StorageController.BUCKET_NAME).upload(
            path=rutaEnBucket,
            file=contenidoBytes,
            file_options={
                "content-type": contentType,
                "upsert": "true"
            }
        )

        urlPublica = supabase.storage.from_(
            StorageController.BUCKET_NAME
        ).get_public_url(rutaEnBucket)

        return urlPublica
