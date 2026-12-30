from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.setting import DATABASE_URL

# برای دیدن SQL تولیدشده، echo را True کن.
engine = create_async_engine(DATABASE_URL, echo=False)
SessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)
