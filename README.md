# navic_bot

Bot de Telegram listo para producción con servidor HTTP integrado, desplegable en **Easypanel** via Docker.

## Características (Fase 1)

| Componente | Descripción |
|---|---|
| `server/` | Servidor HTTP async (aiohttp) con endpoint `GET /health → OK` |
| `bot/` | Bot de Telegram (polling) con `/start` y `/health` |
| `tools/` | Utilidades reutilizables (logger centralizado) |

---

## Estructura del proyecto

```
navic_bot/
├── bot/
│   ├── __init__.py
│   └── bot.py          # Handlers de Telegram
├── server/
│   ├── __init__.py
│   └── server.py       # Servidor HTTP /health
├── tools/
│   ├── __init__.py
│   └── logger.py       # Configuración de logging
├── main.py             # Punto de entrada
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .env.example
└── README.md
```

---

## Ejecución local

### 1. Requisitos previos

- Python 3.12+
- Un token de bot de Telegram (obtener con [@BotFather](https://t.me/BotFather))

### 2. Configurar entorno

```bash
cp .env.example .env
# Edita .env y añade tu TELEGRAM_BOT_TOKEN real
```

### 3. Instalar dependencias

```bash
python -m venv .venv
source .venv/bin/activate      # Linux/macOS
# .venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

### 4. Arrancar el bot

```bash
python main.py
```

Verifica el servidor HTTP:
```bash
curl http://localhost:8080/health
# OK
```

---

## Ejecución con Docker

### Build

```bash
docker build -t navic_bot:latest .
```

### Run

```bash
docker run -d \
  --name navic_bot \
  --restart unless-stopped \
  -p 8080:8080 \
  -e TELEGRAM_BOT_TOKEN=tu-token-aqui \
  -e LOG_LEVEL=INFO \
  navic_bot:latest
```

### Logs

```bash
docker logs -f navic_bot
```

### Health check

```bash
curl http://localhost:8080/health
# OK
```

---

## Despliegue en Easypanel

1. **Crear servicio** → tipo *App* → fuente *GitHub* (o imagen Docker).
2. En **Environment Variables** añadir:
   - `TELEGRAM_BOT_TOKEN` → tu token real
   - `SERVER_PORT` → `8080`
   - `LOG_LEVEL` → `INFO`
3. En **Ports** exponer el puerto `8080`.
4. En **Health Check** configurar:
   - Path: `/health`
   - Port: `8080`
5. Desplegar. Easypanel usará el `HEALTHCHECK` del Dockerfile automáticamente.

---

## Variables de entorno

| Variable | Requerida | Por defecto | Descripción |
|---|---|---|---|
| `TELEGRAM_BOT_TOKEN` | ✅ | — | Token del bot (BotFather) |
| `SERVER_HOST` | ❌ | `0.0.0.0` | Interfaz del servidor HTTP |
| `SERVER_PORT` | ❌ | `8080` | Puerto del servidor HTTP |
| `LOG_LEVEL` | ❌ | `INFO` | Nivel de log |

---

## Comandos del bot

| Comando | Respuesta |
|---|---|
| `/start` | Saludo personalizado con el nombre del usuario |
| `/health` | `OK` |
