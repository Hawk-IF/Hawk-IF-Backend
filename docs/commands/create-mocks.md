# Criar dados de mock

O comando cria registros de teste para instituições, campi, seções, andares,
salas, dispositivos e usuários, relacionando os registros e gerando valores de
exemplo com Faker. Ele não cria grupos: cada usuário novo recebe aleatoriamente
um ou dois grupos já cadastrados que estejam definidos em `SystemGroups`.

As quantidades são relativas ao pai da hierarquia. Por exemplo:

- `Instituições: 2` cria 2 instituições.
- `Campi por instituição: 3` cria 3 campi em cada instituição.
- `Seções por campus: 2` cria 2 seções em cada campus.
- `Andares por seção: 4` cria 4 andares em cada seção.
- `Usuários por campus: 10` cria 10 usuários em cada campus.
- `Salas por andar: 5` cria 5 salas em cada andar.
- `Dispositivos por sala: 2` cria 2 dispositivos em cada sala.

Com 2 instituições, 3 campi por instituição e 10 usuários por campus, por
exemplo, o comando cria 6 campi e 60 usuários no total. Os totais são sempre
calculados pela multiplicação dos níveis da hierarquia.

As salas são distribuídas entre os andares disponíveis e alternam status e
tipos definidos pelos enums. Os dispositivos são distribuídos entre as salas,
recebem IPs únicos e utilizam máscara padrão.

Execute na raiz do repositório, com o banco configurado no arquivo `.env` e as
migrações aplicadas:

```bash
uv run commands/create_mocks.py
```

O comando pergunta quantos registros devem ser criados em cada nível. Pressione
Enter para usar o padrão de 5 registros ou informe `0` para não criar registros
naquele nível. A quantidade informada para uma entidade é aplicada a cada pai,
não como um total geral. A quantidade de vínculos é gerada automaticamente:
cada usuário recebe um ou dois grupos, conforme a quantidade de grupos de
sistema disponíveis.

Os dados são inseridos sem apagar ou modificar registros existentes. Se um
modelo dependente for solicitado sem registros-pai disponíveis, ou se ainda não
houver grupos definidos em `SystemGroups` no banco, o comando apresenta um erro
e não conclui a transação. Os grupos de sistema são cadastrados pela inicialização
da aplicação. Não é necessário alterar o schema; o banco deve estar atualizado
com `uv run alembic upgrade head`.
