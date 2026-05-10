from http.server import BaseHTTPRequestHandler
import zRespuestas as r
from zUtils.out import out, INFO, WARN, ERROR


# todo: implementar anti ddos
class Server(BaseHTTPRequestHandler):

    def do_GET(self):
        r.delegar(self)

    def do_POST(self):
        self.do_GET()

    def log_message(self, format, *args):
        out(INFO, f"{self.client_address[0]:<15} ({self.command:>4} {args[1]}) {args[0]}")