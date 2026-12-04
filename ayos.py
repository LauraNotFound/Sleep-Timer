import ctypes
import json
import os
import sys
import threading
import time
import subprocess
import webview

def ruta_recurso(relativa: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, relativa)

SHUTDOWN_CMD = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "System32", "shutdown.exe")
ESTADO_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "Ayos")
ESTADO_FILE = os.path.join(ESTADO_DIR, "estado.json")

def obtener_boot_timestamp() -> float:
    uptime_seg = ctypes.windll.kernel32.GetTickCount64() / 1000.0
    return time.time() - uptime_seg

def guardar_estado(fin_timestamp: float):
    os.makedirs(ESTADO_DIR, exist_ok=True)
    with open(ESTADO_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "fin_timestamp": fin_timestamp,
            "boot_timestamp": obtener_boot_timestamp()
        }, f)

def limpiar_estado():
    if os.path.exists(ESTADO_FILE):
        try:
            os.remove(ESTADO_FILE)
        except OSError:
            pass

class ShutdownAPI:
    def __init__(self):
        self._win_lock = threading.Lock()
        self._ultimo_estado_ventana = None

    def obtener_estado(self):
        if not os.path.exists(ESTADO_FILE):
            return {"activo": False, "segundos": 0, "mensaje": ""}
        try:
            with open(ESTADO_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            fin_ts = float(data.get("fin_timestamp", 0))
            boot_ts = float(data.get("boot_timestamp", 0))

            if abs(obtener_boot_timestamp() - boot_ts) > 5:
                limpiar_estado()
                return {"activo": False, "segundos": 0, "mensaje": ""}

            restante = int(round(fin_ts - time.time()))
            if restante > 0:
                return {
                    "activo": True,
                    "segundos": restante,
                    "mensaje": "Apagado programado en curso."
                }

            limpiar_estado()
            return {"activo": False, "segundos": 0, "mensaje": ""}
        except Exception:
            limpiar_estado()
            return {"activo": False, "segundos": 0, "mensaje": ""}

    def programar_apagado(self, minutos: int):
        try:
            mins = int(minutos)
            if mins < 1:
                return {
                    "mensaje": "Ingresa al menos 1 minuto.",
                    "activo": False,
                    "segundos": 0
                }

            segundos = mins * 60
            res = subprocess.run(
                [SHUTDOWN_CMD, "/s", "/t", str(segundos)],
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            if res.returncode == 0:
                guardar_estado(time.time() + segundos)
                return {
                    "mensaje": f"Apagado programado en {mins} min.",
                    "activo": True,
                    "segundos": segundos
                }
            if res.returncode == 1190:
                previo = self.obtener_estado()
                if previo["activo"]:
                    return previo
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
                limpiar_estado()
                return {"mensaje": "Apagado cancelado.", "activo": False}
            if res.returncode == 1116:
                limpiar_estado()
                return {"mensaje": "No había ningún apagado programado.", "activo": False}
            return {"mensaje": f"No se pudo cancelar (código {res.returncode}).", "activo": True}
        except Exception as e:
            return {"mensaje": f"Error: {e}", "activo": True}

    def configurar_ventana(self, ancho: int, alto: int, flotante: bool = False):
        nuevo_estado = (int(ancho), int(alto), bool(flotante))
        with self._win_lock:
            if not webview.windows or self._ultimo_estado_ventana == nuevo_estado:
                return
            self._ultimo_estado_ventana = nuevo_estado
            win = webview.windows[0]
            try:
                win.resize(nuevo_estado[0], nuevo_estado[1])
                win.on_top = nuevo_estado[2]
            except Exception:
                pass

    def cerrar_app(self):
        if webview.windows:
            webview.windows[0].destroy()

if __name__ == "__main__":
    api = ShutdownAPI()
    webview.create_window(
        "Timer de Apagado",
        url=ruta_recurso("web/index.html"),
        js_api=api,
        width=360,
        height=435,
        min_size=(150, 40),
        resizable=True,
        frameless=True
    )
    webview.start()