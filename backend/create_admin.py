"""Create the initial admin user. Run once: python create_admin.py"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app.database import async_session, init_db
from app.services.auth import create_admin


async def main():
    await init_db()

    username = input("Admin username: ").strip()
    password = input("Admin password: ").strip()

    if not username or not password:
        print("Username and password are required.")
        return

    async with async_session() as db:
        admin = await create_admin(db, username, password)
        print(f"Admin created: id={admin.id} username={admin.username}")


if __name__ == "__main__":
    asyncio.run(main())
