# FastAPI Status Monitor

Criei este projeto para praticar uma aplicação completa com Python, Next.js e PostgreSQL. A ideia veio da minha [API em Node.js](https://github.com/Artarq2/ApiNodeJS), mas aqui separei o backend e o frontend e reescrevi a API com FastAPI.

O fluxo é simples:

```text
Next.js (:3000) → FastAPI (:8000) → PostgreSQL (:5434)
```

O frontend consulta a API e mostra a situação do banco, sua versão e o número de conexões abertas.

## Tecnologias

- Python 3.12 e FastAPI
- SQLAlchemy com asyncpg
- PostgreSQL 16
- Next.js 15, React e TypeScript
- Docker e Docker Compose

## Como executar

O modo mais simples é usar Node.js 20.19+ e Docker. Na primeira execução, instalo as dependências do frontend e inicio o ambiente pela raiz:

```bash
npm --prefix frontend install
npm run dev
```

Nesse modo, deixo o PostgreSQL e o FastAPI no Docker e executo o frontend com `next dev`. Assim, as alterações no frontend aparecem durante o desenvolvimento.

Acesse:

- Frontend: http://localhost:3000
- API: http://localhost:8000
- Status: http://localhost:8000/api/v1/status
- Swagger: http://localhost:8000/docs

Para encerrar o ambiente:

```bash
npm run docker:down
```

## Executar tudo no Docker

Se eu quiser rodar o build completo, incluindo o frontend em modo de produção, uso:

```bash
npm run docker:up
```

Para acompanhar os logs ou parar os contêineres:

```bash
npm run logs
npm run docker:down
```

O PostgreSQL fica disponível na porta `5434`, pois as portas `5432` e `5433` já estavam ocupadas no meu ambiente.

## Endpoint de status

O endpoint principal é:

```http
GET /api/v1/status
```

Ele faz uma consulta real ao PostgreSQL e retorna:

```json
{
  "update_at": "2026-06-21T12:00:00Z",
  "dependencies": {
    "database": {
      "status": "healthy",
      "database_version": "16.14",
      "max_connections": 100,
      "open_connections": 1
    }
  }
}
```

Também mantive `GET /status` como atalho. Se o banco estiver indisponível, a API responde com HTTP `503`. Outros métodos em `/api/v1/status` recebem HTTP `405`.

## O que implementei

- conexão assíncrona com PostgreSQL;
- endpoint versionado e documentação Swagger;
- tratamento de indisponibilidade do banco;
- CORS para comunicação com o frontend;
- interface com estados de carregamento, sucesso e erro;
- atualização manual do status;
- imagens separadas para backend e frontend;
- volume persistente e healthcheck do PostgreSQL;
- teste de integração para os retornos `200` e `405`;
- lint, TypeScript estrito e auditoria de dependências.

## Estrutura

```text
.
├── backend/
│   ├── app/          # API, configurações e acesso ao banco
│   └── tests/        # testes de integração
├── frontend/
│   └── app/          # interface Next.js
├── docker-compose.yml
└── package.json      # comandos gerais do projeto
```

## Execução local sem o backend no Docker

Caso eu queira executar o FastAPI diretamente na máquina, preciso de Python 3.12 com `pip` e `venv`.

Primeiro, inicio somente o banco:

```bash
docker compose up -d db
```

Depois, preparo o backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
fastapi dev app/main.py
```

Em outro terminal, inicio o frontend:

```bash
cd frontend
cp .env.local.example .env.local
npm install
npm run dev
```
