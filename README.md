# Hawk-IF-Backend
Backend do [Hawk IFRN](https://github.com/Hawk-IF/) criado com 
python e utilizando fastapi

## Sumario
- [O que você encontra aqui](#o-que-você-encontra-aqui)
- [Como Rodar](#como-rodar)
- [Variáveis de ambiente](#variáveis-de-ambiente)
- [Migrações de banco de dados](#migrações-de-banco-de-dados)

## O que você encontra aqui
- **Neste README:** requisitos, instruções para instalar e executar o backend, variáveis de ambiente e comandos de migração do banco.
- **Em [`/docs`](docs/):** [permissões](docs/permissions.md), [comandos](docs/commands/) e [histórico de alterações](docs/changelog.md).
- **Na documentação completa:** consulte o [repositório de documentação do Hawk IF](https://github.com/Hawk-IF/Hawk-IF-Docs).


## Como Rodar
O sistema tem alguns requisitos minimos para rodar:

### Requisitos
- python (versão no arquivo [.python-version](.python-version))
- uv ou pip para gerenciar as dependencias do python
- postgresql
- git e github

### Clonando o repositorio
para clonar o repositorio basta rodar:

```bash
git clone https://github.com/Hawk-IF/Hawk-IF-Backend ./backend
```

### Baixando das dependencias do python:
com o uv use:

```bash
uv sync
```

### Rodando em Dev:

com o uv use:

```bash
uv run main.py
```

## Variáveis de ambiente

Copie o arquivo [.env.example](.env.example) para `.env` e ajuste os valores para o seu ambiente. Não compartilhe nem versione o arquivo `.env`, pois ele pode conter credenciais e chaves secretas.

| Chave | Descrição |
|---|---|
| `ENVIRONMENT` | Ambiente da aplicação: `development` ou `production`. |
| `DEBUG` | Ativa ou desativa o modo de depuração. |
| `SECRET_KEY` | Chave secreta geral da aplicação. |
| `CORS_ALLOWED_ORIGINS` | Lista JSON de origens permitidas pelo CORS, incluindo protocolo e porta quando aplicável. |
| `JWT_SECRET_KEY` | Chave secreta destinada à configuração de JWT. |
| `JWT_ALGORITHM` | Algoritmo usado para JWT. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Validade do token de acesso, em minutos. |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Validade do token de atualização, em dias. |
| `POSTGRES_USER` | Usuário do PostgreSQL. |
| `POSTGRES_PASSWORD` | Senha do usuário do PostgreSQL. |
| `POSTGRES_SERVER` | Host ou endereço do servidor PostgreSQL. |
| `POSTGRES_PORT` | Porta do PostgreSQL. |
| `POSTGRES_DB` | Nome do banco de dados PostgreSQL. |
| `REDIS_HOST` | Host ou endereço do servidor Redis. |
| `REDIS_PORT` | Porta do Redis. |
| `REDIS_DB` | Índice do banco Redis usado pela aplicação. |
| `REDIS_PASSWORD` | Senha do Redis, se necessária. |
| `CELERY_BROKER_URL` | URL de conexão do broker do Celery. |
| `CELERY_RESULT_BACKEND` | URL de conexão do backend de resultados do Celery. |

## Migrações de banco de dados

As alterações no banco são gerenciadas pelo Alembic.

```bash
# criar uma nova revisão a partir das alterações nos modelos
uv run alembic revision --autogenerate -m "descricao da alteracao"

# aplicar todas as migrações pendentes
uv run alembic upgrade head

# verificar o estado atual
uv run alembic current
```