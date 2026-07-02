from typing import List
from elasticsearch import AsyncElasticsearch, NotFoundError
from app.config import settings

es_client: AsyncElasticsearch | None = None


async def init_elasticsearch():
    global es_client
    es_client = AsyncElasticsearch(settings.ELASTIC_URL)
    await es_client.info()


async def close_elasticsearch():
    global es_client
    if es_client:
        await es_client.close()
        es_client = None


async def index_document(doc_id: int, text: str):
    await es_client.index(index=settings.ELASTIC_INDEX, id=doc_id, document={"id": doc_id, "text": text})


async def delete_document(doc_id: int):
    try:
        await es_client.delete(index=settings.ELASTIC_INDEX, id=doc_id)
        return True
    except NotFoundError:
        return False


async def search_documents(query: str, size: int = 20) -> List[int]:
    result = await es_client.search(
        index=settings.ELASTIC_INDEX,
        body={
            "query": {
                "match": {
                    "text": query
                }
            },
            "_source": ["id"],
            "size": size
        }
    )
    hits = result["hits"]["hits"]
    return [hit["_source"]["id"] for hit in hits]
