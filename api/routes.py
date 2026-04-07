from .views import charger_view, config_view


def setup_routes(app):
    # Charger
    app.router.add_get('/chargers', charger_view.list_chargers, allow_head=False)
    app.router.add_get('/chargers/status', charger_view.get_chargers_status, allow_head=False)
    app.router.add_get('/chargers/status/{id}', charger_view.get_charger_status, allow_head=False)
    app.router.add_post('/chargers/status', charger_view.change_charger_status)

    # Config
    app.router.add_get('/config', config_view.get_config)
    app.router.add_post('/config', config_view.update_config)
