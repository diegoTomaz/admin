#!/usr/bin/env python3
"""
Script para criar um superusuário padrão do sistema.
Executa: uv run python create_superuser.py
"""

import asyncio
import sys
from getpass import getpass
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import async_session_maker
from core.models.user import User
from core.security import get_password_hash
from admin.models.permission import Role, Permission, UserRole


async def create_default_permissions():
    """Cria as permissões padrão do sistema."""
    async with async_session_maker() as session:
        # Verifica se já existem permissões
        result = await session.execute(select(Permission))
        if result.scalars().first():
            print("✓ Permissões já existem no sistema")
            return

        # Permissões padrão
        default_permissions = [
            # Admin permissions
            ("Admin Read", "admin.read", "Visualizar painel administrativo", "admin"),
            ("Admin Write", "admin.write", "Modificar configurações administrativas", "admin"),

            # User permissions
            ("Users Read", "users.read", "Visualizar usuários", "users"),
            ("Users Write", "users.write", "Criar e editar usuários", "users"),
            ("Users Delete", "users.delete", "Deletar usuários", "users"),

            # Permission permissions
            ("Permissions Read", "permissions.read", "Visualizar permissões e roles", "permissions"),
            ("Permissions Write", "permissions.write", "Gerenciar permissões e roles", "permissions"),
        ]

        permissions = []
        for name, codename, description, module in default_permissions:
            permission = Permission(
                name=name,
                codename=codename,
                description=description,
                module=module
            )
            permissions.append(permission)
            session.add(permission)

        await session.commit()
        print(f"✓ Criadas {len(permissions)} permissões padrão")


async def create_default_roles():
    """Cria os roles padrão do sistema."""
    async with async_session_maker() as session:
        # Verifica se já existem roles
        result = await session.execute(select(Role))
        if result.scalars().first():
            print("✓ Roles já existem no sistema")
            return

        # Busca todas as permissões
        result = await session.execute(select(Permission))
        all_permissions = result.scalars().all()

        # Cria role de Super Admin com todas as permissões
        super_admin_role = Role(
            name="Super Admin",
            description="Acesso completo ao sistema",
            is_default=False
        )
        super_admin_role.permissions = all_permissions
        session.add(super_admin_role)

        # Cria role de Admin com permissões limitadas
        admin_permissions = [p for p in all_permissions if p.codename in [
            "admin.read", "admin.write", "users.read", "users.write", "permissions.read"
        ]]
        admin_role = Role(
            name="Admin",
            description="Administrador com permissões limitadas",
            is_default=False
        )
        admin_role.permissions = admin_permissions
        session.add(admin_role)

        # Cria role de Editor
        editor_permissions = [p for p in all_permissions if p.codename in [
            "admin.read", "users.read"
        ]]
        editor_role = Role(
            name="Editor",
            description="Editor com acesso de leitura",
            is_default=True
        )
        editor_role.permissions = editor_permissions
        session.add(editor_role)

        await session.commit()
        print("✓ Criados 3 roles padrão: Super Admin, Admin, Editor")


async def create_superuser():
    """Cria um superusuário no sistema."""
    print("=== Criação de Superusuário ===\n")

    # Solicita dados do usuário
    print("Digite os dados do superusuário:")
    email = input("Email: ").strip()
    if not email:
        print("❌ Email é obrigatório")
        return False

    first_name = input("Nome: ").strip()
    last_name = input("Sobrenome: ").strip()

    password = getpass("Senha: ")
    if len(password) < 6:
        print("❌ Senha deve ter pelo menos 6 caracteres")
        return False

    confirm_password = getpass("Confirme a senha: ")
    if password != confirm_password:
        print("❌ Senhas não conferem")
        return False

    async with async_session_maker() as session:
        # Verifica se email já existe
        result = await session.execute(
            select(User).where(User.email == email)
        )
        if result.scalars().first():
            print(f"❌ Usuário com email {email} já existe")
            return False

        # Cria o usuário
        user = User(
            email=email,
            hashed_password=get_password_hash(password),
            first_name=first_name or None,
            last_name=last_name or None,
            is_active=True,
            is_superuser=True,
            is_verified=True
        )
        session.add(user)
        await session.flush()  # Para obter o ID

        # Busca o role Super Admin
        result = await session.execute(
            select(Role).where(Role.name == "Super Admin")
        )
        super_admin_role = result.scalars().first()

        if super_admin_role:
            # Associa o usuário ao role Super Admin
            user_role = UserRole(
                user_id=user.id,
                role_id=super_admin_role.id,
                is_active=True
            )
            session.add(user_role)

        await session.commit()

        print(f"\n✅ Superusuário criado com sucesso!")
        print(f"   Email: {email}")
        print(f"   Nome: {user.full_name}")
        print(f"   Role: Super Admin")
        print(f"\n🚀 Acesse o sistema em: http://localhost:8000/admin")

        return True


async def main():
    """Função principal."""
    try:
        print("🔧 Configurando sistema...\n")

        # Cria permissões e roles padrão
        await create_default_permissions()
        await create_default_roles()

        print("\n" + "="*50)

        # Cria superusuário
        success = await create_superuser()

        if success:
            print("\n✅ Setup concluído com sucesso!")
        else:
            print("\n❌ Falha na criação do superusuário")
            sys.exit(1)

    except Exception as e:
        print(f"\n❌ Erro: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())