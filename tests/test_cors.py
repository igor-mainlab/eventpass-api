
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

ORIGEM_PERMITIDA = "http://localhost:3000"
ORIGEM_NAO_PERMITIDA = "https://site-externo.example"

DADOS_COMPRA = {
    "evento_id": "EVT-10",
    "comprador_nome": "Comprador Teste CORS",
    "comprador_cpf": "12345678909",
    "comprador_email": "cors@example.com"
}


def test_preflight_origem_permitida():
    """Permite o preflight de uma origem autorizada."""

    resposta = client.options(
        "/api/v1/ingressos",
        headers={
            "Origin": ORIGEM_PERMITIDA,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers":
                "Content-Type, X-API-Key"
        }
    )

    assert resposta.status_code == 200

    assert (
        resposta.headers["Access-Control-Allow-Origin"]
        == ORIGEM_PERMITIDA
    )

    metodos = resposta.headers[
        "Access-Control-Allow-Methods"
    ]

    assert "POST" in metodos

    cabecalhos = resposta.headers[
        "Access-Control-Allow-Headers"
    ].lower()

    assert "content-type" in cabecalhos
    assert "x-api-key" in cabecalhos

    assert (
        resposta.headers["Access-Control-Max-Age"]
        == "3600"
    )


def test_preflight_origem_nao_permitida():
    """Rejeita o preflight de uma origem não autorizada."""

    resposta = client.options(
        "/api/v1/ingressos",
        headers={
            "Origin": ORIGEM_NAO_PERMITIDA,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "X-API-Key"
        }
    )

    assert resposta.status_code == 400

    assert (
        "Access-Control-Allow-Origin"
        not in resposta.headers
    )


def test_preflight_metodo_nao_permitido():
    """Rejeita métodos HTTP fora da política CORS."""

    resposta = client.options(
        "/api/v1/ingressos",
        headers={
            "Origin": ORIGEM_PERMITIDA,
            "Access-Control-Request-Method": "DELETE"
        }
    )

    assert resposta.status_code == 400


def test_preflight_cabecalho_nao_permitido():
    """Rejeita cabeçalhos não autorizados."""

    resposta = client.options(
        "/api/v1/ingressos",
        headers={
            "Origin": ORIGEM_PERMITIDA,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers":
                "X-Cabecalho-Nao-Permitido"
        }
    )

    assert resposta.status_code == 400


def test_get_origem_permitida():
    """Retorna o cabeçalho CORS para origem autorizada."""

    resposta = client.get(
        "/api/v1/eventos",
        headers={
            "Origin": ORIGEM_PERMITIDA
        }
    )

    assert resposta.status_code == 200

    assert (
        resposta.headers["Access-Control-Allow-Origin"]
        == ORIGEM_PERMITIDA
    )


def test_get_origem_nao_permitida():
    """Não autoriza a leitura cruzada por outra origem."""

    resposta = client.get(
        "/api/v1/eventos",
        headers={
            "Origin": ORIGEM_NAO_PERMITIDA
        }
    )

    assert resposta.status_code == 200

    assert (
        "Access-Control-Allow-Origin"
        not in resposta.headers
    )


def test_cors_nao_substitui_autenticacao():
    """Uma origem permitida ainda precisa de API Key."""

    resposta = client.post(
        "/api/v1/ingressos",
        headers={
            "Origin": ORIGEM_PERMITIDA
        },
        json=DADOS_COMPRA
    )

    assert resposta.status_code == 401

    assert (
        resposta.json()["codigo_erro"]
        == "HTTP_401"
    )

    assert (
        resposta.headers["Access-Control-Allow-Origin"]
        == ORIGEM_PERMITIDA
    )


def test_cors_com_autenticacao_valida():
    """Permite a operação autenticada de origem autorizada."""

    resposta = client.post(
        "/api/v1/ingressos",
        headers={
            "Origin": ORIGEM_PERMITIDA,
            "X-API-Key": "chave-teste-cliente-a"
        },
        json=DADOS_COMPRA
    )

    assert resposta.status_code == 201

    assert "id_ingresso" in resposta.json()

    assert (
        resposta.headers["Access-Control-Allow-Origin"]
        == ORIGEM_PERMITIDA
    )
