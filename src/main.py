import argparse
import sys
from src.config import carregar_configuracao, ConfigError
from src.llm_client import (
    processar_triagem,
    ValidacaoEntradaError,
    ComunicacaoLLMError,
)

def executar_cli(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Triagem Inteligente de Chamados de TI")
    parser.add_argument("--texto", type=str, help="Relato do problema para análise direta")
    args = parser.parse_args(argv)

    print("=== Triagem Inteligente de Chamados de TI ===")
    try:
        config = carregar_configuracao()
    except ConfigError as e:
        print(f"\n[ERRO DE CONFIGURAÇÃO] {e}", file=sys.stderr)
        return 1

    if args.texto is not None:
        relato = args.texto
    else:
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
