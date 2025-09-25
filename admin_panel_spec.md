# Painel Administrativo FastAPI

## 📋 Visão Geral
Sistema de painel administrativo construído com FastAPI, totalmente portável e modular, implementado dentro de uma pasta `admin/` no projeto principal.

## 🎯 Objetivos
- Criar um painel administrativo completo e reutilizável
- Implementar autenticação e autorização robustas
- Interface moderna e responsiva
- Arquitetura modular e portável

## 🛠 Stack Tecnológico

### Backend
- **Framework**: FastAPI
- **Autenticação**: fastapi-users (async)
- **Autorização**: fastapi-permissions
- **Template Engine**: Jinja2
- **ORM**: SQLAlchemy 2.0 (Async)
- **Migrations**: Alembic (async)
- **Banco de Dados**: PostgreSQL (asyncpg driver)

### Frontend
- **UI Framework**: Tailwind CSS
- **Interatividade**: Alpine.js
- **AJAX/Dynamic**: HTMX

### Banco de Dados
- **Host**: localhost:5433
- **Database**: painel_admin (banco único para todo o sistema)
- **User**: postgres
- **Password**: postgres00
- **Engine**: PostgreSQL com SQLAlchemy **Async**
- **Driver**: asyncpg
- **Esquema**: Tabelas de todos os módulos no mesmo banco

## 📁 Estrutura do Projeto

```
projeto/
├── core/                           # 🎯 Configurações centrais
│   ├── __init__.py
│   ├── database.py                 # Configuração do banco (CENTRAL)
│   ├── settings.py                 # Settings globais
│   ├── security.py                 # Config de segurança
│   └── models/                     # 📊 Models compartilhados
│       ├── __init__.py
│       ├── base.py                 # Base model
│       └── user.py                 # User models (usado por todos os módulos)
├── migrations/                     # 🗄 Alembic migrations (CENTRAL)
│   ├── versions/
│   ├── env.py
│   ├── script.py.mako
│   └── alembic.ini
├── admin/                          # 🎛 Módulo administrativo
│   ├── __init__.py
│   ├── main.py                     # Router principal do admin
│   ├── models/                     # Models específicos do admin
│   │   ├── __init__.py
│   │   └── permission.py           # Permission models
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py                 # Pydantic schemas
│   │   └── permission.py
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── base.py                 # Base repository
│   │   ├── user.py                 # User repository
│   │   └── permission.py           # Permission repository
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth.py                 # Serviços de autenticação
│   │   ├── user.py                 # Serviços de usuário
│   │   └── permission.py           # Serviços de permissão
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py                 # Rotas de autenticação
│   │   ├── dashboard.py            # Dashboard principal
│   │   ├── users.py                # CRUD de usuários
│   │   └── permissions.py          # Gerenciamento de permissões
│   ├── templates/
│   │   ├── base.html               # Template base do admin
│   │   ├── layouts/
│   │   │   ├── admin.html          # Layout do admin
│   │   │   └── auth.html           # Layout de autenticação
│   │   ├── pages/
│   │   │   ├── dashboard.html      # Dashboard
│   │   │   ├── login.html          # Página de login
│   │   │   ├── users/
│   │   │   │   ├── list.html       # Lista de usuários
│   │   │   │   ├── create.html     # Criar usuário
│   │   │   │   └── edit.html       # Editar usuário
│   │   │   └── permissions/
│   │   │       ├── list.html       # Lista de permissões
│   │   │       └── assign.html     # Atribuir permissões
│   │   └── components/
│   │       ├── navbar.html         # Barra de navegação
│   │       ├── sidebar.html        # Menu lateral
│   │       ├── pagination.html     # Componente de paginação
│   │       └── alerts.html         # Componente de alertas
│   ├── static/
│   │   ├── css/
│   │   │   └── admin.css           # Estilos customizados
│   │   ├── js/
│   │   │   └── admin.js            # Scripts customizados
│   │   └── images/
│   ├── dependencies/
│   │   ├── __init__.py
│   │   ├── auth.py                 # Dependências de autenticação
│   │   └── permissions.py          # Dependências de permissão
│   └── utils/
│       ├── __init__.py
│       └── helpers.py              # Funções auxiliares admin
├── static/                         # 🎨 Assets globais (compartilhados)
│   ├── css/
│   │   └── global.css              # Estilos globais
│   ├── js/
│   │   └── global.js               # Scripts globais
│   └── images/
├── templates/                      # 📄 Templates globais (base system)
│   ├── base.html                   # Template raiz do sistema
│   └── components/
│       └── shared/                 # Componentes reutilizáveis
├── main.py                         # 🚀 App principal
├── pyproject.toml                  # 📦 Dependências e config do projeto (uv)
├── uv.lock                         # 🔒 Lock file do uv
└── .env                           # Environment variables

# 📝 Estrutura preparada para expansão:
# ├── pessoas/                      # (Módulo futuro)
# │   ├── models/pessoa.py
# │   ├── schemas/, repositories/, services/, etc.
# ├── materiais/                    # (Módulo futuro)  
# │   ├── models/material.py
# │   ├── schemas/, repositories/, services/, etc.
```

