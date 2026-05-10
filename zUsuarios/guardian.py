# ./zUsuarios/guardian.py
# ultima actualizacion 09/05/2026
# clase que comprueba en customThreadingHTTPServer si una ip dada es valida o no
import requests
from zUtils.contexto import ctx
from zUtils.out import out, INFO, WARN, ERROR
from sys import exit


# todo: si el archivo no funciona buscar todas las ips/ optimizar buscado/ blacklist a ips con muchos 404
class Guardian:
    def __init__(self, filename: str):
        """
        filename (str) = nombre de la lista de ips permitidas
        """
        try:
            with open(filename, "r") as f:
                self.__rdata = f.read()
        except FileNotFoundError:
            out(ERROR, f"\033[0;31m[ERROR] El archivo {filename} no existe, el guardian no puede leer los datos \033[0;0m")
            exit(1)

        self.white_ips = self.__rdata.split("\n")[:-1]

    def verificar_ip(self, ip: str) -> bool:
        for whiteIp in self.white_ips:
            if ip == whiteIp:
                return True

        # la ip no esta en la lista
        url = "http://ip-api.com/json/{}"
        r = requests.get(url.format(ip)).json()
        exito = r.get("status", "fail")

        if exito == "fail":
            # se trata de un error de la url por lo que le dejamos pasar
            out(WARN, f'Error en guardian ({ip}): {r.get("message", "No disp")}')
            return True
        elif exito == "success":
            codigo = r.get("countryCode", "NA")
            if codigo == "ES":
                self.white_ips.append(ip)
                return True
            else:
                out(WARN, f'El guardian ha bloqueado a {ip} -> {codigo}')
                return False


guardian = Guardian(ctx.users_path+ "/whiteList.txt")
