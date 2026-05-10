from zUtils import contexto, usuario, users_only
import os, zipfile, io


def __obtener_zip_en_memoria(ruta_carpeta):
    # 1. Creamos el buffer en memoria
    buffer = io.BytesIO()

    # 2. Creamos el archivo ZIP dentro de ese buffer
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for raiz, dirs, archivos in os.walk(ruta_carpeta):
            for archivo in archivos:
                ruta_completa = os.path.join(raiz, archivo)
                # Calculamos la ruta relativa para que el ZIP no tenga rutas absolutas
                ruta_relativa = os.path.relpath(ruta_completa, ruta_carpeta)
                zip_file.write(ruta_completa, ruta_relativa)

    # 3. Volvemos al principio del stream para poder leerlo
    buffer.seek(0)
    return buffer


def __dir(contexto: contexto.Contexto, usuario: usuario.Usuario, dirname: str):
    dirname = dirname.replace("\\", "/")
    zipname = dirname.split("/")[-1] + ".zip"
    data = __obtener_zip_en_memoria(dirname)

    usuario.send_headers({"Content-type": "application/zip",
                          "Content-Disposition": f'attachment; filename="{zipname}"',
                          "Content-Length": str(data.getbuffer().nbytes)})
    usuario.write(data.getvalue())


def __file(contexto: contexto.Contexto, usuario: usuario.Usuario, filename: str):

    filename = filename.replace("\\", "/")
    contenttype = None
    # inline -> abrir ; attachment -> descargar
    modo = "inline"

    if filename.endswith(".pdf"):
        contenttype = "application/pdf"

    elif filename.endswith(".png"):
        contenttype = "application/png"

    elif filename.endswith(".jpg"):
        contenttype = "application/jpeg"

    elif filename.endswith(".txt"):
        contenttype = "text/plain"

    elif filename.endswith(".docx"):
        contenttype = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    elif filename.endswith(".pptx"):
        contenttype = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    else:
        modo = "attachment"
        contenttype = "application/octet-stream"

    fs = os.fstat(os.open(filename, os.O_RDONLY))

    usuario.send_headers({"Content-type": contenttype,
                          "Content-Disposition": f'{modo}; filename="{filename.split("/")[-1]}"',
                          "Content-Length": str(fs.st_size)})

    with open(filename, "rb") as f:
        data = f.read()

    usuario.write(data)


@users_only.users_only
def download(usuario: usuario.Usuario, contexto: contexto.Contexto):
    # comprobamos que se indique una ruta, si no, asumimos que es la carpeta principal
    try:
        path = usuario.querry["path"][0]
    except KeyError:
        path = "/"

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

    if os.path.isfile(abs_path):
        __file(contexto=contexto, usuario=usuario, filename=abs_path)
    else:
        __dir(contexto=contexto, usuario=usuario, dirname=abs_path)
