from zUtils import contexto, usuario, users_only
from zUtils.out import out, INFO
import os
from shutil import rmtree


@users_only.users_only
def delete(usuario: usuario.Usuario, contexto: contexto.Contexto):
    # comprobamos que se indique una ruta
    try:
        path = usuario.querry["path"][0]
    except KeyError:
        usuario.send_headers({"Content-type": "text"}, response_code=400)
        usuario.write(b"No se ha encontrado PATH en la querry")
        return

    # comprobamos que la ruta exista
    if not os.path.exists(contexto.file_path + path):
        usuario.send_headers({"Content-type": "text"}, response_code=400)
        usuario.write(path.encode() + b" No existe")
        return

    # comprobamos que la ruta sea valida
    abs_path = os.path.abspath(contexto.file_path + path)
    if os.path.abspath(contexto.file_path) != os.path.commonpath([contexto.file_path, abs_path]):
        usuario.send_headers({"Content-type": "text"}, response_code=400)
        usuario.write(path.encode() + b" No existe")
        return

    # eliminamos
    if os.path.isfile(abs_path):
        os.remove(abs_path)
    else:
        rmtree(abs_path)
    out(INFO, f"Se ha eliminado [{abs_path}]")

    # reenviamos
    if usuario.headers["Referer"]:
        url = usuario.headers["Referer"]
    else:
        url = contexto.url

    usuario.send_headers({"Location": url}, response_code=301)