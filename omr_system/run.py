"""Entry point WSGI do servidor OMR — usado pelo Dockerfile/Docker Compose."""

import os

from app import create_app
from app.tasks.image_tasks import make_celery, register_tasks


app = create_app(os.environ.get("FLASK_ENV", "development"))
celery = make_celery(app)
register_tasks(celery)

if __name__ == "__main__":
    debug = os.environ.get("FLASK_ENV", "development") != "production"
    port = int(os.environ.get("PORT", 5000))
    # O debugger do Flask executa código: por padrão, só aceita conexões locais.
    host = os.environ.get("HOST", "127.0.0.1")
    app.run(host=host, port=port, debug=debug)
