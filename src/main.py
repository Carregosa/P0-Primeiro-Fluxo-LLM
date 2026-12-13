import sys
from src.config import carregar_configuracao, ConfigError
from src.llm_client import (
    processar_triagem,
    ValidacaoEntradaError,
    ComunicacaoLLMError,
)

def executar_cli() -> int:
    print("=== Triagem Inteligente de Chamados de TI ===")
    try:
        config = carregar_configuracao()
    except ConfigError as e:
        print(f"\n[ERRO DE CONFIGURAÇÃO] {e}", file=sys.stderr)
        return 1

    try:
        relato = input("\nDescreva o problema relatado pelo usuário: ")
    except (EOFError, KeyboardInterrupt):
        print("\nOperação cancelada pelo usuário.")
        return 1

    try:
        print("\nAnalisando relato com LLM...")
        resultado = processar_triagem(
            relato=relato,
            api_key=config["api_key"],
            model=config["model"],
        )
        print("\n--- Resultado da Triagem ---")
        print(resultado)
        return 0
    except ValidacaoEntradaError as e:
        print(f"\n[ENTRADA INVÁLIDA] {e}", file=sys.stderr)
        return 2
    except ComunicacaoLLMError as e:
        print(f"\n[ERRO DE COMUNICAÇÃO] {e}", file=sys.stderr)
        return 3

if __name__ == "__main__":
    sys.exit(executar_cli())
