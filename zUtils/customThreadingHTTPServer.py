# ./zUtils/customThreadingHTTPServer.py
# se implementa la funcion de aceptar conexiones solo desde espanha

from http.server import ThreadingHTTPServer
from zUsuarios.guardian import guardian


class CustomThreadingHTTPServer(ThreadingHTTPServer):

    def verify_request(self, request, client_address):
        return guardian.verificar_ip(client_address[0])