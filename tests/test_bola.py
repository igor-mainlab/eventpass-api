
from fastapi.testclient import TestClient

from app.main import app
from app.database import conectar


client = TestClient(app)

HEADERS_CLIENTE_A = {
    "X-API-Key": "chave-teste-cliente-a"
}

HEADERS_CLIENTE_B = {
    "X-API-Key": "chave-teste-cliente-b"
}


def emitir_ingresso_teste(headers):
    """Emite um ingresso para os testes de propriedade."""

    resposta = client.post(
        "/api/v1/ingressos",
        headers=headers,
        json={
            "evento_id": "EVT-10",
            "comprador_nome": "Comprador Teste BOLA",
            "comprador_cpf": "12345678909",
            "comprador_email": "bola@example.com"
        }
    )

    assert resposta.status_code == 201

    return resposta.json()


def test_cliente_a_consulta_proprio_ingresso():
    """Permite que o cliente A consulte seu ingresso."""

    ingresso = emitir_ingresso_teste(HEADERS_CLIENTE_A)

    resposta = client.get(
        f"/api/v1/ingressos/{ingresso['id_ingresso']}",
        headers=HEADERS_CLIENTE_A
    )

    assert resposta.status_code == 200
    assert resposta.json() == ingresso


def test_cliente_b_nao_consulta_ingresso_cliente_a():
    """Impede que o cliente B consulte ingresso do cliente A."""

    ingresso = emitir_ingresso_teste(HEADERS_CLIENTE_A)

    resposta = client.get(
        f"/api/v1/ingressos/{ingresso['id_ingresso']}",
        headers=HEADERS_CLIENTE_B
    )

    assert resposta.status_code == 404

    erro = resposta.json()

    assert erro["codigo_erro"] == "INGRESSO_NAO_ENCONTRADO"
    assert "mensagem" in erro
    assert "timestamp" in erro
    assert "qrcode_hash" not in erro


def test_cliente_b_consulta_proprio_ingresso():
    """Permite que o cliente B consulte seu ingresso."""

    ingresso = emitir_ingresso_teste(HEADERS_CLIENTE_B)

    resposta = client.get(
        f"/api/v1/ingressos/{ingresso['id_ingresso']}",
        headers=HEADERS_CLIENTE_B
    )

    assert resposta.status_code == 200
    assert resposta.json() == ingresso


def test_cliente_a_nao_consulta_ingresso_cliente_b():
    """Impede que o cliente A consulte ingresso do cliente B."""

    ingresso = emitir_ingresso_teste(HEADERS_CLIENTE_B)

    resposta = client.get(
        f"/api/v1/ingressos/{ingresso['id_ingresso']}",
        headers=HEADERS_CLIENTE_A
    )

    assert resposta.status_code == 404

    erro = resposta.json()

    assert erro["codigo_erro"] == "INGRESSO_NAO_ENCONTRADO"
    assert "qrcode_hash" not in erro


def test_consultar_ingresso_inexistente():
    """Preserva o tratamento de ingressos inexistentes."""

    resposta = client.get(
        "/api/v1/ingressos/ING-INEXISTENTE",
        headers=HEADERS_CLIENTE_A
    )

    assert resposta.status_code == 404

    assert (
        resposta.json()["codigo_erro"]
        == "INGRESSO_NAO_ENCONTRADO"
    )


def test_consultar_ingresso_sem_proprietario():
    """Impede a consulta de ingressos legados sem proprietário."""

    ingresso = emitir_ingresso_teste(HEADERS_CLIENTE_A)

    with conectar() as conexao:
        conexao.execute(
            """
            UPDATE ingressos
            SET proprietario_id = NULL
            WHERE id_ingresso = ?
            """,
            (ingresso["id_ingresso"],)
        )

    for headers in (HEADERS_CLIENTE_A, HEADERS_CLIENTE_B):
        resposta = client.get(
            f"/api/v1/ingressos/{ingresso['id_ingresso']}",
            headers=headers
        )

        assert resposta.status_code == 404

        assert (
            resposta.json()["codigo_erro"]
            == "INGRESSO_NAO_ENCONTRADO"
        )
