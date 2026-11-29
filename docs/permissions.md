# Permissões e autenticação

Este documento descreve o controle de acesso implementado na API do Hawk-IF.
Ele representa o estado atual do código e deve ser atualizado quando autenticação,
grupos ou regras de autorização forem alterados.

## Visão geral

A API utiliza dois mecanismos diferentes:

1. **Autenticação:** identifica o usuário por meio de um JWT armazenado em cookie.
2. **Autorização:** verifica a associação do usuário autenticado a um dos grupos
   autorizados de `SystemGroups`.

Não há controle de acesso por operação individual nem por permissões granulares.
Um usuário é autorizado quando possui pelo menos um dos grupos informados na rota.

## Modelo de usuário e grupos

### Usuário

O modelo `User` contém:

- `id`: identificador UUID;
- `name`;
- `email`;
- `registration`;
- `campus_id`: campus ao qual o usuário pertence;
- `is_staff`: marcador administrativo;
- `groups`: relacionamento muitos para muitos com os grupos.

O campo `is_staff` não participa das verificações de autorização implementadas nas
rotas. A associação entre usuários e grupos é feita pela tabela `user_groups`.

### Grupos disponíveis

Os grupos do sistema são definidos em `account/groups.py`:

| Grupo | Valor persistido | Uso atual |
|---|---|---|
| `INSTITUTION_COORDINATOR` | `institution_coordinator` | Criar, alterar e excluir campi |
| `TEACHER_GROUP` | `teacher` | Ainda não usado como autorização nas rotas |
| `COORDINATOR_GROUP` | `coordinator` | Ainda não usado como autorização nas rotas |
| `COADS_GROUP` | `coads` | Operações administrativas de seções, andares e salas |
| `STUDENT_GROUP` | `student` | Ainda não usado como autorização nas rotas |

Os grupos são criados na inicialização da aplicação pelo módulo
`configs/setup.py`.

## Autenticação

### Identificação do usuário

As rotas protegidas usam `account.deps.user_dep`. A dependência lê o cookie
`access_token` da requisição e executa `get_current_user`:

1. Decodifica e valida o JWT;
2. obtém o identificador `sub`;
3. busca o usuário no repositório;
4. disponibiliza o objeto `User` para a rota.

Não há fallback para o cabeçalho `Authorization: Bearer` na dependência atual.
Apesar da existência de `OAuth2PasswordBearer` em `account/security.py`, o fluxo
implementado pelas rotas depende do cookie.

### JWT de acesso

`create_access_token` gera um token com:

- `sub`: ID UUID do usuário;
- `name`: nome do usuário;
- `iat`: instante de criação;
- `exp`: instante de expiração.

A duração é configurada por `ACCESS_TOKEN_EXPIRE_MINUTES`.
Por enquanto, `account/security.py` assina e valida os tokens com `SECRET_KEY`,
não com `JWT_SECRET_KEY`.

Se o token estiver ausente, malformado ou expirado, a API retorna `401` com
`WWW-Authenticate: Bearer`.

### JWT de atualização

`create_refresh_token` gera um token com:

- `sub`: ID UUID do usuário;
- `iat`: instante de criação;
- `exp`: instante de expiração;
- `type`: valor fixo `refresh`.

A duração é configurada por `REFRESH_TOKEN_EXPIRE_DAYS`.
A rota `/token/refresh/` exige esse tipo de token e devolve um novo cookie de
acesso.

### Cookies

O login definido pelas rotas grava dois cookies:

| Cookie | Conteúdo | Caminho | HttpOnly |
|---|---|---|---|
| `access_token` | JWT de acesso | `/` | Sim |
| `refresh_token` | JWT de atualização | `/token/refresh` | Sim |

Os cookies são marcados como `Secure` apenas quando o ambiente é `production`.
`SameSite` está configurado como `none` em todos os ambientes.

Não existe um endpoint de login por senha/SUAP implementado no projeto no estado
atual. Existe apenas o login auxiliar de desenvolvimento descrito abaixo.

### Endpoints de token

| Método | Caminho | Autenticação | Descrição |
|---|---|---|---|
| `POST` | `/token/verify/` | Não usa `user_dep`; lê `access_token` | Valida o JWT de acesso |
| `POST` | `/token/refresh/` | Cookie `refresh_token` | Substitui o cookie de acesso |
| `POST` | `/token/logout/` | Usuário autenticado | Remove os cookies de acesso e atualização |
| `POST` | `/token/login-any-user/` | Pública, somente em desenvolvimento | Emite tokens para um usuário pelo e-mail |

`POST /token/login-any-user/` é bloqueado fora de `development` pelo decorador
`allowed_environments`. A rota deve ser usada apenas em ambientes locais ou de
teste, pois permite selecionar diretamente qualquer usuário existente pelo e-mail.

## Regra de autorização por grupos

