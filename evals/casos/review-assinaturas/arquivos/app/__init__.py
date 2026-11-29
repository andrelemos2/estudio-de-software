from flask import Flask

def create_app():
    app = Flask(__name__)
    from . import pedidos
    app.register_blueprint(pedidos.bp)
    return app
