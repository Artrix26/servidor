from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from zUtils.contexto import ctx
import random, csv, time, string


class Usuario:

    def __init__(self, servidor: BaseHTTPRequestHandler):
        self.servidor = servidor
        self.__path = urlparse(servidor.path)
        self.path = self.__path.path
        self.main_path = "/" + self.path.split("/")[1]
        self.querry = parse_qs(self.__path.query)  # lo q va despues del ?
        self.command = servidor.command
        self.headers = servidor.headers
        self.cookies = {}
        if "Cookie" in self.headers:
            for cookie in self.headers["Cookie"].split(";"):
                key, value = cookie.split("=")
                self.cookies[key.strip()] = value.strip()

        self.token = self.cookies.get("user_token", None)

    def send_headers(self, header_value: dict[str: list | str], response_code=200, cookies: dict = None):
        self.servidor.send_response(response_code)
        for header in header_value.keys():
            value = header_value[header]
            if type(value) == list:
                for v in value:
                    self.servidor.send_header(header, v)
            else:
                self.servidor.send_header(header, value)
        self.servidor.end_headers()

    def read(self, len:int):
        return self.servidor.rfile.read(len)

    def write(self, data:bytes):
        self.servidor.wfile.write(data)

    def check_creds(self, creds: list[str, str]) -> str:
        with open(ctx.users, "r", newline="", encoding="utf-8") as f:
            data = csv.reader(f)
            for linea in data:
                if linea[0] == creds[0] and linea[1] == creds[1]:
                    self.token = "".join(random.choice(string.ascii_letters) for _ in range(random.randint(15, 30)))
                    with open(ctx.tokens, "a", newline="", encoding="utf-8") as g:
                        g.write(f"{self.token},{time.time()}\n")
                    return self.token
            return "err"
