from zUtils.contexto import ctx
import time, datetime

DEBUG = 0
INFO = 1
WARN = 2
ERROR = 3
CRITICAL = 4

code = {
    DEBUG: "[DEBUG]",
    INFO:  "[INFO ]",
    WARN:  "\033[0;33m[WARN ]\033[0;0m",
    ERROR: "\033[0;31m[ERROR]\033[0;0m",
    CRITICAL: "\033[0;31m¡[\033[0;33mCRITICAL\033[0;31m]!\033[0;0m"
}


def out(level: int, *args, **kwargs):
    """
    not_exists (bool) (optional) : para crear el archivo si no existe
    """
    t = datetime.datetime.fromtimestamp(time.time())
    t = t.strftime("%d-%m %H:%M:%S")

    if kwargs.get("not_exist", False):
        filepath = ctx.file_path + "/log.txt"
        with open(filepath, "w") as f:
            f.write(f"-----[{t}]---- Log creado en {filepath}\n")
    else:
        if ctx.print:
            print(code[level], f"[{t}]", *args)
        if ctx.log:
            with open(ctx.file_path + "/log.txt", "a") as f:
                string = f"{code[level]} [{t}] "
                string = string+"".join(x for x in args) + "\n"
                f.write(string)
