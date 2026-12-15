"""Inicio local para Windows. La ventana controla el servidor de esta sesión."""
import ctypes
import json
import os
import queue
import secrets
import sys
import threading
import tkinter as tk
import webbrowser
from http.client import HTTPConnection
from pathlib import Path
from tkinter import messagebox

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get("CLASIFICADOR_DATA_DIR", Path(os.environ["LOCALAPPDATA"]) / "ClasificadorDocumental"))
URL = "http://127.0.0.1:8001/"
MODEL = os.environ.get("OLLAMA_MODEL", "qwen3:4b")
events = queue.Queue()


def notify(message, action=""):
    events.put((message, action))


def model_ready():
    connection = HTTPConnection("127.0.0.1", 11434, timeout=4)
    try:
        connection.request("GET", "/api/tags")
        models = json.loads(connection.getresponse().read())["models"]
        return any(item.get("name") == MODEL for item in models)
    finally:
        connection.close()


def prepare(download=False):
    try:
        if not model_ready():
            if not download:
                notify("Primera vez en este equipo. Descarga el modelo de IA (aprox. 2.5 GB).", "download")
                return
            notify("Descargando el modelo. Mantén la conexión a internet.")
            connection = HTTPConnection("127.0.0.1", 11434, timeout=300)
            try:
                connection.request("POST", "/api/pull", json.dumps({"model": MODEL, "stream": True}),
                                   {"Content-Type": "application/json"})
                response = connection.getresponse()
                for line in response:
                    info = json.loads(line)
                    if info.get("error"):
                        raise ValueError(info["error"])
                    if info.get("total"):
                        percent = int(100 * info.get("completed", 0) / info["total"])
                        notify(f"Descargando componentes de la IA · {percent} %")
            finally:
                connection.close()
            if not model_ready():
                raise ValueError("La descarga quedó incompleta.")
    except Exception as error:
        if download:
            notify(f"No se completó la descarga. {error}", "retry")
        else:
            notify("Abre Ollama desde Inicio. Si aún no lo tienes, instálalo y vuelve a comprobar.", "install")
        return

    try:
        DATA.mkdir(parents=True, exist_ok=True)
        os.environ["CLASIFICADOR_DATA_DIR"] = str(DATA)
        os.environ["NUMBA_CACHE_DIR"] = str(DATA / "cache")
        os.environ["DJANGO_SECRET_KEY"] = secrets.token_urlsafe(64)
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "clasificador.settings")
        from clasificador.wsgi import application
        from waitress import create_server
        try:
            server = create_server(application, listen="127.0.0.1:8001", threads=4,
                                   max_request_body_size=83886080, channel_timeout=1200)
        except OSError:
            connection = HTTPConnection("127.0.0.1", 8001, timeout=6)
            try:
                connection.request("GET", "/estado/")
                if json.loads(connection.getresponse().read()).get("model") != MODEL:
                    raise ValueError("El puerto 8001 está ocupado.")
            finally:
                connection.close()
            notify("El clasificador ya está abierto en otra ventana.", "existing")
            return
        notify("Listo. Mantén esta ventana abierta mientras clasificas.", "open")
        server.run()
    except Exception as error:
        notify(f"No se pudo iniciar. {error}", "retry")


def begin(download=False):
    primary.pack_forget()
    secondary.pack_forget()
    status.set("Preparando el clasificador…")
    threading.Thread(target=prepare, args=(download,), daemon=True).start()


def refresh():
    while not events.empty():
        message, action = events.get()
        status.set(message)
        if action in ("existing", "open"):
            webbrowser.open(URL)
            primary.configure(text="Abrir en el navegador", command=lambda: webbrowser.open(URL))
        elif action == "download":
            primary.configure(text="Descargar modelo", command=lambda: begin(True))
        elif action in ("install", "retry"):
            primary.configure(text="Volver a comprobar", command=begin)
            if action == "install":
                secondary.pack(pady=4)
        if action:
            primary.pack(pady=8)
    window.after(250, refresh)


def close():
    views = sys.modules.get("clasificador.views")
    if views and views.PROGRESS:
        if not messagebox.askyesno("Clasificación en curso", "¿Interrumpir el lote y cerrar el programa?"):
            return
    window.destroy()


if __name__ == "__main__":
    ctypes.windll.user32.SetProcessDPIAware()
    window = tk.Tk()
    window.title("Clasificador documental")
    window.configure(bg="#f2faf8", padx=28, pady=24)
    window.minsize(440, 250)
    tk.Label(window, text="Clasificador documental", font=("Segoe UI", 19, "bold"),
             fg="#143d38", bg="#f2faf8").pack()
    status = tk.StringVar()
    tk.Label(window, textvariable=status, font=("Segoe UI", 11), wraplength=390,
             bg="#f2faf8", fg="#324b53").pack(pady=15)
    primary = tk.Button(window, font=("Segoe UI", 11, "bold"), bg="#006c60", fg="white",
                        relief="flat", padx=16, pady=8)
    secondary = tk.Button(window, text="Instalar Ollama", font=("Segoe UI", 11),
                          command=lambda: webbrowser.open("https://ollama.com/download/windows"))
    window.protocol("WM_DELETE_WINDOW", close)
    begin()
    refresh()
    window.mainloop()
