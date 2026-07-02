from fastapi import APIRouter, HTTPException, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db
from app.schemas import DocumentOut
from app.database.crud import search_documents, delete_document

router = APIRouter()


@router.get("/search", response_model=list[DocumentOut])
async def search(q: str, session: AsyncSession = Depends(get_db)):
    docs = await search_documents(session, q)
    return docs


@router.delete("/{doc_id}")
async def delete(doc_id: int = Path(), session: AsyncSession = Depends(get_db)):
    success = await delete_document(session, doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return None
