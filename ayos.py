import os
import sys
import subprocess
import webview

def ruta_recurso(relativa: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, relativa)

SHUTDOWN_CMD = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "System32", "shutdown.exe")

class ShutdownAPI:
    def programar_apagado(self, minutos: int):
        try:
            mins = int(minutos)
            if mins < 1:
                return{
                    "mensaje": "Ingresa al menos 1 minuto.",
                    "activo": False,
                    "segundos": 0
                }
            segundos = int(minutos)*60
            res = subprocess.run(
                [SHUTDOWN_CMD, "/s", "/t", str(segundos)],
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            if res.returncode == 0:
                return {
                    "mensaje": f"Apagado programado en {mins} min.",
                    "activo": True,
                    "segundos": segundos
                }
            if res.returncode == 1190:
                return {
                    "mensaje": "Ya hay un apagado programado.",
                    "activo": True,
                    "segundos": 0
                }
            return {
                "mensaje": f"Error al programar (código {res.returncode}).",
                "activo": False,
                "segundos": 0
            }
        except Exception as e:
            return {
                "mensaje": f"Error: {e}",
                "activo": False,
                "segundos": 0
            }

    def cancelar_apago(self):
        try:
            res = subprocess.run(
                [SHUTDOWN_CMD, "/a"],
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            if res.returncode == 0:
                return {"mensaje": "Apagado cancelado.", "activo": False}
            if res.returncode == 1116:
                return {"mensaje": "No había ningún apagado programado.", "activo": False}
            return {
                "mensaje": f"No se pudo cancelar (codigo {res.returncode}).", "activo": True
            }
        except Exception as e:
            return {"mensaje": f"Error: {e}", "activo": True}

    def cerrar_app(self):
        webview.windows[0].destroy()

if __name__ == "__main__":
    api = ShutdownAPI()
    webview.create_window(
        "Timer de Apagado",
        url=ruta_recurso("web/index.html"),
        js_api=api,
        width=360,
        height=460,
        resizable=False,
        frameless=True
    )
    webview.start()