# Diseño de dockerización de API Pipeline

## Objetivo

Dockerizar la pipeline de Python para cumplir la práctica propuesta y, al mismo tiempo, enseñar los conceptos fundamentales de Docker. La solución debe poder construirse con `docker build`, ejecutarse con `docker run`, conservar el archivo generado en el equipo anfitrión y quedar documentada en el README.

## Alcance

La solución incluirá:

- un `Dockerfile` basado en Python 3.12 slim;
- un `.dockerignore` para excluir archivos innecesarios o sensibles;
- configuración de ejecución mediante variables de entorno;
- persistencia del directorio `output/` mediante un bind mount;
- instrucciones de construcción, ejecución y diagnóstico en el README;
- verificación mediante tests, construcción de la imagen y una ejecución real.

Docker Compose, servicios adicionales, publicación de la imagen en un registry y programación automática quedan fuera del alcance porque no son necesarios para esta pipeline ni para la práctica.

## Arquitectura

El `Dockerfile` es la receta reproducible. `docker build` la convierte en una imagen llamada `api-pipeline`. `docker run` crea un contenedor temporal desde esa imagen, proporciona la configuración y ejecuta `main.py`.

La API permanece fuera del contenedor. El contenedor realiza la solicitud HTTP y escribe en `/app/output`. Un bind mount conecta esa ruta con `output/` del repositorio para que el CSV o JSON permanezca en Windows después de que termine el contenedor.

```text
Dockerfile
    -> docker build
imagen api-pipeline
    -> docker run + variables de entorno + bind mount
contenedor ejecuta main.py
    -> output/data.csv en el equipo anfitrión
```

## Diseño del Dockerfile

La imagen usará `python:3.12-slim`, compatible con el requisito de Python 3.10 o superior. El directorio de trabajo será `/app`.

Se copiará primero `requirements.txt` y se ejecutará `pip install --no-cache-dir -r requirements.txt`. Aunque actualmente no hay dependencias externas, mantener este paso enseña la estructura convencional y permite aprovechar la caché de Docker cuando se agreguen dependencias.

Después se copiarán `main.py` y `config.py`. El comando predeterminado será `python main.py`. Solo se incorporarán los archivos necesarios para ejecutar la pipeline.

## Configuración y datos

`API_URL`, `OUTPUT_PATH`, `REQUEST_TIMEOUT` y `API_TOKEN` seguirán siendo variables de entorno. Ningún token se copiará a la imagen ni se guardará en Git.

La ejecución documentada seguirá este orden:

```powershell
docker build -t api-pipeline .

docker run --rm `
  -e API_URL="https://jsonplaceholder.typicode.com/users" `
  -v "${PWD}/output:/app/output" `
  api-pipeline
```

`--rm` eliminará el contenedor terminado, sin eliminar la imagen ni los archivos del bind mount.

## Manejo de errores

Se conservará el manejo de errores existente en Python. Si falta `API_URL`, la URL no responde, la respuesta no es JSON válido o la ruta de salida no termina en `.csv` o `.json`, la aplicación mostrará el error por stderr y el contenedor finalizará con un código distinto de cero.

El README explicará cómo distinguir errores de construcción de errores de ejecución y cómo comprobar la presencia de la imagen y del archivo generado.

## Verificación

La implementación se considerará terminada cuando:

1. `python -m unittest` finalice correctamente;
2. `docker build -t api-pipeline .` construya la imagen;
3. `docker run` finalice correctamente contra la API pública de ejemplo;
4. `output/data.csv` exista en el equipo anfitrión y contenga registros;
5. el README documente los conceptos, comandos y comprobaciones;
6. el `Dockerfile` y el resto de los cambios estén listos para subirse al repositorio GitHub.

