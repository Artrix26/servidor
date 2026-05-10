import zUtils.usuario as user
import zUtils.contexto as ctx
import csv, time


def users_only(func):
    """funcion que verifica si un cliente tiene el token necesario"""
    def wrapper(*args, **kwargs):
        usuario: user.Usuario = kwargs.get("usuario", None)
        contexto: ctx.Contexto = kwargs.get("contexto", None)

        if not usuario or not contexto:
            print(f"\033[0;33m[WARN] El wrapper de solo usuarios no ha podido conseguir contexto o el usuario de {{{func.__name__}}}, usuario={usuario}, contexto={contexto}\033[0;0m")
            return

        es_usuario = False

        if not usuario.token:
            es_usuario = False
        else:
            with open(contexto.tokens, "r", newline="", encoding="utf-8") as f:
                data = csv.reader(f)
                for linea in data:

                    if linea[0] == usuario.token:
                        if time.time() - int(linea[1].split(".")[0]) < contexto.cookie_time:
                            es_usuario = True
                            break
                        else:
                            es_usuario = False

        if es_usuario:

            return func(*args, **kwargs)
        else:
            usuario.send_headers({"Location": "/login"}, response_code=301)
            return None

    return wrapper
