# API Pipeline Dockerization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir, ejecutar y documentar una imagen Docker reproducible para la pipeline, conservando sus resultados en el equipo anfitrión.

**Architecture:** Una imagen de un solo stage basada en `python:3.12-slim` contiene exclusivamente el runtime, el archivo de dependencias y los dos módulos de la pipeline. La configuración entra mediante variables de entorno durante `docker run`, mientras un bind mount conecta `/app/output` con `output/` del repositorio.

**Tech Stack:** Docker Desktop, Python 3.12, biblioteca estándar de Python, PowerShell, unittest.

## Global Constraints

- La imagen debe usar `python:3.12-slim`, compatible con Python 3.10 o superior.
- La imagen se debe llamar `api-pipeline` en todos los comandos documentados.
- No se debe copiar `.env`, `.git`, cachés de Python, tests ni `output/` dentro de la imagen.
- `API_URL`, `OUTPUT_PATH`, `REQUEST_TIMEOUT` y `API_TOKEN` deben seguir siendo configuración de ejecución.
- Docker Compose, registries y programación automática quedan fuera del alcance.
- Nunca se deben incluir tokens o secretos en el Dockerfile, la imagen o Git.

---

## File Structure

- Create: `Dockerfile` — receta reproducible de la imagen.
- Create: `.dockerignore` — exclusiones del contexto enviado al daemon de Docker.
- Modify: `README.md` — tutorial de conceptos, construcción, ejecución, persistencia y diagnóstico.
- Preserve: `main.py`, `config.py`, `requirements.txt`, `tests/test_pipeline.py` — comportamiento existente de la pipeline.
- Remove after replacement: `dockerfile` — borrador no versionado con Python 3.9 y un punto de entrada inexistente.

### Task 1: Imagen y contexto de construcción

**Files:**
- Create: `Dockerfile`
- Create: `.dockerignore`
- Remove: `dockerfile`
- Test: Docker image metadata and Python unit tests

**Interfaces:**
- Consumes: `requirements.txt`, `main.py`, `config.py`; variables de entorno leídas por `PipelineConfig.from_env`.
- Produces: imagen local `api-pipeline` cuyo comando predeterminado es `python main.py` y cuyo directorio de trabajo es `/app`.

- [ ] **Step 1: Ejecutar la suite existente como línea base**

Run:

```powershell
python -m unittest
```

Expected: `Ran 4 tests` y `OK`.

- [ ] **Step 2: Sustituir el borrador por el Dockerfile mínimo aprobado**

Eliminar el archivo no versionado `dockerfile` y crear `Dockerfile` con este contenido exacto:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py config.py ./

CMD ["python", "main.py"]
```

- [ ] **Step 3: Crear el archivo de exclusiones**

Crear `.dockerignore` con este contenido exacto:

```text
.git
.gitignore
.env
.venv
venv
__pycache__
*.py[cod]
.pytest_cache
output
tests
docs
README.md
Dockerfile*
```

`Dockerfile*` puede excluirse del contexto porque Docker lee la receta antes de procesar las exclusiones; no es necesario copiarla a la imagen.

- [ ] **Step 4: Construir la imagen**

Run:

```powershell
docker build -t api-pipeline .
```

Expected: salida final con `naming to docker.io/library/api-pipeline:latest` y código de salida 0.

- [ ] **Step 5: Inspeccionar el contrato de ejecución de la imagen**

Run:

```powershell
docker image inspect api-pipeline --format '{{json .Config.Cmd}} {{.Config.WorkingDir}}'
```

Expected:

```text
["python","main.py"] /app
```

- [ ] **Step 6: Verificar el error esperado cuando falta la configuración**

Run:

```powershell
docker run --rm api-pipeline
```

Expected: imprime `error: API_URL is required` y finaliza con código 1. Este fallo confirma que la variable no quedó incrustada en la imagen.

- [ ] **Step 7: Versionar la imagen reproducible**

```powershell
git add Dockerfile .dockerignore
git commit -m "build: dockerize API pipeline"
```

Expected: el commit incluye únicamente `Dockerfile` y `.dockerignore`.

### Task 2: Tutorial de Docker en el README

**Files:**
- Modify: `README.md`
- Test: documented commands against the created image

**Interfaces:**
- Consumes: imagen `api-pipeline` producida por Task 1 y variables soportadas por `config.py`.
- Produces: instrucciones copiables para construir, ejecutar, verificar y diagnosticar la pipeline en PowerShell.

- [ ] **Step 1: Actualizar la estructura documentada**

Agregar `Dockerfile` y `.dockerignore` al árbol existente del README, conservando las descripciones de los archivos Python y tests.

- [ ] **Step 2: Agregar una sección didáctica `## Docker`**

