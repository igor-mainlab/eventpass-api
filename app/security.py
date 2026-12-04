
import os
import secrets
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader


# Carrega as variáveis de ambiente locais.
# Preserva as variáveis já definidas no ambiente de execução.
load_dotenv(
    dotenv_path=Path(__file__).resolve().parent.parent / ".env",
    override=False
)


api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


@dataclass(frozen=True)
class Identidade:
    """Representa um cliente autenticado na API."""

    id_cliente: str
    perfil: str


def autenticar(
    api_key: str | None = Depends(api_key_header)
) -> Identidade:
    """Valida a API Key e identifica seu titular."""

    credenciais = (
        (
            os.getenv("API_KEY_CLIENTE_A"),
            Identidade("CLIENTE-A", "comprador")
        ),
        (
            os.getenv("API_KEY_CLIENTE_B"),
            Identidade("CLIENTE-B", "comprador")
        ),
        (
            os.getenv("API_KEY_PORTARIA_01"),
            Identidade("PORTARIA-01", "portaria")
        )
    )

    if api_key:
        for chave, identidade in credenciais:
            if chave and secrets.compare_digest(
                api_key.encode("utf-8"),
                chave.encode("utf-8")
            ):
                return identidade

    raise HTTPException(
        status_code=401,
        detail="Credencial ausente ou inválida.",
        headers={"WWW-Authenticate": "APIKey"}
    )


def exigir_comprador(
    identidade: Identidade = Depends(autenticar)
) -> Identidade:
    """Restringe o acesso ao perfil comprador."""

    if identidade.perfil != "comprador":
        raise HTTPException(
            status_code=403,
            detail="Operação restrita a compradores."
        )

    return identidade


def exigir_portaria(
    identidade: Identidade = Depends(autenticar)
) -> Identidade:
    """Restringe o acesso ao perfil portaria."""

    if identidade.perfil != "portaria":
        raise HTTPException(
            status_code=403,
            detail="Operação restrita a portarias."
        )

    return identidade
