from aiohttp import web
from api.services.config_service import ConfigService
import logging


async def get_config(request):
    try:
        config = ConfigService.get_configs()
        if config is None:
            return web.json_response({"error": "Config not found"}, status=404)
        return web.json_response(config)
    except Exception as e:
        logging.error(f"Erro na chamada get_config: {str(e)}")
        return web.json_response({"error": "Internal server error"}, status=500)


async def update_config(request):
    try:
        data = await request.json()
        config = ConfigService.update_config(**data)
        if config:
            response_data = {"status": "success", "message": "Configuração atualizada com sucesso!"}
            return web.json_response(response_data, status=200)
        else:
            response_data = {"status": "failure", "message": "Falha ao atualizar a configuração."}
            return web.json_response(response_data, status=400)
    except Exception as e:
        logging.error(f"Erro ao atualizar a configuração: {str(e)}")
        response_data = {"status": "error", "message": "Erro interno do servidor."}
        return web.json_response(response_data, status=500)
