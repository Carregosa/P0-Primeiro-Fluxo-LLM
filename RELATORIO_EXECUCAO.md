# Relatorio de Execucao - P0: Primeiro Fluxo LLM

## 1. Evolucao por Nivel
* **Nivel Basico (`v0.1-basico`):** Implementacao da estrutura inicial do projeto e fluxo minimo de chamada ao modelo Gemini.
* **Nivel Intermediario (`v0.2-intermediario`):** Separacao de responsabilidades (`config.py`, `llm_client.py`, `main.py`), criacao de prompt estruturado para triagem N1, validacao de entrada vazia/curta e tratamento de excecoes de credencial e rede.
* **Nivel Avancado (`v0.3-avancado`):** Adicao de suporte a argumento CLI (`--texto`), criacao de suite de testes unitarios com *mocks* (`tests/test_fluxo.py`) sem consumo de API, atualizacao do modelo padrao para `models/gemini-3.5-flash-lite` e integracao via branch e Pull Request (`#1`) no GitHub.

## 2. Decisoes Principais

| Decisao Tomada | Alternativa Considerada | Justificativa |
| :--- | :--- | :--- |
| Uso do SDK oficial `google-genai` com modelo `models/gemini-3.5-flash-lite` | Uso de modelos legados (`gemini-2.5-flash` / `gemini-2.0-flash`) ou chamadas HTTP manuais | O Google AI Studio oferece tier gratuito acessivel para avaliacao por pares, e `models/gemini-3.5-flash-lite` e o modelo ativo recomendado pela API para novas chaves. |
| Injecao opcional do parametro `client` na funcao `processar_triagem` | Instanciar o cliente exclusivamente dentro da funcao e usar *monkeypatch* global | Permitir injetar um `MagicMock` diretamente torna os testes unitarios mais limpos, explicitos e independentes de rede. |
| Validacao local de tamanho minimo (10 caracteres) antes da chamada ao LLM | Enviar qualquer texto nao vazio diretamente para o modelo | Evita gasto desnecessario de tokens e latencia de rede com entradas sem significado semantico (ex.: `"oi"`, `"teste"`). |

## 3. Testes e Resultados

| Teste | Entrada ou Situacao | Resultado Esperado | Resultado Obtido |
| :--- | :--- | :--- | :--- |
| **Entrada valida (real)** | `"A internet caiu no predio todo e temos reuniao com cliente em 10 minutos."` com chave valida | Classificacao estruturada com Categoria Rede e Urgencia Alta/Critica | Retornou os 4 campos estruturados conforme esperado (codigo saida `0`)  |
| **Entrada vazia (real/simulado)** | String vazia `""` ou apenas espacos `"  "` | Bloqueio antes da chamada a API e mensagem orientativa | Exibiu `[ENTRADA INVALIDA]` e encerrou com codigo `2` |
| **Credencial ausente (real/simulado)** | `.env` sem `GEMINI_API_KEY` ou com valor padrao | Alerta claro sem expor variaveis sensiveis | Exibiu `[ERRO DE CONFIGURACAO]` informando como configurar o `.env` (codigo `1`) |
| **Credencial invalida (real/simulado)** | `GEMINI_API_KEY="chave_falsa_123"` | Encerramento controlado informando falha de autenticacao | Capturou `APIError` (400/401) e exibiu `[ERRO DE COMUNICACAO]` informando falha de autenticacao (codigo `3`) |
| **Falha de comunicacao (simulado)** | Simulacao de `ConnectionError` no cliente LLM | Mensagem compreensivel ao usuario sem *traceback* bruto | Exibiu `[ERRO DE COMUNICACAO] Falha inesperada... ConnectionError (codigo `3`) |
| **Suite automatizada sem LLM** | Execucao de `pytest -v` offline | Todos os 6 testes unitarios passam sem chamadas externas | `6 passed` em 0.89 segundos |

## 4. Falhas e Limitacoes
* **O que aconteceu:** Durante os primeiros testes reais de integracao, a chamada a API retornou erro HTTP `404 NOT_FOUND` informando que o modelo `models/gemini-2.5-flash` nao estava mais disponivel para novos usuarios. Alem disso, a gravacao inicial do `.nv` via `Set-Content -Encoding UTF8` no PowerShell 5.1 inseriu assinatura BOM no arquivo.
* **Como foi identificado:** O tratamento de excecoes da aplicacao capturou o codigo `404` e exibiu `[ERRO DE COMUNICACAO]`, e a inspecao via `client.models.list()` revelou a mensagem detalhada da API indicando o modelo substituto.
* **Como foi tratado:** O arquivo `.env` passou a ser gerado sem BOM (`[System.IO.File]::WriteAllLines`) e o modelo padrao foi atualizado para `models/gemini-3.5-flash-lite` em `.nv`, `.env.example` E src/config.py.
* **Limitacao remanescente:** Caso o provedor deprecie o identificador do modelo no futuro, sera necessario atualizar a variavel `GEMINI_MODEL` no `.nv`.

## 5. Uso de IA no Desenvolvimento
* **Ferramenta utilizada:** Gemini (assistente de IA).
* **Tarefa delegada:** Estruturacao inicial do projeto em 3 niveis, geracao dos casos de teste unitario com `unittest.mock`, diagnostico do erro 404 do modelo e revisao da clareza do `README.md` e relatorio.
* **Resultado aproveitado:** Esqueleto da injecao de dependencia do cliente (`client=None`), comandos de inspecao de modelos disponiveis na API e estrutura das tabelas do relatorio.
* **Correcoes realizadas:** Ajuste do modelo padrao para `models/gemini-3.5-flash-lite`, gravacao do `.env` sem BOM UTF-8 no Windows e refinamento das mensagens de erro da CLI.
* **Forma de verificacao:** Execucao manual de todos os cenarios de erro no terminal (com e sem chave valida) e validacao via `pytest -v`.

## 6. Reflexao Final
* **Principal aprendizado:** A maior parte da engenharia em aplicacoes com LLM nao esta na chamada ao modelo em si, mas na validacao previa das entradas, na protecao de segredos, na adaptacao as mudancas de modelos do provedor e no isolamento do cliente para permitir testes deterministicos sem custo.
* **Competencia mais desenvolvida:** Separacao de responsabilidades e escrita de testes automatizados utilizando *mocks* para servicos externos.
* **Aspecto a aprimorar:** Implementar validacao estruturada da saida (usando *Structured Outputs* / Pydantic) para garantir que o LLM nunca quebre o formato esperado pelo sistema consumidor.
