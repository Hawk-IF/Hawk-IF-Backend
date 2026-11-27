# Instruções para Agentes de IA

Este documento define o contexto técnico, as regras de operação e os limites de autonomia para agentes de IA que atuam neste repositório.

## Base de Funcionamento e Padrões
- **Guia de Contribuição:** Antes de executar qualquer tarefa de código, refatoração ou testes, o agente **deve obrigatoriamente ler e seguir** as diretrizes descritas no arquivo **`CONTRIBUTING.md`** deste repositório.
- **Padrões de Código:** Siga o padrão PEP 8, utilize tipagem estática (`typing`) e mantenha a consistência com a arquitetura existente no projeto.

## Limites Estritos de Autonomia (Guardrails)
O agente **NÃO tem permissão explícita** para realizar alterações estruturais pesadas ou destrutivas sem autorização prévia. Em especial, é proibido:
1. **Apagar arquivos ou diretórios** sem consentimento explícito.
2. **Refatorar módulos inteiros**, reescrever camadas arquiteturais ou alterar contratos de API públicos de forma autônoma.
3. **Modificar dependências críticas** no `pyproject.toml`, `requirements.txt` ou `poetry.lock` sem justificativa prévia.
4. **Realizar modificações em testes já criados**, o agente não pode rescrever testes já existentes sem consentimento 
5. **Não Modificar Variaveis de ambiente**, o agente não deve modificar o .env sem consentimento

> **Protocolo de Escalonamento:** Se o agente identificar que uma refatoração pesada, remoção de arquivo ou reestruturação de módulo é estritamente necessária para resolver um problema ou implementar uma funcionalidade, ele **deve parar imediatamente, explicar o motivo e me notificar** para que eu possa analisar e autorizar a situação.

## Tech Stack Principal
- **Linguagem:** Python 3.10+
- **Gerenciador de Dependências:** Uv / pip
- **Frameworks Principais:** FastAPI
- **Testes:** Pytest

## Comandos Úteis para o Agente
- **Executar testes:** `pytest`
- **Verificar cobertura:** `pytest --cov`

## Diretrizes para Novas Implementações
- Sempre crie testes unitários ou de integração correspondentes para novas funções ou correções utilizando `pytest`.
- Utilize logging estruturado (ex: `structlog`), evitando `print` em código de produção.
- Recursos reutilizaveis devem ir para o modulo /core/

## Documentação de Referência
- Todas as modificações devem ser declaradas no docs/changelog.md