
import pytest

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


HEADERS_COMPRADOR = {
    "X-API-Key": "chave-teste-cliente-a"
}

HEADERS_PORTARIA = {
    "X-API-Key": "chave-teste-portaria-01"
}

HEADERS_INVALIDO = {
    "X-API-Key": "credencial-invalida"
}


DADOS_COMPRA = {
    "evento_id": "EVT-10",
    "comprador_nome": "Comprador Segurança",
    "comprador_cpf": "12345678909",
    "comprador_email": "seguranca@example.com"
}

DADOS_CHECKIN = {
    "qrcode_hash": "HASH-TESTE-SEGURANCA",
    "portaria_id": "PORTARIA-01"
}


def verificar_erro(resposta, status_esperado):
    """Verifica o formato padronizado dos erros HTTP."""

    assert resposta.status_code == status_esperado

    erro = resposta.json()

    assert erro["codigo_erro"] == f"HTTP_{status_esperado}"
    assert "mensagem" in erro
    assert "timestamp" in erro

    if status_esperado == 401:
        assert resposta.headers.get(
            "WWW-Authenticate"
        ) == "APIKey"


def test_eventos_sem_credencial():
    """Verifica se a listagem de eventos permanece pública."""

    resposta = client.get("/api/v1/eventos")

    assert resposta.status_code == 200


@pytest.mark.parametrize(
    "headers",
    [{}, HEADERS_INVALIDO],
    ids=["sem-credencial", "credencial-invalida"]
)
def test_emitir_ingresso_nao_autenticado(headers):
    """Bloqueia a emissão sem autenticação válida."""

    resposta = client.post(
        "/api/v1/ingressos",
        json=DADOS_COMPRA,
        headers=headers
    )

    verificar_erro(resposta, 401)


@pytest.mark.parametrize(
    "headers",
    [{}, HEADERS_INVALIDO],
    ids=["sem-credencial", "credencial-invalida"]
)
def test_consultar_ingresso_nao_autenticado(headers):
    """Bloqueia a consulta sem autenticação válida."""

    resposta = client.get(
        "/api/v1/ingressos/INGRESSO-TESTE",
        headers=headers
    )

    verificar_erro(resposta, 401)


@pytest.mark.parametrize(
    "headers",
    [{}, HEADERS_INVALIDO],
    ids=["sem-credencial", "credencial-invalida"]
)
def test_checkin_nao_autenticado(headers):
    """Bloqueia o check-in sem autenticação válida."""

    resposta = client.post(
        "/api/v1/checkin",
        json=DADOS_CHECKIN,
        headers=headers
    )

    verificar_erro(resposta, 401)


def test_portaria_nao_pode_emitir_ingresso():
    """Impede a emissão de ingressos pelo perfil portaria."""

    resposta = client.post(
        "/api/v1/ingressos",
        json=DADOS_COMPRA,
        headers=HEADERS_PORTARIA
    )

    verificar_erro(resposta, 403)


def test_portaria_nao_pode_consultar_ingresso():
    """Impede a consulta de ingressos pelo perfil portaria."""

    resposta = client.get(
        "/api/v1/ingressos/INGRESSO-TESTE",
        headers=HEADERS_PORTARIA
    )

    verificar_erro(resposta, 403)


def test_comprador_nao_pode_realizar_checkin():
    """Impede a realização de check-in pelo perfil comprador."""

    resposta = client.post(
        "/api/v1/checkin",
        json=DADOS_CHECKIN,
        headers=HEADERS_COMPRADOR
    )

    verificar_erro(resposta, 403)


def test_comprador_autenticado_emite_ingresso():
    """Permite a emissão por um comprador autenticado."""

    resposta = client.post(
        "/api/v1/ingressos",
        json=DADOS_COMPRA,
        headers=HEADERS_COMPRADOR
    )

    assert resposta.status_code == 201
    assert "id_ingresso" in resposta.json()


def test_comprador_autenticado_consulta_ingresso():
    """Permite a consulta por um comprador autenticado."""

    resposta_compra = client.post(
        "/api/v1/ingressos",
        json=DADOS_COMPRA,
        headers=HEADERS_COMPRADOR
    )

    assert resposta_compra.status_code == 201

    id_ingresso = resposta_compra.json()["id_ingresso"]

    resposta = client.get(
        f"/api/v1/ingressos/{id_ingresso}",
        headers=HEADERS_COMPRADOR
    )

    assert resposta.status_code == 200
    assert resposta.json()["id_ingresso"] == id_ingresso
