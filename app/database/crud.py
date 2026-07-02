from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import Document
from app.database.elasticsearch import search_documents as es_search, delete_document as es_delete


async def search_documents(session: AsyncSession, query: str, limit: int = 20) -> list[Document]:
    ids = await es_search(query, limit)
    if not ids:
        return []
    stmt = (
        select(Document)
        .where(Document.id.in_(ids))
        .order_by(Document.created_date.desc())
        .limit(limit)
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def delete_document(session: AsyncSession, doc_id: int) -> bool:
    doc = await session.get(Document, doc_id)
    if not doc:
        return False
    await session.delete(doc)
    await session.commit()
    await es_delete(doc_id)
    return True