La sección debe explicar brevemente:

```text
Dockerfile -> docker build -> imagen -> docker run -> contenedor
```

Debe definir la imagen como paquete reutilizable y el contenedor como una ejecución aislada de esa imagen.

- [ ] **Step 3: Documentar la construcción antes de la ejecución**

Incluir estos comandos exactos:

```powershell
docker build -t api-pipeline .
docker images api-pipeline
```

Explicar `-t` y el punto que selecciona el contexto de construcción.

- [ ] **Step 4: Documentar la ejecución persistente**

Incluir este comando exacto para PowerShell:

```powershell
New-Item -ItemType Directory -Force output | Out-Null
docker run --rm `
  -e API_URL="https://jsonplaceholder.typicode.com/users" `
  -v "${PWD}/output:/app/output" `
  api-pipeline
```

Explicar `--rm`, `-e`, `-v`, `/app/output` y que el resultado esperado es `output/data.csv` en Windows.

- [ ] **Step 5: Documentar configuración opcional y diagnóstico**

Incluir un ejemplo que agregue `-e OUTPUT_PATH="output/users.json"` y una tabla compacta con:

- `API_URL is required`: falta `-e API_URL=...`;
- error durante `docker build`: revisar Docker Desktop y ejecutar desde la raíz;
- archivo ausente: revisar el bind mount y `OUTPUT_PATH`;
- `docker images api-pipeline`: confirmar que la imagen existe.

Advertir que `API_TOKEN` debe pasarse en ejecución y nunca escribirse en el Dockerfile o Git.

- [ ] **Step 6: Revisar comandos y formato**

Run:

```powershell
rg -n "docker build|docker run|docker images|API_TOKEN|output/data.csv" README.md
```

Expected: aparecen los cinco conceptos y los comandos respetan la secuencia build antes de run.

- [ ] **Step 7: Versionar el tutorial**

```powershell
git add README.md
git commit -m "docs: explain Docker workflow"
```

Expected: el commit incluye únicamente `README.md`.

### Task 3: Verificación integral de la pipeline dockerizada

**Files:**
- Verify: `Dockerfile`, `.dockerignore`, `README.md`, `output/data.csv`
- Test: local Python suite and Docker end-to-end execution

**Interfaces:**
- Consumes: imagen `api-pipeline`, API pública `https://jsonplaceholder.typicode.com/users` y bind mount local.
- Produces: evidencia de tests correctos, contenedor exitoso y CSV persistente con 10 registros.

- [ ] **Step 1: Ejecutar nuevamente los tests locales**

Run:

```powershell
python -m unittest
```

Expected: `Ran 4 tests` y `OK`.

- [ ] **Step 2: Reconstruir sin depender del estado anterior**

Run:

```powershell
docker build --no-cache -t api-pipeline .
```

Expected: construcción completa con código de salida 0.

- [ ] **Step 3: Ejecutar la pipeline contra la API de ejemplo**

Run:

```powershell
New-Item -ItemType Directory -Force output | Out-Null
docker run --rm `
  -e API_URL="https://jsonplaceholder.typicode.com/users" `
  -v "${PWD}/output:/app/output" `
  api-pipeline
```

Expected: `Wrote output/data.csv` y código de salida 0.

- [ ] **Step 4: Verificar el artefacto persistente**

Run:

```powershell
Test-Path output/data.csv
(Import-Csv output/data.csv).Count
```

Expected:

```text
True
10
```

- [ ] **Step 5: Confirmar limpieza y estado Git**

Run:

```powershell
docker ps --filter ancestor=api-pipeline
git status --short
```

Expected: ningún contenedor de la imagen permanece en ejecución porque se usó `--rm`; `output/` no aparece en Git porque está ignorado; no quedan cambios inesperados.

- [ ] **Step 6: Registrar correcciones solo si la verificación las requirió**

Si algún archivo versionado necesitó una corrección para que los comandos exactos anteriores pasaran:

```powershell
git add Dockerfile .dockerignore README.md
git commit -m "fix: verify Docker workflow"
```

Expected: omitir este commit si no hubo correcciones.

