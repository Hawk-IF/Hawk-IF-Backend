# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Não lançado]

### Adicionado (Added)
- Workflow de CI no GitHub Actions para executar pre-commit em pull requests e pushes para `main`, seguido dos testes com SQLite em memória, sem exigir servidor Redis ou segredos.
- Hooks de pre-commit para lint com Ruff, padronização de imports e verificação de tipos com mypy; testes ficam fora da execução padrão e podem ser executados manualmente pelo hook opcional.
- Tabela de referência das variáveis de ambiente e resumo das seções do README e da documentação em `/docs`.
- Configuração do CORS com origens permitidas definidas em `CORS_ALLOWED_ORIGINS`, carregadas por `configs.settings`.
- Documentação do sistema de autenticação, grupos e matriz de permissões em `docs/permissions.md`.
- Assinaturas das rotas CRUD de salas e dispositivos em `rooms/routes`, com repositórios, dependências e schemas associados ao prefixo `/rooms`.
- As quantidades dos dados de mock passaram a seguir a hierarquia: campi por instituição, seções por campus, andares por seção, usuários por campus, salas por andar e dispositivos por sala.
- Dados de mock para os modelos `Room` e `Device`, distribuídos entre andares e salas existentes ou criados pelo comando.
- Comando interativo `uv run commands/create_mocks.py` para popular os modelos com dados de teste relacionados. Usuários de mock recebem de um a dois grupos já definidos em `SystemGroups`; o comando não cria grupos. Documentação em `docs/commands/create-mocks.md`.
- Testes automatizados de CRUD para rotas de seções, incluindo validações de campos, chaves estrangeiras, unicidade composta e limite padrão da listagem.
- Sistema de migrações de banco de dados com Alembic, incluindo configuração integrada aos modelos SQLModel e documentação dos comandos de uso.

## [0.1.0] - 2026-11-14

### Adicionado (Added)
- **CRUD de organização:** Endpoints para instituições, campi, seções e andares, com schemas, repositórios e dependências dedicadas.
- **Configurações e Variáveis de Ambiente (`/configs/settings.py` & `.env.example`):** Implementação do gerenciamento de configurações com `pydantic-settings` (validando ambiente, debug, chaves secretas, JWT, PostgreSQL/SQLModel, Redis e Celery) e disponibilização do template `.env.example` para configuração local.
- **Ponto de Entrada (`main.py`):** Criação do arquivo principal de inicialização da aplicação FastAPI.
- **Gerenciamento de Dependências e Ambiente (`.python-version`, `pyproject.toml`, `uv.lock`):** Fixação da versão do Python, definição das dependências do projeto e travamento determinístico de pacotes utilizando o gerenciador `uv`.
- **Qualidade de Código e Testes (`pytest.ini`):**  estruturação base para execução de testes automatizados com `pytest`.
- **Documentação Inicial (`README.md`, `/docs/changelog.md`):** Adição do guia introdutório do projeto e criação do registro histórico de alterações.
- **Controle de Versão (`.gitignore`):** Definição das regras para ignorar arquivos sensíveis (como `.env`), caches (`__pycache__/`) e ambientes virtuais no repositório Git.

## 2026-12-13

### Adicionado (Added)
- Testes automatizados de CRUD para as rotas de instituições e campi, incluindo validações de dados, paginação, atualização parcial, identificadores UUID e permissões de acesso.
- Fixtures e factories de teste para instituições, campi e coordenadores institucionais, além de melhorias no mixin de verificação de permissões.
- Remoção da rota incompleta `POST /rooms/status` e de sua dependência não utilizada.
## [0.1.1] - 2026-12-03

### Adicionado (Added)
- CRUD completo de dispositivos, com endpoints para criação, listagem, consulta por ID, atualização e exclusão.
- Vinculação obrigatória dos dispositivos a um campus por meio de `campus_id`, permitindo o cadastro sem sala.
- Isolamento dos dispositivos por campus nas operações do COADS, impedindo o acesso a dispositivos de outros campi.
- Validação da compatibilidade entre o campus do dispositivo e o campus da sala associada.
- Atualização dos dados de mock para preencher o `campus_id` dos dispositivos de acordo com o campus de suas salas.
- Ajuste da listagem de dispositivos no painel administrativo para permitir dispositivos sem sala.
- Migração do banco de dados para adicionar a chave estrangeira `campus_id` à tabela de dispositivos.


