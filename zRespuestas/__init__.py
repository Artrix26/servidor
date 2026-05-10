from http.server import BaseHTTPRequestHandler
from . import home, login, file, favicon, page_not_found, upload, download, delete
from zUtils import usuario as user
from zUtils.contexto import ctx

paths = {
    "/": home.home,
    "/login": login.login,
    "/file": file.file,
    "/download": download.download,
    "/upload":upload.upload,
    "/delete": delete.delete,
    "/favicon.ico": favicon.favicon
         }


def delegar(servidor: BaseHTTPRequestHandler):

    usuario = user.Usuario(servidor)
    try:
        func = paths[usuario.main_path]
    except KeyError:
        func = page_not_found.page_not_found

    func(usuario=usuario, contexto=ctx)