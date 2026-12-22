import os

from dotenv import load_dotenv


load_dotenv()
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-inseguro")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "jwt-secret-inseguro")
    # Senha do admin criado na primeira execução (admin123 só vale fora de produção)
    OMR_ADMIN_PASSWORD = os.environ.get("OMR_ADMIN_PASSWORD") or "admin123"
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # 1h
    JWT_REFRESH_TOKEN_EXPIRES = 604800  # 7d
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "tiff"}
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 300
    CELERY_BROKER_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    DEFAULT_PAGE_SIZE = 10
    MAX_PAGE_SIZE = 100
    MIN_MARK_AREA = 50
    MAX_MARK_AREA = 800
    BLUR_KERNEL_SIZE = (5, 5)
    THRESHOLD_VALUE = 150


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR,'dev_app.db')}"
    SQLALCHEMY_ECHO = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    CACHE_TYPE = "SimpleCache"
    UPLOAD_FOLDER = "/tmp/test_uploads"
    JWT_SECRET_KEY = "test-jwt-secret"


class ProductionConfig(Config):
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379/0")


SEGREDOS_PUBLICOS = {
    "",
    "admin123",
    "dev-secret-inseguro",
    "jwt-secret-inseguro",
    "change-this-to-a-random-secret",
    "change-this-to-another-random-secret",
}


def validar_producao(config) -> None:
    """Impede subir em produção com segredo ausente ou publicado no repositório."""
    faltando = [
        nome
        for nome in ("SECRET_KEY", "JWT_SECRET_KEY", "OMR_ADMIN_PASSWORD")
        if (config.get(nome) or "") in SEGREDOS_PUBLICOS
    ]
    if not config.get("SQLALCHEMY_DATABASE_URI"):
        faltando.append("DATABASE_URL")
    if faltando:
        raise RuntimeError(
            "Defina valores próprios no .env para produção: " + ", ".join(faltando)
        )


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
