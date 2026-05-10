from zUtils.contexto import ctx
from zUtils.servidor import Server
from zUtils.customThreadingHTTPServer import CustomThreadingHTTPServer as CTHTTPS
from zUtils.out import out, INFO, WARN, ERROR
import requests, ssl

out(INFO, not_exist=True)

try:
    import miniupnpc
except ModuleNotFoundError:
    out(ERROR, "No se pudo importar miniupnpc")
    ctx.privado = True
    ctx.refresh()

from http.server import ThreadingHTTPServer


def crear_upnp(puerto_interno: int, puerto_externo: int, descripcion: str, protocolo="TCP"):

    out(INFO, f"Creando UPNP para {{www -> {puerto_externo} -> {puerto_interno}}}")

    try:
        u = miniupnpc.UPnP()
        u.discoverdelay = 2000

        ndevices = u.discover()  # descubrir dispositivos
        if ndevices == 0:
            out(ERROR, "No se encontró ningún dispositivo UPnP en la red")
            return False

        u.selectigd()  # seleccionar el router
        local_ip = u.lanaddr
        external_ip = u.externalipaddress()

        result = u.addportmapping(
            puerto_externo,
            protocolo,
            local_ip,
            puerto_interno,
            descripcion,
            ''  # Remote host (vacío permite cualquier origen)
        )

        if result:
            out(INFO, "UPNP creado existosamente")
            return True
        else:
            out(WARN, "UPNP reconcido pero rechazado por el router")
            return False

    except Exception as e:
        out(ERROR, f"Error desconocido al abrir UPNP: {e}")
        return False


def main_https():

    # actualizar la ip del dominio
    out(INFO, "Actualizando IP de duckdns")
    r = requests.get(ctx.duckdns_url.format(ctx.dominio, ctx.duckdns_token))
    out(INFO, "IP de duckdns actualizada")

    # hacer port forwarding si procede
    if ctx.upnp:
        crear_upnp(ctx.puerto_interno, ctx.puerto_externo, ctx.descripcion)

    # crear socket y envolverlo con ssl/tls
    out(INFO, "Creando socket y envolviendolo")
    http = ThreadingHTTPServer(("0.0.0.0", ctx.puerto_interno), Server)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(
        certfile=ctx.cert,
        keyfile=ctx.priv_key,
        password=ctx.pswd
    )
    http.socket = context.wrap_socket(http.socket, server_side=True)
    out(INFO, "Socket envuelto correctamente")
    out(INFO, f"La ruta de archivos es {ctx.file_path}")
    print(ctx.url)
    http.serve_forever()


def main_privado():
    from socket import gethostbyname, gethostname

    out(INFO, f"La ruta de archivos es {ctx.file_path}")
    out(INFO, "Creando socket en localhost")
    http = CTHTTPS((gethostbyname(gethostname()), ctx.puerto_interno), Server)
    print("\033[0;32m" + ctx.url + "\033[0;0m")
    http.serve_forever()


if __name__ == "__main__":
    if ctx.privado:
        main_privado()
    else:
        main_https()
