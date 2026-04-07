import asyncio
import logging
import websockets
import base64
import signal
import sys
from aiohttp import web
from aiohttp_apispec import setup_aiohttp_apispec

from chargers import charger_point
from config.config_validator import ConfigEnv
from api.routes import setup_routes
import random


# =========================================================
# CONFIGURAÇÃO DE LOG
# =========================================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s.%(msecs)03d [%(levelname)s] [%(funcName)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logging.getLogger("peewee").setLevel(logging.WARNING)


# =========================================================
# ESTADO GLOBAL (para painel de métricas)
# =========================================================
active_chargers = set()
lock = asyncio.Lock()


# =========================================================
# AIOHTTP API LOCAL
# =========================================================
async def metrics_handler(request):
    """Endpoint que mostra o número de carregadores conectados."""
    async with lock:
        count = len(active_chargers)
        ids = list(active_chargers)
    return web.json_response({
        "active_chargers": count,
        "chargers": ids
    })


async def init_app():
    """Inicializa o servidor HTTP local."""
    app = web.Application()
    setup_routes(app)

    # Adiciona rota de métricas
    app.router.add_get("/metrics", metrics_handler)

    setup_aiohttp_apispec(
        app=app,
        title="API Documentation",
        version="v1",
        url="/api/doc/swagger.json",
        swagger_path="/api/doc"
    )
    return app


# =========================================================
# FUNÇÃO DE CONEXÃO DO CARREGADOR
# =========================================================
async def subscribe(url, charger_id, auth_header, auth_password, connection_interval=30):
    """
    Mantém um carregador conectado e reconecta automaticamente se cair.
    """
    password = auth_password or ""
    credentials = f"{charger_id}:{password}"
    encoded_credentials = base64.b64encode(credentials.encode("utf-8")).decode("utf-8")
    headers = {"Authorization": f"Basic {encoded_credentials}"} if auth_header else {}

    retry_delay = connection_interval
    max_delay = 120  # 2 minutos de backoff máximo

    while True:
        try:
            logging.info(f"[{charger_id}] Tentando conectar a {url} ...")

            logging.info(f"URL BASE: {url}")
            logging.info(f"CHARGER_ID: {charger_id}")
            logging.info(f"URL FINAL: {url + charger_id}")


            async with websockets.connect(
                url + charger_id,
                subprotocols=["ocpp1.6"],
                extra_headers=headers
            ) as ws:
                logging.info(f"[{charger_id}] ✅ Conectado com sucesso!")

                async with lock:
                    active_chargers.add(charger_id)

                cp = charger_point.ChargePoint(charger_id, ws)

                # BootNotification inicial
                asyncio.create_task(cp.send_boot_notification())

                # Mantém a sessão viva (escuta do servidor)
                await cp.start()

        except websockets.ConnectionClosed:
            logging.warning(f"[{charger_id}] ❌ Conexão encerrada. Tentando reconectar em {retry_delay}s...")
        except asyncio.CancelledError:
            logging.info(f"[{charger_id}] Task cancelada, encerrando loop de reconexão.")
            break
        except Exception as e:
            logging.error(f"[{charger_id}] Erro inesperado: {e}")

        # Marca como desconectado
        async with lock:
            if charger_id in active_chargers:
                active_chargers.remove(charger_id)

        # Aguarda antes de tentar reconectar
        await asyncio.sleep(retry_delay)
        retry_delay = min(retry_delay * 2, max_delay)


# =========================================================
# SHUTDOWN LIMPO
# =========================================================
async def graceful_shutdown(tasks, runner=None):
    """Cancela todas as tasks e encerra o runner do servidor."""
    logging.info("⏹️ Iniciando shutdown...")

    for t in tasks:
        if not t.done():
            t.cancel()
            try:
                await t
            except asyncio.CancelledError:
                pass

    if runner:
        await runner.cleanup()

    async with lock:
        active_chargers.clear()

    logging.info("✅ Todas as tarefas encerradas. Programa finalizado.")


# =========================================================
# MONITOR DE CONEXÕES (LOG A CADA 10s)
# =========================================================
async def monitor_connections():
    while True:
        async with lock:
            count = len(active_chargers)
        logging.info(f"🔌 {count} carregadores ativos atualmente")
        await asyncio.sleep(10)


# =========================================================
# FUNÇÃO PRINCIPAL
# =========================================================
async def main():
    config_env = ConfigEnv()
    server_url = config_env.server_url
    number_of_chargers = config_env.number_of_chargers
    start_number = config_env.start_number
    charger_id = config_env.charger_id
    single_charger = config_env.single_charger
    delay_start = config_env.delay_start or 0
    server_port = config_env.server_port
    connection_interval = config_env.connection_interval
    auth_header = config_env.auth_header
    auth_password = config_env.auth_password

    if delay_start > 0:
        logging.info(f"Aguardando {delay_start}s antes de iniciar...")
        await asyncio.sleep(delay_start)

    # Inicia API local
    app = await init_app()
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", server_port)
    await site.start()
    logging.info(f"🌐 API local iniciada em http://127.0.0.1:{server_port}")
    logging.info("Painel de métricas: http://127.0.0.1:{}/metrics".format(server_port))

    tasks = []
    semaphore = asyncio.Semaphore(50)  # Limita conexões simultâneas

    async def spawn_charger(cid):
        async with semaphore:
            await subscribe(server_url, cid, auth_header, auth_password, connection_interval)

    # Cria tarefa de monitoramento
    asyncio.create_task(monitor_connections())

    try:
        if not single_charger:
            for i in range(start_number, start_number + number_of_chargers):
                cid = f"{charger_id}{i}"
                tasks.append(asyncio.create_task(spawn_charger(cid)))
                delay = random.uniform(2, 4) + connection_interval
                await asyncio.sleep(delay)
        else:
            tasks.append(asyncio.create_task(spawn_charger(charger_id)))

        loop = asyncio.get_running_loop()

        await asyncio.gather(*tasks)

    except KeyboardInterrupt:
        logging.info("🛑 Execução interrompida pelo usuário.")
        await graceful_shutdown(tasks, runner)
    except Exception as e:
        logging.error(f"Erro geral no main: {e}")
        await graceful_shutdown(tasks, runner)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
