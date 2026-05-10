# ./zUtils/contexto.py
# clase central que se encarga de la configuracion del sistema
import json, sys


class Contexto:

    def __init__(self):
        self.__cd = "".join(x + "/" for x in __file__.replace("\\", "/").split("/")[:-2])[:-1]
        try:
            with open(self.__cd + "/config.json", "r") as f:
                self.data = json.load(f)
        except FileNotFoundError:
            print("\033[0;31m[ERROR] No se pudo encontrar el archivo de configuracion\033[0;0m")
            sys.exit(1)

        """duckdns"""
        self.dominio = self.data["duckdns"]["dominio"]
        self.duckdns_token = self.data["duckdns"]["duckdns_token"]
        self.duckdns_url = self.data["duckdns"]["url"]

        """upnp"""
        self.upnp = self.data["upnp"]["do_upnp"]
        self.puerto_interno = self.data["upnp"]["puerto_interno"]
        self.puerto_externo = self.data["upnp"]["puerto_externo"]
        self.descripcion = self.data["upnp"]["descripcion"]

        """html"""
        self.fuente = self.data["html"]["fuente_de_letra"]
        self.files_first = self.data["html"]["files_first"]
        self.html_path = self.__cd + self.data["html"]["html_path"]


        """certificados"""
        self.cert_path = self.__cd + self.data["certificados"]["cert_path"]
        self.cert = self.cert_path + self.data["certificados"]["cert_name"]
        self.priv_key = self.cert_path + self.data["certificados"]["priv_key_name"]
        self.pswd = self.data["certificados"]["pswd"]

        """guardian y usuarios"""
        self.guardian_url = self.data["guardian"]["url"]
        self.users_path = self.__cd + self.data["guardian"]["user_data_path"]
        self.users = self.users_path + self.data["guardian"]["user_data_name"]
        self.tokens = self.users_path + self.data["guardian"]["token_name"]
        self.whiteList = self.users_path + self.data["guardian"]["white_list_name"]

        """configuracion interna"""
        self.privado = self.data["privado"]
        self.print = self.data["print"]
        self.log = self.data["log"]
        self.cookie_time = self.data["cookie_time"]

        """archivos de manera interna"""
        self.cd = self.data["cd"]
        if not self.cd == self.__cd:
            print(f'\033[0;33m[WARN] Incongruencia entre cd´s. Se usara "{self.__cd}"\033[0;0m')
            self.cd = self.__cd

        self.file_path = self.data["file_path"]

        """variables compuestas por otras nativas"""
        if self.privado:
            from socket import gethostbyname, gethostname
            self.url = f"http://{gethostbyname(gethostname())}:{self.puerto_interno}"
        else:
            self.url = f"https://{self.dominio}:{self.puerto_externo}/"

    def refresh(self):
        """variables compuestas por otras nativas"""
        if self.privado:
            from socket import gethostbyname, gethostname
            self.url = f"http://{gethostbyname(gethostname())}:{self.puerto_interno}"
        else:
            self.url = f"https://{self.dominio}:{self.puerto_externo}/"


ctx = Contexto()
