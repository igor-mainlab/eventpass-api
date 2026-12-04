
import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from app import database
from app.services import cadastrar_eventos_iniciais


@pytest.fixture(autouse=True)
def banco_temporario(monkeypatch):
    """
    Cria um banco temporário isolado para cada teste.
    """

    with TemporaryDirectory() as diretorio:
        caminho = Path(diretorio) / "eventpass_test.db"

        # Redireciona as conexões para o banco temporário.
        monkeypatch.setattr(
            database,
            "DB_PATH",
            caminho
        )

        # Cria as tabelas e popula os eventos de exemplo.
        database.inicializar_banco()
        cadastrar_eventos_iniciais()

        yield caminho


@pytest.fixture(autouse=True)
def credenciais_teste(monkeypatch):
    """
    Configura credenciais fictícias e isoladas
    para os testes automatizados.
    """

    monkeypatch.setenv(
        "API_KEY_CLIENTE_A",
        "chave-teste-cliente-a"
    )

    monkeypatch.setenv(
        "API_KEY_CLIENTE_B",
        "chave-teste-cliente-b"
    )

    monkeypatch.setenv(
        "API_KEY_PORTARIA_01",
        "chave-teste-portaria-01"
    )
