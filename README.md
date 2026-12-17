# Clasificador documental

[**Descargar el manual de usuario (PDF)**](https://github.com/IGImCalderon/clasificador-documental/releases/download/v1.0.0/Manual-de-usuario-Clasificador-documental.pdf)

Aplicación de servicio social que organiza PDF, DOCX y TXT por tipo de reporte con IA local. Permite seleccionar varios archivos, seguir el progreso por documento, revisar la justificación de la clasificación y descargar las carpetas en un ZIP.

![Pantalla de selección de archivos del clasificador](docs/interfaz.png)

## Inicio rápido en Windows

Consulta [Releases](https://github.com/IGImCalderon/clasificador-documental/releases) para obtener el paquete portátil. Extrae el ZIP, abre la carpeta `Clasificador` y ejecuta `Abrir clasificador.cmd`. El paquete incluye Python y las dependencias. Ollama y el modelo `qwen3:4b` se instalan por separado. El lanzador comprueba ambos requisitos y abre la interfaz en `http://127.0.0.1:8001/`. Consulta la [guía de usuario](LEEME.txt) para el primer uso.

Las categorías usan reglas de ejemplo y se deben validar con el área responsable antes de su adopción institucional. La inferencia se ejecuta en el mismo equipo.

## Estructura

```text
clasificador-institucional/
├── .gitignore
├── README.md
├── manage.py
├── requirements.txt
├── clasificador/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── views.py
│   └── wsgi.py
└── templates/
    └── index.html
```

## Windows PowerShell

Usa Python 3.12. Instala Ollama desde su [instalador para Windows](https://ollama.com/download/windows) y verifica que esté abierto. Ejecuta los comandos desde la raíz del repositorio.

```powershell
python -c "import sys; assert sys.version_info[:2] == (3, 12), sys.version"
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen3:4b
New-Item -ItemType Directory -Force -Path var | Out-Null
if (-not (Test-Path -LiteralPath 'var\django-key')) {
    & .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(64))" |
        Set-Content -LiteralPath 'var\django-key' -Encoding ascii
}
$env:DJANGO_SECRET_KEY = (Get-Content -LiteralPath 'var\django-key' -Raw).Trim()
& .\.venv\Scripts\python.exe manage.py check
& .\.venv\Scripts\python.exe -m waitress --listen=127.0.0.1:8000 --threads=4 --max-request-body-size=83886080 --channel-timeout=1200 clasificador.wsgi:application
```

Si `ollama pull` informa que el servicio está detenido, ejecuta `ollama serve` en otra terminal y vuelve a ejecutar `ollama pull qwen3:4b`. Para reiniciar Django desde una terminal nueva, carga de nuevo `DJANGO_SECRET_KEY` y ejecuta Waitress desde la carpeta del proyecto.

## Linux

Usa Python 3.12 con el módulo `venv`, además de `curl` y `unzip`. Si necesitas instalar Ollama, usa el [instalador oficial](https://docs.ollama.com/linux).

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

Ejecuta `curl -fsS http://localhost:11434/api/tags` para comprobar el servicio. Si la conexión falla, ejecuta `ollama serve` en otra terminal y déjala abierta. Ejecuta el siguiente bloque desde la raíz del repositorio.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
ollama pull qwen3:4b
umask 077
mkdir -p var
if [ ! -s var/django-key ]; then
  .venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(64))' > var/django-key
fi
export DJANGO_SECRET_KEY="$(cat var/django-key)"
.venv/bin/python manage.py check
.venv/bin/python -m waitress --listen=127.0.0.1:8000 --threads=4 --max-request-body-size=83886080 --channel-timeout=1200 clasificador.wsgi:application
```

## Reglas de clasificación

En `clasificador/views.py`, edita estas líneas dentro de `SYSTEM_PROMPT` y reinicia Waitress.

| Línea | Texto que identifica la regla |
| --- | --- |
| 35 | `REGLA REPORTE 1:` seguido de los criterios del Reporte 1 |
| 36 | `REGLA REPORTE 2:` seguido de los criterios del Reporte 2 |
| 37 | `REGLA REPORTE 1 Y 2:` seguido del criterio para la categoría combinada |

Las reglas entregadas son ejemplos. Puedes actualizar las dos listas de `KEYWORDS` en las líneas 42 y 43 para que la afinidad léxica use el vocabulario de tu institución. Ollama decide la categoría final.

## Operación local

- El ZIP incluye las carpetas `Reporte_1/`, `Reporte_2/` y `Reporte_1_y_2/`. Conserva el contenido original de cada archivo. Si coinciden dos nombres en una carpeta, el ZIP agrega un sufijo al segundo.
- El enlace de descarga caduca tras una hora y funciona en la sesión del navegador que envió el lote. Django guarda el ZIP en `var/archivos/` y elimina archivos caducados al recibir nuevas solicitudes de la aplicación. Puedes establecer `CLASIFICADOR_DATA_DIR` para guardar los archivos de trabajo en otro directorio local.
- Los PDF escaneados necesitan una capa de texto obtenida por OCR antes de la carga. Los PDF cifrados, los PDF de más de 150 páginas y los documentos con más de 120 000 bytes de texto extraído aparecen como pendientes. En lotes mixtos, puedes descargar los documentos clasificados aunque otros queden pendientes.
- La inferencia usa `http://localhost:11434/api/generate`. Tailwind CSS se solicita a jsDelivr con una versión fija y verificación de integridad. La página también incluye estilos para funcionar sin acceso a ese CDN.
