from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

DATABASE_URL = "postgresql+asyncpg://notes:notes@localhost:5432/notes"
engine = create_async_engine(DATABASE_URL, echo=True)   
SessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)