## 🔐 Autenticação e Autorização

### FastAPI-Users
- Sistema completo de usuários
- Registro, login, recuperação de senha
- Verificação de email
- JWT tokens

### FastAPI-Permissions
- Sistema baseado em permissões
- Roles e grupos de usuários
- Controle granular de acesso
- Decoradores para proteção de rotas

### Estrutura de Permissões
```
Permissões:
├── admin.read          # Visualizar painel
├── admin.write         # Editar configurações
├── users.read          # Visualizar usuários
├── users.write         # Criar/editar usuários
├── users.delete        # Deletar usuários
├── permissions.read    # Visualizar permissões
└── permissions.write   # Gerenciar permissões
```

## 🎨 Interface do Usuário

### Tailwind CSS
- Design system consistente
- Responsividade nativa
- Componentes reutilizáveis
- Dark mode support

### Alpine.js
- Reatividade leve
- Gerenciamento de estado local
- Interações dinâmicas
- Componentes interativos

### HTMX
- Requisições AJAX sem JavaScript
- Atualizações parciais de página
- Navegação dinâmica
- Formulários assíncronos

## 🗄 Banco de Dados

### Configuração
```yaml
Host: localhost
Port: 5433
Database: painel_admin
User: admin_user
Password: [configurável]
```

### Models Principais
**Models compartilhados (`/core/models/`):**
- **User**: Usuários do sistema (usado por todos os módulos) - **Async**
- **Base**: Classe base para todos os models com suporte async

**Models específicos do admin (`/admin/models/`):**
- **Role**: Roles/Grupos  
- **Permission**: Permissões específicas
- **UserRole**: Relacionamento usuário-role
- **RolePermission**: Relacionamento role-permissão

**Características Async:**
- Todos os models herdam de `DeclarativeBase` async
- Operações de banco são `async/await`
- Sessions assíncronas com `AsyncSession`
- Relacionamentos com lazy loading async

**Preparado para expansão:**
- Novos módulos terão seus próprios models em suas pastas
- Relacionamentos com `core.models.User` ficam simples
- Cada módulo é independente mas pode usar models compartilhados

### Migrations
- **Localização**: `/migrations/` (raiz do projeto)
- Alembic para versionamento com **async support**
- Auto-geração de migrations
- Migrations de seed para dados iniciais do admin
- **Configuração async**: env.py configurado para asyncpg
- **Expansível**: Novos módulos adicionam models às migrations existentes

## 🚀 Funcionalidades

### Dashboard
- [ ] Overview do sistema
- [ ] Estatísticas básicas
- [ ] Gráficos de uso (Chart.js via CDN)
- [ ] Atividades recentes

### Gerenciamento de Usuários
- [ ] Listar usuários (paginação)
- [ ] Criar novo usuário
- [ ] Editar usuário existente
- [ ] Desativar/ativar usuário
- [ ] Resetar senha
- [ ] Atribuir roles

### Gerenciamento de Permissões
- [ ] Listar permissões
- [ ] Criar roles
- [ ] Atribuir permissões a roles
- [ ] Visualizar matriz de permissões

### Sistema de Autenticação
- [ ] Login/Logout
- [ ] Recuperação de senha
- [ ] Perfil do usuário
- [ ] Alteração de senha

## 🔧 Configurações

### Environment Variables
```bash
# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres00@localhost:5433/painel_admin
DB_HOST=localhost
DB_PORT=5433
DB_NAME=painel_admin
DB_USER=postgres
DB_PASSWORD=postgres00

# Security
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Admin
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=admin123
```

### Dependencies (pyproject.toml)
```toml
[project]
name = "painel-admin"
version = "0.1.0"
description = "Sistema de painel administrativo modular com FastAPI"
authors = [
    {name = "Seu Nome", email = "seu.email@example.com"}
]
readme = "README.md"
requires-python = ">=3.11"

dependencies = [
    "fastapi==0.104.1",
    "fastapi-users[sqlalchemy]==12.1.2",
    "fastapi-permissions==0.2.7",
    "jinja2==3.1.2",
    "python-multipart==0.0.6",
    "sqlalchemy[asyncio]==2.0.23",
    "alembic==1.13.1",
    "asyncpg==0.29.0",
    "python-jose[cryptography]==3.3.0",
    "passlib[bcrypt]==1.7.4",
    "uvicorn[standard]==0.24.0",
    "aiofiles==23.2.1",
]

[project.optional-dependencies]
dev = [
    "pytest==7.4.3",
    "pytest-asyncio==0.21.1",
    "httpx==0.25.2",
    "black==23.11.0",
    "isort==5.12.0",
    "flake8==6.1.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.uv]
dev-dependencies = [
    "pytest>=7.4.3",
    "pytest-asyncio>=0.21.1", 
    "httpx>=0.25.2",
    "black>=23.11.0",
    "isort>=5.12.0",
    "flake8>=6.1.0",
]

[tool.black]
line-length = 88
target-version = ['py311']

[tool.isort]
profile = "black"
multi_line_output = 3
```

