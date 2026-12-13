# Triagem Inteligente de Chamados de TI (P0 - Primeiro Fluxo LLM)

Aplicacao de linha de comando (CLI) em Python que utiliza um Modelo de Linguagem Grande (LLM) para estruturar relatos informais de incidentes tecnicos em triagens padronizadas para equipes de suporte.

## 1. Problema Escolhido e Publico-Alvo
* **Problema:** Usuarios finais frequentemente abrem chamados de suporte com descricoes vagas, emocionais ou desestruturadas (ex.: *"o sistema morreu e preciso fechar a folha agora"*), atrasando a priorizacao.
* **Usuario / Publico:** Analistas de Service Desk / Suporte N1 que precisam classificar rapidamente categoria, nivel de urgencia, resumo tecnico e primeira acao de diagnostico.

## 2. Justificativa para o Uso de LLM
Regras deterministicas (expressoes regulares ou listas de palavras-chave) falham diante da variacao linguistica, erros de digitacao e contexto operacional (por exemplo, diferenciar um problema isolado de uma parada critica em horario de reuniao ou fechamento). O LLM responde com compreensao semantica e extracao estruturada em linguagem natural.

## 3. Funcionamento da Solucao
1. O modulo `src/config.py` carrega e valida a existencia da variavel `GEMINI_API_KEY` a partir do ambiente (`.env`), sem expor credenciais no codigo.
2. O modulo `src/llm_client.py` valida a entrada do usuario (bloqueando textos vazios ou curtos demais), monta o prompt estruturado e envia a requisicao ao modelo Gemini (`models/gemini-3.5-flash-lite`).
3. A resposta retorna padronizada em quatro campos (`Categoria`, `Urgencia`, `Resumo Tecnico` e `Acao Imediata Sugerida`), com tratamento controlado para falhas de autenticacao ou rede.

## 4. Limites do Projeto
* Nao possui integracao direta com sistemas de tickets (Jira, ServiceNow, GLPI); opera via terminal.
* Nao mantem historico de conversas anteriores (cada execucao e *stateless*).
* A classificacao de urgencia depende exclusivamente do texto informado pelo usuario, sem consultar telemetria real da rede.

## 5. Instalacao (Ambiente Limpo)

### Pre-requisitos
* Python 3.10 ou superior
* Uma chave de API gratuita do Google AI Studio (`GEMINI_API_KEY`)

### Passo a passo
A€`bash
# 1. Clone o repositorio
git clone https://github.com/Carregosa/P0-Primeiro-Fluxo-LLM.git
cd P0-Primeiro-Fluxo-LLM

# 2. Crie e ative um ambiente virtual
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1

# 3. Instale as dependencias
pip install -r requirements.txt
```

## 6. Configuracao do Acesso ao LLM
Copie o arquivo de exemplo e insira sua chave real:
```bash
cp .env.example .env
```
Edite o arquivo `.nv`:
```nv
GEMINI_API_KEY=cole_sua_chave_aqui
GEMINI_MODEL=models/gemini-3.5-flash-lite
```
* **Testes reais:** Exigem uma `GEMINI_API_KEY` valida configurada no `.env`.
* **Testes simulados:** Utilizam *mocks* (`unittest.mock`) e executam localmente sem necessidade de chave ou acesso a internet.

## 7. Execucao

**Modo interativo:**
```bash
python -m src.main
```

**Modo direto via argumento:**
```bash
python -m src.main --texto "Ninguem no setor financeiro consegue acessar o sistema ERP nem imprimir."```

## 8. Exemplos de Entrada e Saida

### Exemplo 1: Entrada valida (Sucesso)
**Entrada:**
```text
A internet caiu no predio todo e temos reuniao com cliente em 10 minutos.
```
**Saida:**
```text
=== Triagem Inteligente de Chamados de TI ===

Analisando relato com LLM...

--- Resultado da Triagem ---
- Categoria: Rede
- Urgencia: Critica
- Resumo Tecnico: Falha de conectividade generalizada no predio afetando reuniao iminente com cliente.
- Acao Imediata Sugerida: Verificar o status do switch principal/roteador e o link da operadora de internet.
```

### Exemplo 2: Entrada vazia (Falha controlada)
**Entrada:**
```bash
python -m src.main --texto "   "```
**Saida:**
```text
[ENTRADA%20INVALIDA] A descricao do incidente esta vazia. Por favor, informe os detalhes do problema.
```

## 9. Execucao dos Testes
Para rodar a suite de testes automatizados (sem chamadas reais ao LLM):
```bash
pythest -v
```

## 10. Limitacoes Conhecidas
* Como o modelo responde em texto livre formatado por prompt (e nao *Structured Outputs* JSON estrito), pequenas variacoes de pontuacao podem ocorrer entre execucoes.
* Nao ha mecanismo de *retry* automatico em caso de instabilidade temporaria da API.

## 11. Video de Demonstracao
* **Link) YouTube - Nao Listado):** [INSERIR_LINK_DO_YOUTUBE_AQUI]
