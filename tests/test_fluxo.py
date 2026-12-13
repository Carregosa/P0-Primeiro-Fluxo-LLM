from unittest.mock import MagicMock
import pytest
from google.genai.errors import APIError

from src.config import carregar_configuracao, ConfigError
from src.llm_client import (
    validar_entrada,
    processar_triagem,
    ValidacaoEntradaError,
    ComunicacaoLLMError,
)

def test_entrada_vazia_dispara_erro():
    with pytest.raises(ValidacaoEntradaError):
        validar_entrada("   ")

def test_entrada_muito_curta_dispara_erro():
    with pytest.raises(ValidacaoEntradaError):
        validar_entrada("oi")

def test_credencial_ausente_dispara_erro(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    with pytest.raises(ConfigError) as exc:
        carregar_configuracao()
    assert "GEMINI_API_KEY" in str(exc.value)

def test_fluxo_sucesso_simulado():
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = (
        "- Categoria: Rede\n"
        "- Urgência: Alta\n"
        "- Resumo Técnico: Queda total de conectividade Wi-Fi no setor financeiro.\n"
        "- Ação Imediata Sugerida: Verificar status do switch e access point do andar."
    )
    mock_client.models.generate_content.return_value = mock_response

    resultado = processar_triagem(
        relato="Ninguém no financeiro consegue abrir nenhum site nem o sistema interno.",
        api_key="chave_falsa_para_teste",
        model="gemini-2.5-flash",
        client=mock_client,
    )

    assert "Categoria: Rede" in resultado
    assert "Urgência: Alta" in resultado
    mock_client.models.generate_content.assert_called_once()

def test_credencial_invalida_simulada():
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = APIError(
        code=401, response_json={"error": {"message": "API key not valid"}}
    )

    with pytest.raises(ComunicacaoLLMError) as exc:
        processar_triagem(
            relato="Meu computador não liga desde hoje cedo.",
            api_key="chave_invalida",
            model="gemini-2.5-flash",
            client=mock_client,
        )
    assert "autenticação" in str(exc.value).lower()

def test_falha_comunicacao_simulada():
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = ConnectionError("Timeout de rede")

    with pytest.raises(ComunicacaoLLMError) as exc:
        processar_triagem(
            relato="Impressora do RH está piscando luz vermelha.",
            api_key="chave_teste",
            model="gemini-2.5-flash",
            client=mock_client,
        )
    assert "ConnectionError" in str(exc.value)
