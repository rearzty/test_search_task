# Document Search Service

Простой сервис полнотекстового поиска по документам. Метаданные документов хранятся в PostgreSQL, поисковый индекс — в Elasticsearch.

## Стек

- Python 3.12
- FastAPI + Uvicorn
- PostgreSQL 16 + SQLAlchemy (async, asyncpg) + Alembic
- Elasticsearch 9.x (async-клиент)
- Docker / Docker Compose

## Структура проекта

```
app/
  main.py                 точка входа, создание FastAPI-приложения
  config.py                настройки из переменных окружения
  dependencies.py           общие FastAPI-зависимости (сессия БД)
  schemas.py                 pydantic-схемы ответов
  routers/
    documents.py             эндпоинты /documents/search, /documents/{id}
  database/
    base.py                   engine, session factory, Base
    models.py                  ORM-модель Document
    crud.py                     операции над БД + синхронизация с ES
    elasticsearch.py             клиент ES, индексация/поиск/удаление
alembic/                     миграции схемы БД
data/
  posts.csv                    тестовый набор документов
Dockerfile
docker-compose.yml
```

## Структура данных

БД (таблица `documents`):

| поле           | тип                         |
|----------------|------------------------------|
| `id`           | integer, PK, autoincrement   |
| `rubrics`      | JSONB (массив строк)         |
| `text`         | text                         |
| `created_date` | timestamp with timezone      |

Индекс Elasticsearch (`documents`):

| поле   | тип     |
|--------|---------|
| `id`   | keyword |
| `text` | text    |

## Переменные окружения

Все настройки читаются через `pydantic-settings` (см. `app/config.py`). Пример — в `.env.example`:

```
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=
POSTGRES_DB=test_db

ELASTIC_URL=http://localhost:9200
ELASTIC_INDEX=documents
```

`POSTGRES_PASSWORD` обязателен, остальные поля имеют значения по умолчанию. Для локального запуска скопируй `.env.example` в `.env` и подставь пароль.

## Запуск в Docker (рекомендуемый способ)

```bash
docker compose up --build
```

Поднимутся три сервиса:

- `postgres` — PostgreSQL 16
- `elasticsearch` — Elasticsearch 9.x (single-node, без security, для локальной разработки)
- `app` — сам сервис на `http://localhost:8000`; при старте контейнер автоматически прогоняет `alembic upgrade head`

Переменные окружения для `app` уже прописаны в `docker-compose.yml` и указывают на сервисы `postgres`/`elasticsearch` по их именам в docker-сети — отдельный `.env` для докер-запуска не нужен.

Проверить, что сервис поднялся:

```bash
curl http://localhost:8000/documents/search?q=test
```

## Запуск локально (без Docker)

1. Поднять PostgreSQL и Elasticsearch, например через Docker:

```bash
docker run -d --name pg -e POSTGRES_PASSWORD=your_password -e POSTGRES_DB=test_db -p 5432:5432 postgres:16

docker run -d --name es -p 9200:9200 -e "discovery.type=single-node" -e "xpack.security.enabled=false" docker.elastic.co/elasticsearch/elasticsearch:9.0.0
```

2. Создать и активировать виртуальное окружение:

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
```

3. Установить зависимости:

```bash
pip install -r requirements.txt
```

4. Скопировать `.env.example` в `.env` и указать пароль от Postgres.

5. Прогнать миграции:

```bash
alembic upgrade head
```

6. Запустить сервис:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Сервис доступен на `http://localhost:8000`, интерактивная документация — на `http://localhost:8000/docs`.

## API

### `GET /documents/search?q=<текст>`

Ищет документы по тексту в Elasticsearch, возвращает первые 20 совпадений из БД, отсортированные по `created_date` (по убыванию), со всеми полями БД.

```bash
curl "http://localhost:8000/documents/search?q=конкурс"
```

### `DELETE /documents/{id}`

Удаляет документ по `id` из БД и из индекса. `404`, если документа с таким `id` нет.

```bash
curl -X DELETE "http://localhost:8000/documents/42"
```

## OpenAPI-схема

`docs.json` в корне репозитория — статический слепок OpenAPI-схемы сервиса. Актуальную интерактивную версию всегда можно посмотреть на `/docs` при запущенном сервисе.

## Известные ограничения

- Эндпоинта создания документа нет — по условиям задания сервис реализует только поиск и удаление; наполнение БД/индекса тестовыми данными не входит в обязательный функционал.
- Поиск использует стандартный `match`-запрос Elasticsearch без настройки анализаторов/весов — этого достаточно для задачи, но не тюнинговано под продакшн-релевантность.