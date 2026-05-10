# ./zRespuestas/upload.py
# ultima actualizacion 09/05/2026

from zUtils import users_only, usuario, contexto, cargar_pagina
from zUtils.out import out, INFO
from urllib.parse import urlparse, parse_qs, quote
import re, os


def __parse_info(data: bytes, boundary: bytes):
    """
    {
        "filename": (bytes),
        "content-type": (bytes),
        "data": (bytes)
    }
    """
    # Aseguramos que el boundary incluya los guiones si no vienen
    if not boundary.startswith(b'--'):
        boundary = b'--' + boundary

    # Dividimos. El último elemento suele ser '--\r\n' o similar, lo filtramos.
    files_data = data.split(boundary)[1:]
    sorted_data = []

    for file_data in files_data:
        # Si el bloque está vacío o es el cierre final '--', saltar
        if len(file_data) < 10:
            continue

        # Extraer metadatos (usamos re.S por si acaso, aunque aquí no suele ser crítico)
        filename_match = re.search(br'filename="([^"]+)"', file_data)
        ctype_match = re.search(br'Content-Type: ([^\r\n]+)', file_data)

        if filename_match and ctype_match:
            # EL TRUCO: El contenido empieza SIEMPRE después de \r\n\r\n
            # Buscamos la posición de esa doble línea
            header_end_match = re.search(br'\r\n\r\n', file_data)

            if header_end_match:
                start_pos = header_end_match.end()
                # El contenido es desde el final de los headers hasta el final del bloque
                # (restando el \r\n que pone el navegador antes del boundary)
                payload = file_data[start_pos:].rstrip(b'\r\n--')

                sorted_data.append({
                    "filename": filename_match.group(1),
                    "content-type": ctype_match.group(1),
                    "data": payload
                })

    return sorted_data


@users_only.users_only
def upload(usuario: usuario.Usuario, contexto: contexto.Contexto):
    if usuario.command == "GET":

        path = usuario.querry.get("path", "")
        if path:

            if path[0].endswith("/"):
                path = path[0][:-1]

            else:
                path = path[0]

            if not path.startswith("/"):
                path = "/" + path

        usuario.send_headers({"Content.type": "text/html"})
        cargar_pagina.cargar_pagina("/upload.html", usuario=usuario, contexto=contexto, path=path, auto=True)

    elif usuario.command == "POST":

        if usuario.headers["Content-Length"] and usuario.headers["Referer"] and usuario.headers["Content-Type"]:
            len_data = int(usuario.headers["Content-Length"])
            _path = urlparse(usuario.headers["Referer"])
            path = parse_qs(_path.query).get("path", "")
            boundary = usuario.headers["Content-Type"].split(";")[1].replace("boundary=", "")

            if path:
                path = path[0]
                if path.endswith("/"):
                    path = path[:-1]

        else:
            # 400 -> bad request
            usuario.send_headers({}, response_code=400)
            return

        data = __parse_info(data=usuario.servidor.rfile.read(len_data),
                            boundary=boundary.strip().encode())

        for file in data:
            # quitamos el nombre de la carpeta en la que esta contenido td ya que no interesa
            filename = "/"+"".join(x+"/" for x in file["filename"].decode("utf-8").replace("\\", "/").split("/"))[:-1]
            dirname = contexto.file_path + path + "".join(x+"/" for x in filename.split("/")[:-1])[:-1]
            filename = os.path.abspath(contexto.file_path + path +filename)
            # ver si el archivo esta fuera de los limites
            if not os.path.abspath(contexto.file_path) == os.path.commonpath([contexto.file_path, filename]):
                usuario.send_headers({}, response_code=400)
                return

            if not os.path.exists(dirname):
                os.makedirs(dirname)
                out(INFO, f"Se ha creado la ruta [{dirname}]")

            with open(filename, "wb") as f:
                f.write(file["data"])

        usuario.send_headers({"Location": f"/?path={quote(path)}"}, response_code=301)
        return