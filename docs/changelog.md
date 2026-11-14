# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [0.1.0] - 2026-11-14

### Adicionado (Added)
- **Configurações e Variáveis de Ambiente (`/configs/settings.py` & `.env.example`):** Implementação do gerenciamento de configurações com `pydantic-settings` (validando ambiente, debug, chaves secretas, JWT, PostgreSQL/SQLModel, Redis e Celery) e disponibilização do template `.env.example` para configuração local.
- **Ponto de Entrada (`main.py`):** Criação do arquivo principal de inicialização da aplicação FastAPI.
- **Gerenciamento de Dependências e Ambiente (`.python-version`, `pyproject.toml`, `uv.lock`):** Fixação da versão do Python, definição das dependências do projeto e travamento determinístico de pacotes utilizando o gerenciador `uv`.
- **Qualidade de Código e Testes (`pytest.ini`):**  estruturação base para execução de testes automatizados com `pytest`.
- **Documentação Inicial (`README.md`, `/docs/changelog.md`):** Adição do guia introdutório do projeto e criação do registro histórico de alterações.
- **Controle de Versão (`.gitignore`):** Definição das regras para ignorar arquivos sensíveis (como `.env`), caches (`__pycache__/`) e ambientes virtuais no repositório Git.