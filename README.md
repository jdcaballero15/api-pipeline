# API Pipeline

Proyecto de practica para aprender a consumir APIs desde Python y convertir la respuesta en un archivo utilizable para analisis.

La pipeline toma una URL de API, descarga datos en formato JSON, extrae los registros principales y los guarda como CSV o JSON.

## Que aprende este proyecto

- Como hacer requests HTTP desde Python.
- Como leer configuracion desde variables de entorno.
- Como manejar errores comunes de APIs.
- Como transformar respuestas JSON en registros tabulares.
- Como guardar datos en archivos `.csv` o `.json`.
- Como probar partes de una pipeline con `unittest`.

## Flujo de la pipeline

```text
API_URL
  -> request HTTP
  -> respuesta JSON
  -> extraccion de registros
  -> escritura en output/data.csv o output/data.json
```

La extraccion soporta respuestas comunes de APIs:

```json
[
  {"id": 1, "name": "Ada"}
]
```

```json
{
  "data": [
    {"id": 1, "name": "Ada"}
  ]
}
```

Tambien reconoce claves como `results` e `items`.

## Estructura

```text
.
|-- config.py              # Configuracion de la pipeline
|-- main.py                # Request, transformacion y escritura de datos
|-- requirements.txt       # Dependencias del proyecto
`-- tests/
    `-- test_pipeline.py   # Tests unitarios
```

## Requisitos

- Python 3.10 o superior.
- No requiere librerias externas para ejecutar la pipeline actual.

## Configuracion

Copia el archivo de ejemplo:

```bash
cp .env.example .env
```

Variables disponibles:

| Variable | Requerida | Descripcion | Valor por defecto |
| --- | --- | --- | --- |
| `API_URL` | Si | URL de la API que devuelve JSON | - |
| `OUTPUT_PATH` | No | Archivo de salida `.csv` o `.json` | `output/data.csv` |
| `REQUEST_TIMEOUT` | No | Timeout del request en segundos | `30` |
| `API_TOKEN` | No | Token Bearer para APIs privadas | - |

## Ejecucion

Ejemplo con una API publica:

```bash
API_URL="https://jsonplaceholder.typicode.com/users" python3 main.py
```

Guardar como JSON:

```bash
API_URL="https://jsonplaceholder.typicode.com/users" OUTPUT_PATH="output/users.json" python3 main.py
```

Usar un token:

```bash
API_URL="https://api.example.com/data" API_TOKEN="tu-token" python3 main.py
```

## Tests

```bash
python3 -m unittest
```

Los tests validan:

- que `API_URL` sea obligatoria;
- que existan valores por defecto;
- que se puedan extraer registros desde listas o respuestas envueltas;
- que se escriba un CSV con todos los campos encontrados.

## Notas

- `.env`, `output/` y archivos temporales de Python estan ignorados por Git.
- El proyecto esta pensado como base simple. Una version mas avanzada podria sumar paginacion, logs, reintentos, validacion de esquemas o carga a una base de datos.
