from zUtils import contexto, usuario


def favicon(contexto: contexto.Contexto, usuario:usuario.Usuario):
    with open(contexto.cd + "/python_18894.ico", "rb") as f:
        data = f.read()

    usuario.send_headers({'Content-type': 'image/x-icon'})
    usuario.servidor.wfile.write(data)