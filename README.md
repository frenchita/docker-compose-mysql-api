# API y MySQL con Docker Compose

Proyecto local con una API HTTP en Python y MySQL 8.4. El endpoint `/health` consulta la base en cada pedido y devuelve `503` si no puede usarla.

## Requisitos

- Linux, macOS o Windows con WSL 2. En Windows, usá la terminal de la distribución WSL y activá su integración con Docker Desktop. Los pasos usan Bash en los tres casos.
- Docker Engine con Compose v2, o Docker Desktop, con el motor en ejecución, permisos para usarlo y soporte para `docker compose up --wait`.
- Git, curl, conexión a Internet y el puerto local 8080 libre o un puerto alternativo. No necesitás instalar Python ni MySQL en el host, ni configurar cuentas externas.

## Instalación

1. Cloná el repositorio y entrá a la carpeta:

```bash
git clone https://github.com/frenchita/docker-compose-mysql-api.git
cd docker-compose-mysql-api
```

2. Copiá la configuración local:

```bash
cp .env.example .env
```

## Configuración

Los valores de `.env.example` sirven tal como están para esta demo local. No reutilices estas contraseñas en un entorno compartido.

| Variable | Valor de ejemplo | De dónde sale |
| --- | --- | --- |
| `API_PORT` | `8080` | Elegí cualquier puerto TCP local disponible. Solo se publica en loopback. |
| `MYSQL_DATABASE` | `demo` | Elegí el nombre de la base que MySQL creará al inicializar un volumen vacío. La API usa el mismo nombre. |
| `MYSQL_USER` | `demo_app` | Elegí un usuario de aplicación distinto de `root`. MySQL lo crea al inicializar el volumen. |
| `MYSQL_PASSWORD` | `local_app_password` | Elegí la contraseña local del usuario de aplicación. La usan MySQL, el health check y la API. |
| `MYSQL_ROOT_PASSWORD` | `local_root_password` | Elegí la contraseña local de administración de MySQL. No se entrega a la API. |

Cambiar `.env` no actualiza los usuarios ni sus contraseñas en un volumen que ya tiene datos. Modificá esos valores dentro de MySQL si necesitás conservar el volumen.

## Ejecutar y verificar

Validá la configuración:

```bash
docker compose config --quiet
```

Construí y levantá los dos servicios. Compose espera hasta que MySQL acepte la consulta del health check antes de iniciar la API:

```bash
docker compose up --build --wait
```

Probá el endpoint desde el host. Si cambiaste `API_PORT`, reemplazá 8080 por el puerto que elegiste.

```bash
curl -sS -w '\nHTTP %{http_code}\n' http://127.0.0.1:8080/health
```

Salida esperada con los valores de ejemplo:

```text
{"status": "ok", "database": "demo"}
HTTP 200
```

Para comprobar el fallo de la dependencia, frená solo MySQL y repetí el pedido:

```bash
docker compose stop db
curl -sS -w '\nHTTP %{http_code}\n' http://127.0.0.1:8080/health
```

Salida esperada:

```text
{"status": "database_unavailable"}
HTTP 503
```

Recuperá MySQL y volvé a probar. La misma API debería devolver `HTTP 200` sin reiniciarse:

```bash
docker compose up -d --wait db
curl -sS -w '\nHTTP %{http_code}\n' http://127.0.0.1:8080/health
```

## Estructura del proyecto

```text
.
├── .dockerignore       # Excluye archivos locales del contexto de build.
├── .env.example       # Valores descartables para la demo local.
├── .gitignore         # Evita versionar la configuración local y la caché de Python.
├── Dockerfile         # Construye la imagen de la API.
├── README.md          # Instalación, configuración y verificación.
├── app.py             # Servidor HTTP y consulta a MySQL.
├── compose.yaml       # Servicios, health check, puerto y volumen.
└── requirements.txt   # Versión del conector de MySQL para Python.
```

## Parar o reiniciar desde cero

Para bajar los servicios sin perder datos:

```bash
docker compose down
```

Para borrar también el volumen de la base de este proyecto, solo si no necesitás su contenido:

```bash
docker compose down -v
```

## Solución de problemas

- `Cannot connect to the Docker daemon`: iniciá el motor de Docker o Docker Desktop, comprobá tus permisos y, si usás WSL 2, verificá la integración con esa distribución.
- `required variable MYSQL_PASSWORD is missing a value`: creá `.env` en el directorio del proyecto y completá la variable. Si la exportaste en la terminal, el valor de la shell tiene prioridad.
- `port is already allocated`: cambiá `API_PORT` por uno libre y repetí el arranque. Usá el mismo puerto nuevo en curl.
- `Access denied for user`: el volumen puede haber sido inicializado con otras credenciales. Volvé a los valores anteriores, actualizá las credenciales en MySQL si querés conservar la base, o eliminá el volumen si podés perderlo.
- `container ... is unhealthy`: revisá el log de MySQL y la salida del health check. El aviso del cliente sobre la contraseña en la línea de comandos no implica que la consulta haya fallado; buscá el error de conexión, autenticación o acceso a la base.

```bash
docker compose logs --tail=80 db api
docker inspect --format '{{json .State.Health}}' "$(docker compose ps -a -q db)"
```

## Licencia

Dominio público ([The Unlicense](https://unlicense.org)). Podés usar, copiar, modificar, distribuir y vender este código, para lo que quieras, sin pedir permiso y sin nombrar al autor. Ver [LICENSE](LICENSE).

---

📖 Tutorial completo: https://danielsegovia.com/tutoriales/api-mysql-docker-compose/
