from google import genai
from google.genai.errors import APIError

class ValidacaoEntradaError(Exception):
    """Erro quando a entrada do usuário é vazia ou inválida."""

class ComunicacaoLLMError(Exception):
    """Erro controlado na comunicação ou autenticação com o provedor LLM."""

PROMPT_SISTEMA = """Você é um assistente de triagem de suporte técnico N1.
Analise o relato do usuário e responda estritamente no formato abaixo:
- Categoria: [Rede | Hardware | Software | Acesso/Senha | Outros]
- Urgência: [Baixa | Média | Alta | Crítica]
- Resumo Técnico: (1 frase objetiva)
- Ação Imediata Sugerida: (1 passo prático para o analista)
"""

def validar_entrada(relato: str) -> str:
    if not relato or not relato.strip():
        raise ValidacaoEntradaError(
            "A descrição do incidente está vazia. Por favor, informe os detalhes do problema."
        )
    if len(relato.strip()) < 10:
        raise ValidacaoEntradaError(
            "Descrição muito curta. Informe pelo menos 10 caracteres para uma triagem útil."
        )
    return relato.strip()

def processar_triagem(relato: str, api_key: str, model: str, client=None) -> str:
    texto_limpo = validar_entrada(relato)
    try:
        genai_client = client if client is not None else genai.Client(api_key=api_key)
        prompt_completo = f"{PROMPT_SISTEMA}\n\nRelato do usuário:\n{texto_limpo}"
        response = genai_client.models.generate_content(
            model=model,
            contents=prompt_completo,
        )
        if not response or not response.text:
            raise ComunicacaoLLMError("O modelo retornou uma resposta vazia.")
        return response.text.strip()
    except APIError as e:
        if e.code in (400, 401, 403):
            raise ComunicacaoLLMError(
                f"Falha de autenticação ou permissão na API (código {e.code}). Verifique sua credencial."
            ) from e
        raise ComunicacaoLLMError(
            f"Erro de comunicação com o serviço de IA (código {e.code}). Tente novamente mais tarde."
        ) from e
    except Exception as e:
        raise ComunicacaoLLMError(
            f"Falha inesperada ao contactar o provedor LLM: {type(e).__name__}"
        ) from e
