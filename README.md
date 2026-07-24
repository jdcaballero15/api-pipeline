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
|-- Dockerfile             # Receta para construir la imagen Docker
|-- .dockerignore          # Archivos excluidos del contexto de construccion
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

## Docker

Docker permite empaquetar el codigo y su entorno para ejecutar la pipeline de
la misma manera en distintas computadoras. El flujo que usaremos es:

```text
Dockerfile -> docker build -> imagen -> docker run -> contenedor
```

- El `Dockerfile` es la receta con los pasos de construccion.
- La **imagen** es el paquete reutilizable creado desde esa receta.
- El **contenedor** es una ejecucion aislada de la imagen.

### 1. Construir la imagen

Desde la raiz del proyecto, ejecuta:

```powershell
docker build -t api-pipeline .
docker images api-pipeline
```

`-t api-pipeline` asigna un nombre a la imagen. El punto final (`.`) indica
que la carpeta actual es el contexto de construccion: los archivos que Docker
puede usar durante el build. `.dockerignore` evita enviar archivos innecesarios
o sensibles dentro de ese contexto.

### 2. Ejecutar la pipeline y conservar el resultado

En PowerShell:

```powershell
New-Item -ItemType Directory -Force output | Out-Null
docker run --rm `
  -e API_URL="https://jsonplaceholder.typicode.com/users" `
  -v "${PWD}/output:/app/output" `
  api-pipeline
```

Las opciones significan:

- `--rm`: elimina el contenedor cuando el proceso termina; no elimina la imagen.
- `-e`: envia una variable de entorno al contenedor.
- `-v`: conecta `output/` de Windows con `/app/output` dentro del contenedor.
- `api-pipeline`: es la imagen que se construyo en el paso anterior.

Al terminar, el resultado permanece en `output/data.csv` en Windows aunque el
contenedor haya sido eliminado.

Para guardar JSON en lugar de CSV, agrega otra variable:

```powershell
docker run --rm `
  -e API_URL="https://jsonplaceholder.typicode.com/users" `
  -e OUTPUT_PATH="output/users.json" `
  -v "${PWD}/output:/app/output" `
  api-pipeline
```

`REQUEST_TIMEOUT` y `API_TOKEN` tambien se pueden pasar con `-e`. Los tokens
son secretos: proporciona `API_TOKEN` durante la ejecucion y nunca lo escribas
en el `Dockerfile` ni lo subas a Git.

### Errores frecuentes

| Problema | Comprobacion o solucion |
| --- | --- |
| `API_URL is required` | Agrega `-e API_URL="https://..."` a `docker run`. |
| Falla `docker build` | Confirma que Docker Desktop este funcionando y ejecuta el comando desde la raiz del proyecto. |
| No aparece el archivo | Revisa el bind mount `-v` y el valor de `OUTPUT_PATH`. |
| No sabes si existe la imagen | Ejecuta `docker images api-pipeline`. |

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
