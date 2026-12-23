"""Produção não pode subir com os segredos publicados no repositório."""

import os
import subprocess
import sys
from pathlib import Path


RAIZ = Path(__file__).resolve().parent.parent
CODIGO = """
import run
c = run.app.test_client()
def entrar(senha):
    dados = {"username": "admin", "password": senha}
    return c.post("/api/v1/auth/login", json=dados).status_code
print(run.app.debug, entrar("admin123"), entrar("senha-forte-do-teste"))
"""


def subir(tmp_path, **env):
    base = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG")}
    base |= {
        "FLASK_ENV": "production",
        "DATABASE_URL": f"sqlite:///{tmp_path}/app.db",
        "SECRET_KEY": "",
        "JWT_SECRET_KEY": "",
        "OMR_ADMIN_PASSWORD": "",
    }
    return subprocess.run(
        [sys.executable, "-c", CODIGO],
        cwd=RAIZ,
        env=base | env,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_recusa_segredos_padrao(tmp_path):
    r = subir(tmp_path)
    assert r.returncode != 0
    assert "SECRET_KEY, JWT_SECRET_KEY, OMR_ADMIN_PASSWORD" in r.stderr


def test_sobe_com_segredos_proprios(tmp_path):
    r = subir(
        tmp_path,
        SECRET_KEY="x" * 40,
        JWT_SECRET_KEY="y" * 40,
        OMR_ADMIN_PASSWORD="senha-forte-do-teste",
    )
    assert r.returncode == 0, r.stderr
    assert r.stdout.split() == ["False", "401", "200"]
    assert (tmp_path / "app.db").exists()
