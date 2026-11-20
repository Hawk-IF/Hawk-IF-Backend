# Criar dados de mock

O comando cria registros de teste para instituições, campi, seções, andares e
usuários, relacionando os registros e gerando valores de exemplo com Faker. Ele
não cria grupos: cada usuário novo recebe aleatoriamente um ou dois grupos já
cadastrados que estejam definidos em `SystemGroups`.

Execute na raiz do repositório, com o banco configurado no arquivo `.env` e as
migrações aplicadas:

```bash
uv run commands/create_mocks.py
```

O comando pergunta quantos registros de cada modelo deve ser criado. Pressione
Enter para usar o padrão de 5 registros ou informe `0` para não criar registros
daquele modelo. A quantidade de vínculos é gerada automaticamente: cada usuário
recebe um ou dois grupos, conforme a quantidade de grupos de sistema disponíveis.

Os dados são inseridos sem apagar ou modificar registros existentes. Se um
modelo dependente for solicitado sem registros-pai disponíveis, ou se ainda não
houver grupos definidos em `SystemGroups` no banco, o comando apresenta um erro
e não conclui a transação. Os grupos de sistema são cadastrados pela inicialização
da aplicação. Não é necessário alterar o schema; o banco deve estar atualizado
com `uv run alembic upgrade head`.
