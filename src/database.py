from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession,create_async_engine,async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

engine=create_async_engine("sqlite+aiosqlite:///mydb.db", echo=True)
new_async_session = sessionmaker(engine,expire_on_commit=False)

async def get_session():
    async with new_async_session() as session:
        yield session

class Base(DeclarativeBase):
    pass