from urllib.parse import parse_qs
from zUtils import cargar_pagina, usuario, contexto
from zUtils.out import out, ERROR


# todo: enviar al referer
def login(usuario: usuario.Usuario, contexto: contexto.Contexto):

    if usuario.command == "GET":
        usuario.send_headers({"Content-type": "text/html; charset=utf-8"})
        cargar_pagina.cargar_pagina("/login.html", usuario=usuario, contexto=contexto, auto=True)

    elif usuario.command == "POST":

        len_data = int(usuario.headers["Content-Length"])
        data = usuario.servidor.rfile.read(len_data)
        data = parse_qs(data)


        # ver si las credenciales son correctas
        creds = [
            data[b"usuario"][0].decode(),
            data[b"contrasena"][0].decode()
        ]
        token = usuario.check_creds(creds)
        # las credenciales son correctas
        if len(token)>=5:
            usuario.send_headers({"Set-Cookie": [f"user_token={token}; Path=/; Max-Age={contexto.cookie_time}",
                                                f"nombre={creds[0]}; Path=/; Max-Age={contexto.cookie_time}"],
                                    "Location" : contexto.url},
                                response_code=301)

        # la contraseña o usuarios son incorrectos
        else:
            usuario.send_headers({"Location": "/login"}, response_code=301)

    else:
        out(ERROR, f"Metodo desconocido de {usuario.servidor.client_address[0]} : {usuario.command}")