## 📝 Implementação

### Comandos com UV:
```bash
# Inicializar projeto
uv init painel-admin
cd painel-admin

# Instalar dependências
uv sync

# Instalar dependências de desenvolvimento
uv sync --dev

# Executar aplicação
uv run uvicorn main:app --reload --port 8000

# Executar migrations
uv run alembic upgrade head

# Criar nova migration
uv run alembic revision --autogenerate -m "nome_da_migration"

# Executar testes
uv run pytest

# Formatação de código
uv run black .
uv run isort .
```

### Comandos Alembic (Async):
```bash
# Inicializar Alembic (primeira vez) 
uv run alembic init migrations

# Configurar alembic.ini para async
# sqlalchemy.url = postgresql+asyncpg://postgres:postgres00@localhost:5433/painel_admin

# Criar migration inicial
uv run alembic revision --autogenerate -m "Initial migration"

# Aplicar migrations
uv run alembic upgrade head

# Ver histórico
uv run alembic history

# Voltar migration
uv run alembic downgrade -1

# Verificar status atual
uv run alembic current
```

### Configuração Async Important:
```python
# migrations/env.py (configuração async)
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

# Async engine configuration
connectable = create_async_engine(
    config.get_main_option("sqlalchemy.url"),
    poolclass=NullPool,
)

async def run_async_migrations():
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

asyncio.run(run_async_migrations())
```

### Fases de Desenvolvimento
1. **Fase 1**: Setup inicial e configuração do banco
2. **Fase 2**: Models e migrations
3. **Fase 3**: Autenticação básica
4. **Fase 4**: Interface e templates
5. **Fase 5**: CRUD de usuários
6. **Fase 6**: Sistema de permissões
7. **Fase 7**: Dashboard e finalização

### Padrões de Código
- Repository Pattern para acesso aos dados
- Service Layer para lógica de negócio
- Dependency Injection do FastAPI
- Type hints obrigatórios
- Docstrings para classes e métodos

## 🎯 Vantagens desta Arquitetura

### ✅ Modularidade Inteligente
- **Core compartilhado**: Apenas User e configurações essenciais
- **Admin independente**: Todos os recursos dentro da pasta `/admin/`
- **Expansível**: Fácil adição de novos módulos no futuro
- **Isolamento**: Cada módulo futuro terá seus próprios models/schemas/services

### ✅ Centralização Estratégica
- **Banco único**: Todas as tabelas no mesmo banco `painel_admin`
- **Migrations centrais**: Versionamento global do schema
- **Autenticação comum**: Sistema de usuários compartilhado via `core.models.User`
- **Assets globais**: CSS/JS reutilizáveis entre módulos

### ✅ Preparado para Crescimento
- Estrutura de pastas padronizada para novos módulos
- Sistema de permissões extensível
- Templates base reutilizáveis
- Configurações centralizadas mas modulares

### ✅ Desenvolvimento Focado
- **Fase 1**: Implementar apenas o admin completo
- **Fase 2+**: Adicionar módulos seguindo o mesmo padrão
- Cada desenvolvedor pode trabalhar em um módulo específico
- Deploy independente de cada módulo

## 🔗 Como Funciona a Integração Futura

### Exemplo de como um módulo futuro se integrará:
```python
# futuro: pessoas/models/pessoa.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import relationship
from core.models.user import User
from core.models.base import Base

class Pessoa(Base):
    __tablename__ = "pessoas"
    
    id = Column(Integer, primary_key=True)
    nome = Column(String)
    created_by = Column(Integer, ForeignKey("users.id"))
    
    # Relacionamento async com user compartilhado
    creator = relationship("User", back_populates="pessoas_created", lazy="selectin")

# Repository pattern async
class PessoaRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, pessoa_data: dict) -> Pessoa:
        pessoa = Pessoa(**pessoa_data)
        self.session.add(pessoa)
        await self.session.commit()
        await self.session.refresh(pessoa)
        return pessoa
    
    async def get_by_id(self, pessoa_id: int) -> Pessoa | None:
        result = await self.session.get(Pessoa, pessoa_id)
        return result
```

### Fluxo de Trabalho Atual e Futuro:
1. **Agora**: Admin gerencia usuários e permissões
2. **Futuro**: Novos módulos reutilizam autenticação do admin
3. **Integração**: Relacionamentos cross-module via models compartilhados
4. **Permissões**: Sistema extensível para novos recursos

### Portabilidade
- Pasta `admin/` completamente independente
- Configuração isolada
- Templates próprios
- Rotas com prefixo `/admin`

### Reutilização
- Código modular e bem estruturado
- Configurações via environment
- Fácil integração com outros projetos
- Documentação completa

### Performance
- Lazy loading de dados
- Paginação eficiente
- Cache