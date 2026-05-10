from zUtils import usuario, contexto, cargar_pagina


def page_not_found(usuario: usuario.Usuario, contexto: contexto.Contexto):
    usuario.send_headers({"Content-type":"text/html; charset=utf-8"}, response_code=404)
    cargar_pagina.cargar_pagina("/page_not_found.html", contexto, usuario, auto=True)