`require_groups(*allowed_groups)` é o decorador usado nas rotas:

1. resolve o usuário pelo cookie de acesso;
2. reúne os nomes dos grupos associados ao usuário;
3. aceita o usuário se houver interseção com pelo menos um grupo permitido;
4. retorna `403` caso o usuário não pertença a nenhum grupo permitido.

É uma autorização inclusiva: ao informar vários grupos, o usuário precisa apenas
pertencer a um deles.

Exemplo:

```python
Depends(require_groups(SystemGroups.COADS_GROUP))
```

Resposta típica de ausência de permissão:

- Status: `403 Forbidden`;
- detalhe: `You do not have permission to access this resource.`

Sem usuário válido ou com cookie ausente/expirado, a autenticação retorna `401`
antes da autorização.

## Autorização por escopo de campus

Além do grupo, várias rotas aplicam restrições pelo `campus_id` do usuário.
Essas verificações impedem que um usuário consulte ou altere recursos vinculados a
outro campus.

Esse vínculo é aplicado, por exemplo, em seções, andares e salas:

- listagens são filtradas pelo campus do usuário autenticado;
- consultas individuais recebem o campus como filtro;
- criação e atualização verificam se a seção ou o andar pertence ao campus;
- a exclusão de seção também compara explicitamente os campi.

O campus é derivado do usuário autenticado, não é escolhido livremente pelo cliente
nos campos protegidos por essas regras.

## Matriz de acesso das rotas

`/organization` é o prefixo das rotas de instituições, campi, seções e andares.

| Recurso | Operação | Requisitos atuais |
|---|---|---|
| `/organization/institutions/` | `POST`, `GET`, `GET/{id}`, `PATCH`, `DELETE` | Atualmente sem usuário nem verificação de grupo |
| `/organization/campuses/` | `POST`, `PATCH`, `DELETE` | Usuário autenticado + `institution_coordinator` |
| `/organization/campuses/` | `GET`, `GET/{id}` | Não há dependência de autenticação |
| `/organization/sections/` | `POST`, `PATCH`, `DELETE` | Usuário autenticado + `coads`; campus vinculado também é validado na criação/exclusão |
| `/organization/sections/` | `GET`, `GET/{id}` | Usuário autenticado; dados filtrados pelo campus |
| `/organization/floors/` | `POST`, `PATCH`, `DELETE` | Usuário autenticado + `coads`; seção/andar deve pertencer ao campus |
| `/organization/floors/` | `GET`, `GET/{id}` | Usuário autenticado; dados filtrados pelo campus |
| `/rooms/` | `POST`, `PATCH`, `DELETE` | Usuário autenticado + `coads`; sala de destino deve pertencer ao campus |
| `/rooms/` | `GET`, `GET/{id}` | Usuário autenticado; dados filtrados pelo campus |
| `/rooms/status-quantity/` | `GET` com SSE | Usuário autenticado; quantidade filtrada pelo campus |
| `/devices/` | `POST` | Usuário autenticado + `coads`; sala deve pertencer ao campus |
| `/devices/{device_id}/` | `PATCH`, `DELETE` | Usuário autenticado + `coads`; implementação ainda não disponível |
| `/devices/` e `/devices/{device_id}/` | `GET` | Sem autenticação registrada na rota; implementação ainda não disponível |
| `/account/me/` | `GET` | Usuário autenticado |
| `/account/me/groups/` | `GET` | Usuário autenticado |
| `/token/verify/` | `POST` | Valida o cookie de acesso diretamente |
| `/token/refresh/` | `POST` | Exige o cookie de refresh válido |
| `/token/logout/` | `POST` | Usuário autenticado |
| `/token/login-any-user/` | `POST` | Público somente em `development` |

## Painel administrativo

A aplicação inicializa o SQLAdmin em `/admin`.

Os views de usuários e grupos permitem listar e modificar esses dados, mas o
`main.py` atual não configura uma autenticação própria para o painel.
Portanto, o acesso ao SQLAdmin não deve ser considerado protegido pelas regras JWT
do Hawk-IF descritas acima até que seja acrescentado um `authentication_backend`.

## Rotas não protegidas e lacunas conhecidas

No estado atual do código existem diferenças entre os recursos pretendidos e os
controles efetivamente aplicados:

- instituições não possuem `user_dep` ou `require_groups`;
- campi e algumas consultas públicas não exigem autenticação;
- a leitura de dispositivos não possui implementação nem dependência de usuário;
- `is_staff` não concede automaticamente nenhuma permissão;
- não há política especial para usuários com vários grupos além da união dos grupos;
- não há autorização por instituição além das regras por campus já implementadas;
- a tela administrativa não está integrada ao JWT da API;
- não foi encontrado um fluxo funcional de login por senha/SUAP além do endpoint
  auxiliar de desenvolvimento.

Esses pontos devem ser confirmados antes de considerar o sistema pronto para
produção.