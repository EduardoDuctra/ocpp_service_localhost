from aiohttp import web
from api.services.charger_service import ChargerService
import logging
from aiohttp_apispec import docs, response_schema, use_kwargs
from marshmallow import Schema, fields


class ChargerStatusSchema(Schema):
    id = fields.Str(description="Charger ID", example="Voltta_0")
    status = fields.Str(description="Charger status", example="Available")


class ChargerUpdateRequestSchema(Schema):
    id = fields.Str(required=True, description="Charger ID", example="Voltta_0")
    status = fields.Str(required=True, description="New status for the charger", example="Faulted")


@docs(tags=['Charger'], summary="Lista os carregadores", description="Lista todos os carregadores conectados.")
async def list_chargers(request):
    try:
        charger_ids = await ChargerService.get_connected_chargers()
    except Exception as e:
        logging.error(f"Erro na chamada list_chargers: Error: {str(e)}")
        return web.Response(status=500, text="Erro interno do servidor")
    return web.json_response(charger_ids)


@docs(tags=['Charger'], summary="Lista os status dos carregadores", description="Obtém o status de todos os carregadores.")
async def get_chargers_status(request):
    chargers_status = await ChargerService.get_all_chargers_status()
    return web.json_response(chargers_status)


@docs(tags=['Charger'], summary="Obtém status de um carregador", description="Obtém o status de um carregador específico pelo ID.")
async def get_charger_status(request):
    charger_id = request.match_info['id']
    charger_status = ChargerService.get_charger_status(charger_id)
    if charger_status:
        return web.json_response(charger_status)
    else:
        raise web.HTTPNotFound(reason=f"Carregador com ID {charger_id} não encontrado")


@docs(tags=['Charger'], summary="Altera status de um carregador", description="Altera o status de um carregador específico.")
@use_kwargs(ChargerUpdateRequestSchema, location="json")
async def change_charger_status(request, **kwargs):
    data = await request.json()
    logging.info(f"Received data: {data}")

    new_status = data.get('status')
    charger_id = data.get('id')

    logging.info(f"Extracted new_status: {new_status}, charger_id: {charger_id}")

    if new_status is None:
        raise web.HTTPBadRequest(reason="O campo 'status' é obrigatório.")
    if charger_id is None:
        raise web.HTTPBadRequest(reason="O campo 'id' é obrigatório.")

    result = await ChargerService.update_charger_status(charger_id, new_status)

    if isinstance(result, dict) and "error" in result:
        raise web.HTTPBadRequest(reason=result["error"])
    elif result is None:
        raise web.HTTPNotFound(reason=f"Carregador com ID {charger_id} não conectado.")
    else:
        return web.json_response({"message": "Status atualizado com sucesso."})