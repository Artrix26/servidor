import os
from urllib.parse import quote
from zUtils import contexto, usuario, cargar_pagina, users_only


def cargar_titulo(path: str):
    titulo = '<h2><a class="titulo" href=/>..</a>/'
    path_split = path.split("/")
    path_split = list(filter(None, path_split))
    for n, dir in enumerate(path_split):
        href = "".join(x + "/" for x in path_split[:n + 1])
        titulo += f'<a class="titulo" href=/?path={quote(href)}>{dir}</a>/'

    return titulo + "</h2>"


def cargar_carpeta(ruta: str, path: str, contexto: contexto.Contexto):
    dir_data = ""
    if os.path.exists(ruta) and os.path.isdir(ruta):

        archivos = []
        carpetas = []
        archivos_txt = ""
        carpetas_txt = ""

        for item in os.listdir(ruta):
            if os.path.isfile(ruta + "/" + item):
                archivos.append(item)
            else:
                carpetas.append(item)

        if archivos is not None:
            archivos.sort()
            for item in archivos:
                item_path = quote(path + "/" + item)
                delete_path = quote(path + "/" + item)
                if item.endswith(".pdf"):
                    icon = "🔴"
                elif item.endswith(".pptx"):
                    icon = "🟠"
                elif item.endswith(".docx") or item.endswith(".jpg") or item.endswith(".png"):
                    icon = "🔵"
                else:
                    icon = "📄"
                archivos_txt += (
                    f'<div class="item-row">'
                    f'<a class="archivos" href=/download?path={item_path}>{icon}{item}</a>'
                    f'<a class="btn-delete" href=/delete?path={delete_path} title="Eliminar" onclick="return confirm(\'¿Eliminar el archivo {item.upper()}?\')">🗑️</a>'
                    f'</div>'
                )

        if carpetas is not None:
            carpetas.sort()
            for item in carpetas:
                item_path = quote(path + "/" + item)
                delete_path = quote(path + "/" + item)
                carpetas_txt += (
                    f'<div class="item-row">'
                    f'<a class="archivos" href=/?path={item_path}>📁{item}</a>'
                    f'<a class="btn-delete" href=/delete?path={delete_path} title="Eliminar" onclick="return confirm(\'¿Eliminar la carpeta {item.upper()} y todo su contenido?\')">🗑️</a>'
                    f'</div>'
                )

        if contexto.files_first:
            dir_data += archivos_txt
            dir_data += carpetas_txt
        else:
            dir_data += carpetas_txt
            dir_data += archivos_txt

    else:
        dir_data += f"<p>la ruta '{path}' no es una carpeta o no existe</p>"

    return dir_data


@users_only.users_only
def home(usuario: usuario.Usuario, contexto: contexto.Contexto):
    path = usuario.querry.get("path", "")
    if path:
        if not path[0].startswith("/"):
            path = "/" + path[0]
        else:
            path = path[0]


    abs_path = os.path.abspath(contexto.file_path + path)
    if os.path.abspath(contexto.file_path) != os.path.commonpath([contexto.file_path, abs_path]):
        usuario.send_headers({"Location": f"{contexto.url}"}, response_code=301)
        return

    titulo = cargar_titulo(path)
    dir_data = cargar_carpeta(contexto.file_path + path, path, contexto)

    usuario.send_headers({"Content-type": "text/html"})
    cargar_pagina.cargar_pagina("/home.html", usuario=usuario, contexto=contexto, auto=True,
                                titulo=titulo, dir_data=dir_data, path=path)