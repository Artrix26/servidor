import re
import zUtils.contexto as contexto
import zUtils.usuario as usuario


def cargar_pagina(filename: str, contexto: contexto.Contexto, usuario: usuario.Usuario, auto=False, **kwargs:str) -> str|None:
    """filename debe tener la estructura /filename.html"""
    regex = r"\{\{%\s*(.*?)\s*%\}\}"
    try:
        with open(contexto.html_path + filename, "r", encoding="UTF-8") as f:
            data = f.read()
    except FileNotFoundError:
        print(f'\033[0;31m[ERROR] El archivo "{contexto.html_path + filename}" no existe\033[0;0m')
        return

    coincidencias = re.findall(regex, data)
    for coincidencia in coincidencias:
        c_split = coincidencia.split(".")
        if c_split[0] == "contexto":
            data = data.replace("{{% " + coincidencia + " %}}", contexto.__getattribute__(c_split[1]))
        elif c_split[0] == "usuario":
            if c_split[1].startswith("cookies[") and c_split[1].endswith("]"):
                data = data.replace("{{% " + coincidencia + " %}}", usuario.cookies[c_split[1][8:-1]])
            else:
                data = data.replace("{{% " + coincidencia + " %}}", usuario.__getattribute__(c_split[1]))
        else:
            try:
                data = data.replace("{{% " + coincidencia + " %}}", kwargs[coincidencia])
            except KeyError:
                continue
            except Exception as e:
                print(f"[ERROR] Error desconocido al parsear la informacion: {e}")

    if auto:
        usuario.servidor.wfile.write(data.encode("utf-8"))
    else:
        return data
