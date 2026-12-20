from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text
from config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    connect_args={"check_same_thread": False},
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(
            text("CREATE TABLE IF NOT EXISTS app_migrations (id VARCHAR PRIMARY KEY)")
        )
        migration = await conn.execute(
            text("SELECT id FROM app_migrations WHERE id = 'remove_implicit_premium'")
        )
        if migration.scalar_one_or_none() is None:
            await conn.execute(text("UPDATE users SET is_premium = 0"))
            await conn.execute(
                text("INSERT INTO app_migrations (id) VALUES ('remove_implicit_premium')")
            )
