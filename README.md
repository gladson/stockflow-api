# stockflow-api

Backend REST API para **Gerenciamento de Estoque** — construído com FastAPI, SQLAlchemy e SQLite, seguindo Arquitetura Hexagonal (Ports & Adapters), Clean Architecture e princípios SOLID.

Frontend: [stockflow-web](https://github.com/gladsonbrito/stockflow-web) — Dashboard React 19 + shadcn/ui + ECharts.

## Stack

| Tecnologia | Propósito |
|-------------|-----------|
| Python 3.13 | Linguagem |
| FastAPI 0.137+ | Framework web (com `fastapi[standard]`) |
| SQLAlchemy 2.0 | ORM |
| Alembic | Migrations de banco |
| SQLite | Banco de dados (desenvolvimento) |
| Pydantic + pydantic-settings | Schemas e configuração |
| pytest | Testes |
| uv | Gerenciador de pacotes e build |

## Como rodar

```bash
# Instalar dependências
uv sync

# Gerar e aplicar migrations
uv run alembic revision --autogenerate -m "descricao"
uv run alembic upgrade head

# Popular banco com dados de exemplo (320 produtos, 25 fornecedores, ~3000 movimentações)
uv run python seed.py

# Subir o servidor
uv run python main.py
# ou
fastapi dev main.py

# Rodar testes
uv run pytest -v
```

Acessar Swagger: `http://localhost:8000/docs`

---

## Endpoints da API

Todas as rotas de listagem usam paginação no padrão mongoose-paginate (`page`, `limit`, `docs`, `totalDocs`, `totalPages`, `hasNextPage`, `hasPrevPage`).

| Método | Rota | Descrição |
|--------|------|-----------|
| `GET` | `/api/v1/health` | Health check |
| `GET` | `/api/v1/products` | Listar produtos (paginado, filtros: `search`, `category_id`, `active_only`) |
| `POST` | `/api/v1/products` | Criar produto |
| `GET` | `/api/v1/products/{id}` | Obter produto |
| `PUT` | `/api/v1/products/{id}` | Atualizar produto |
| `DELETE` | `/api/v1/products/{id}` | Soft-delete (desativar) |
| `GET` | `/api/v1/stock` | Níveis de estoque (paginado) |
| `GET` | `/api/v1/stock/low` | Produtos abaixo do mínimo (paginado) |
| `GET` | `/api/v1/stock/{product_id}` | Nível de estoque de um produto |
| `POST` | `/api/v1/stock/add` | Entrada de estoque |
| `POST` | `/api/v1/stock/remove` | Saída de estoque |
| `POST` | `/api/v1/stock/adjust` | Ajuste de inventário |
| `GET` | `/api/v1/stock/{product_id}/movements` | Histórico de movimentações (paginado) |
| `GET` | `/api/v1/categories` | Listar categorias (paginado) |
| `POST` | `/api/v1/categories` | Criar categoria |
| `GET` | `/api/v1/categories/tree` | Árvore hierárquica de categorias |
| `GET` | `/api/v1/suppliers` | Listar fornecedores (paginado) |
| `POST` | `/api/v1/suppliers` | Criar fornecedor |
| `POST` | `/api/v1/suppliers/{id}/products/{pid}` | Vincular produto ao fornecedor |

---

## Estrutura do Projeto

```
backend/
├── main.py                          # Entry point — uvicorn.run
├── seed.py                          # Script de população (320 produtos, 25 fornecedores, ~3000 movimentações)
├── alembic.ini                      # sqlite:///./inventory.db
├── alembic/
│   ├── env.py                       # PRAGMA FK + Base.metadata
│   └── versions/                    # Migrations autogeradas
├── .vscode/settings.json            # Configuração do VSCode
├── .env                             # DATABASE_URL, SECRET_KEY
│
├── src/inventory/                   # Pacote Python (uv init --lib)
│   ├── py.typed                     # PEP 561
│   │
│   ├── domain/                      # 🟢 Camada interna — regras de negócio
│   │   ├── entities/                #   Product, StockItem, StockMovement, Category, Supplier, User
│   │   ├── value_objects/           #   Money, SKU, Email, CNPJ, Phone, Address, Quantity, StockThreshold
│   │   ├── enums/                   #   MovementType, UserRole, UnitOfMeasure
│   │   ├── exceptions/              #   DomainException, InsufficientStockException, etc.
│   │   ├── events/                  #   StockLowEvent, StockMovementRecorded (eventos de domínio)
│   │   └── ports/                   #   ABCs: Repositories, UnitOfWork, Services
│   │
│   ├── application/                 # 🟡 Casos de uso — orquestração
│   │   ├── use_cases/
│   │   │   ├── product/             #   CreateProduct, GetProduct, ListProducts, UpdateProduct, DeleteProduct
│   │   │   ├── stock/               #   AddStock, RemoveStock, GetStockLevel, ListLowStock, GetMovementHistory
│   │   │   ├── category/            #   CreateCategory, ListCategories, GetCategoryTree
│   │   │   └── supplier/            #   CreateSupplier, ListSuppliers, LinkSupplierProduct
│   │   └── dto/                     #   Input/Output DTOs + pagination_dto.py (mongoose-paginate)
│   │
│   └── infrastructure/              # 🔵 Adaptadores — implementações concretas
│       ├── persistence/
│       │   ├── database.py          #   Engine + PRAGMA FK, SessionLocal, Base
│       │   ├── models/              #   Modelos ORM (6 tabelas + associação N:N)
│       │   ├── repositories/        #   Implementações SQLAlchemy dos ports
│       │   └── unit_of_work.py      #   SqlAlchemyUnitOfWork
│       ├── web/
│       │   ├── app.py               #   create_app() factory
│       │   ├── api/                 #   Routers FastAPI (health, product, stock, category, supplier)
│       │   ├── schemas/             #   Pydantic request/response
│       │   ├── middleware/           #   Error handler (domínio → HTTP)
│       │   └── dependencies.py      #   FastAPI Depends (get_db, get_product_repo, etc.)
│       └── config/
│           └── settings.py           #   pydantic-settings (DATABASE_URL, SECRET_KEY, DEBUG)
│
└── tests/
    ├── conftest.py                   # SQLite :memory: compartilhado + TestClient
    ├── unit/
    │   ├── domain/                   # Testes de entidades e value objects (33 testes)
    │   └── application/              # Testes de use cases com mocks
    └── integration/
        └── test_api/                 # Testes HTTP com DB real em memória (7 testes)
```

---

## Arquitetura

### Clean Architecture — camadas concêntricas

```
  ┌──────────────────────────────────────────┐
  │         Infrastructure (FastAPI,         │
  │      SQLAlchemy, Alembic, Config)        │
  │  ┌────────────────────────────────────┐  │
  │  │     Application (Use Cases, DTOs)  │  │
  │  │  ┌──────────────────────────────┐  │  │
  │  │  │   Domain (Entities, VOs,     │  │  │
  │  │  │   Ports, Exceptions, Events) │  │  │
  │  │  └──────────────────────────────┘  │  │
  │  └────────────────────────────────────┘  │
  └──────────────────────────────────────────┘

  Dependências sempre apontam para dentro →
  Domain não conhece nada externo.
  Application conhece apenas Domain.
  Infrastructure conhece Domain + Application.
```

### Hexagonal (Ports & Adapters)

- **Ports** = interfaces no `domain/ports/` — definem O QUE o sistema precisa (ex: `ProductRepository`, `AbstractUnitOfWork`)
- **Adapters** = implementações no `infrastructure/` — definem COMO é feito (ex: `SqlAlchemyProductRepository`, `FastAPI routers`)

### Data Flow — Exemplo: Registrar entrada de estoque

```
POST /api/v1/stock/add
  → StockRouter (extrai + valida com Pydantic)
    → AddStockUseCase.execute(dto)
      → ProductRepository.get_by_id()        [port/abstração]
      → StockRepository.get_by_product()     [port/abstração]
      → StockItem.add_quantity()             [domínio — comportamento na entidade]
      → StockMovement.create_in()            [domínio — factory imutável]
      → StockMovementRepository.add()        [port/abstração]
      → StockRepository.update()             [port/abstração]
      → UnitOfWork.commit()                  [port/abstração]
    ← AddStockOutputDTO
  ← JSON 201
```

---

## Princípios SOLID aplicados

| Princípio | Como é aplicado |
|-----------|----------------|
| **S** — Single Responsibility | Cada use case implementa uma única operação. Cada entidade tem só o comportamento do seu domínio. Cada repositório trata uma única entidade. |
| **O** — Open/Closed | BaseEntity é estendida por herança sem ser modificada. Ports (ABCs) permitem novas implementações (ex: trocar SQLite por Postgres) sem alterar o domínio. |
| **L** — Liskov Substitution | Qualquer implementação concreta de um port pode substituir outra. `SqlAlchemyProductRepository` e `InMemoryProductRepository` são intercambiáveis via `ProductRepository`. |
| **I** — Interface Segregation | Cada port expõe apenas os métodos relevantes: `ProductRepository`, `StockRepository`, `StockMovementRepository` — nunca um `Repository` gigante. |
| **D** — Dependency Inversion | Application depende de abstrações (`domain/ports/`), não de implementações. Use cases recebem repositórios via `__init__` (constructor injection). |

### Verificação automatizada

```bash
# Domain NUNCA importa frameworks externos
grep -r "from sqlalchemy" src/inventory/domain/   # ZERO
grep -r "from fastapi" src/inventory/domain/       # ZERO

# Application NUNCA importa frameworks externos
grep -r "from sqlalchemy" src/inventory/application/  # ZERO
grep -r "from fastapi" src/inventory/application/      # ZERO

# Ports são ABCs
grep -l "class.*ABC" src/inventory/domain/ports/*.py  # 3 arquivos
```

---

## Benefícios desta Arquitetura

### 1. Testabilidade
Domínio e aplicação são testáveis **sem banco de dados, sem HTTP, sem frameworks**. Os 40 testes (33 unitários + 7 integração) executam em < 0.5s. Use cases podem ser testados com mocks injetados.

### 2. Substituibilidade
Trocar o banco de dados (SQLite → Postgres → MongoDB) requer **apenas novos adaptadores** — zero alterações no domínio ou na aplicação. O mesmo vale para substituir FastAPI por outro framework web.

### 3. Evolução Independente
Cada camada evolui por razões diferentes:
- **Domain** muda quando regras de negócio mudam
- **Application** muda quando fluxos de trabalho mudam
- **Infrastructure** muda quando tecnologias externas mudam

### 4. Manutenibilidade
Novos desenvolvedores entendem o sistema rapidamente — a estrutura de pastas **conta a história** do que o sistema faz. As regras de negócio estão concentradas nas entidades, nunca espalhadas entre controllers e SQL.

### 5. Adiamento de Decisões
O domínio é construído primeiro (comportamento puro), sem decidir sobre banco, framework ou protocolo. Essas decisões são empurradas para os adaptadores.

---

## Melhorias Futuras

### Curto prazo (robustez)
| Melhoria | Descrição |
|----------|-----------|
| **Autenticação JWT** | Adicionar `POST /auth/login` e proteger endpoints com `Depends(get_current_user)` |
| **Seeder aprimorado** | Expandir seed.py para 500+ produtos com templates por categoria |
| **Validação de CNPJ real** | Integrar com API da Receita Federal para validação de CNPJ |
| **Logging estruturado** | Substituir `print`/echo do SQLAlchemy por `structlog` ou `loguru` |
| **Rate limiting** | Adicionar `slowapi` para proteção contra abusos |

### Médio prazo (escalabilidade)
| Melhoria | Descrição |
|----------|-----------|
| **PostgreSQL** | Trocar SQLite por Postgres (basta novo adapter + alterar `DATABASE_URL`) |
| **Cache com Redis** | Cache de consultas frequentes (`list_products`, `get_stock_level`) |
| **Filas de eventos** | Publicar `StockLowEvent` e `StockMovementRecorded` para RabbitMQ/Redis Streams |
| **Notificações reais** | Implementar `NotificationService` com envio de email (SendGrid/SES) |
| **Background tasks** | Usar `BackgroundTasks` do FastAPI para operações assíncronas |

### Longo prazo (arquitetura avançada)
| Melhoria | Descrição |
|----------|-----------|
| **Event Sourcing** | Armazenar `StockMovement` como source of truth; reconstruir `StockItem.quantity` do histórico |
| **CQRS** | Separar operações de leitura (queries otimizadas) das de escrita (comandos + eventos) |
| **Outbox Pattern** | Garantir consistência entre banco e mensageria com tabela de outbox |
| **API Versioning** | Versionar endpoints (`/api/v2/...`) para evolução sem quebra |
| **OpenTelemetry** | Tracing distribuído e métricas com OTEL + Prometheus + Grafana |
| **Testes de contrato** | Pact testing entre serviços se o sistema for dividido em microsserviços |
| **Containerização** | Dockerfile multi-stage + docker-compose com Postgres, Redis, e a aplicação |

---

## Diagrama do Banco de Dados

```
users ──────────┐
  │ id (PK)     │ user_id (FK)
  │ name        │
  │ email       │
  │ role        │
  └─────────────┤
                │
categories ─────┤
  │ id (PK)     │
  │ name        │
  │ parent_id (FK → self)
  │             │
products ───────┼────────────────────┐
  │ id (PK)     │ category_id (FK)   │
  │ sku (UQ)    │                    │
  │ name        │                    │ supplier_products
  │ cost_price  │                    │  ├─ supplier_id (FK)
  │ selling_    │                    │  ├─ product_id (FK)
  │   price     │                    │  └─ supplier_sku
  └─────────────┤                    │
                │                    │
stock_items ────┤  stock_movements   │  suppliers ────┘
  │ id (PK)     │  ├─ id (PK)        │   │ id (PK)
  │ product_id  │  │  product_id(FK) │   │ name
  │   (FK, UQ)  │  │  movement_type  │   │ cnpj
  │ quantity    │  │  quantity       │   │ email
  │ min_stock   │  │  reason         │   │ phone
  │ ideal_stock │  │  supplier_id(FK)│
  │ location    │  │  user_id (FK) ──┤
  └─────────────┘  │  created_at     │
                   └─────────────────┘
```

---

## Comandos rápidos

```bash
# Dev
uv run python main.py          # Subir servidor
uv run pytest -v               # Rodar testes
uv run ruff check .            # Lint
uv run mypy src/               # Type check

# Banco
uv run python seed.py                                    # Popular com dados de exemplo
uv run alembic revision --autogenerate -m "descricao"   # Nova migration
uv run alembic upgrade head                              # Aplicar
uv run alembic downgrade -1                              # Reverter última

# Dependências
uv add <pacote>                 # Adicionar dependência
uv add --dev <pacote>           # Adicionar dev dependency
uv sync                         # Sincronizar lock
```
