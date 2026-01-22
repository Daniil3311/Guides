# REST API для справочника Организаций, Зданий и Деятельности

REST API приложение для управления справочником организаций, зданий и видов деятельности, построенное на FastAPI.

## Технологический стек

- **FastAPI** - современный веб-фреймворк для создания API
- **SQLAlchemy** - ORM для работы с базой данных
- **Alembic** - система миграций базы данных
- **Pydantic** - валидация данных
- **PostgreSQL** - реляционная база данных
- **Docker** - контейнеризация приложения

## Структура проекта

```
.
├── app/
│   ├── __init__.py
│   ├── main.py              # Точка входа FastAPI приложения
│   ├── database.py          # Настройка подключения к БД
│   ├── models.py            # SQLAlchemy модели
│   ├── schemas.py           # Pydantic схемы
│   ├── crud.py              # CRUD операции
│   └── api/
│       ├── dependencies.py  # Зависимости (аутентификация)
│       └── endpoints/
│           ├── organizations.py
│           ├── buildings.py
│           └── activities.py
├── alembic/                 # Миграции базы данных
├── scripts/
│   └── init_db.py          # Скрипт для заполнения тестовыми данными
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Модели данных

### Организация (Organization)
- Название
- Несколько номеров телефонов
- Одно здание
- Несколько видов деятельности

### Здание (Building)
- Адрес
- Географические координаты (широта, долгота)

### Деятельность (Activity)
- Название
- Иерархическая структура (до 3 уровней вложенности)
- Родительская деятельность

## API Endpoints

Все запросы требуют заголовок `X-API-Key` с API ключом (по умолчанию: `test-api-key-12345`).

### Организации

- `GET /api/v1/organizations/{organization_id}` - Получить информацию об организации по ID
- `GET /api/v1/organizations?building_id={id}` - Список организаций в конкретном здании
- `GET /api/v1/organizations/by-activity?activity_id={id}` - Список организаций по виду деятельности (включая вложенные)
- `POST /api/v1/organizations/search/radius` - Поиск организаций в радиусе от точки
- `POST /api/v1/organizations/search/rectangle` - Поиск организаций в прямоугольной области
- `GET /api/v1/organizations/search/name?name={name}` - Поиск организаций по названию

### Здания

- `GET /api/v1/buildings` - Список всех зданий

### Деятельности

- `GET /api/v1/activities` - Список всех видов деятельности

## Установка и запуск

### Вариант 1: Использование Docker (рекомендуется)

1. Клонируйте репозиторий или скопируйте файлы проекта

2. Убедитесь, что у вас установлен Docker и Docker Compose

3. Запустите приложение:
```bash
docker-compose up --build
```

Приложение будет доступно по адресу: `http://localhost:8000`

API документация:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Вариант 2: Локальная установка

1. Установите PostgreSQL и создайте базу данных:
```sql
CREATE DATABASE organizations_db;
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Создайте файл `.env` на основе `.env.example`:
```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/organizations_db
API_KEY=test-api-key-12345
```

4. Примените миграции:
```bash
alembic upgrade head
```

5. Заполните базу данных тестовыми данными:
```bash
python scripts/init_db.py
```

6. Запустите сервер:
```bash
uvicorn app.main:app --reload
```

## Использование API

### Примеры запросов

#### Получить список всех зданий:
```bash
curl -X GET "http://localhost:8000/api/v1/buildings" \
  -H "X-API-Key: test-api-key-12345"
```

#### Получить организацию по ID:
```bash
curl -X GET "http://localhost:8000/api/v1/organizations/1" \
  -H "X-API-Key: test-api-key-12345"
```

#### Поиск организаций в здании:
```bash
curl -X GET "http://localhost:8000/api/v1/organizations?building_id=1" \
  -H "X-API-Key: test-api-key-12345"
```

#### Поиск организаций по виду деятельности:
```bash
curl -X GET "http://localhost:8000/api/v1/organizations/by-activity?activity_id=1" \
  -H "X-API-Key: test-api-key-12345"
```

#### Поиск организаций в радиусе:
```bash
curl -X POST "http://localhost:8000/api/v1/organizations/search/radius" \
  -H "X-API-Key: test-api-key-12345" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 55.7558,
    "longitude": 37.6173,
    "radius_km": 5.0
  }'
```

#### Поиск организаций по названию:
```bash
curl -X GET "http://localhost:8000/api/v1/organizations/search/name?name=Рога" \
  -H "X-API-Key: test-api-key-12345"
```

## Тестовые данные

При первом запуске база данных автоматически заполняется тестовыми данными:

- 5 зданий в Москве и Санкт-Петербурге
- 8 видов деятельности с иерархической структурой:
  - Еда
    - Мясная продукция
    - Молочная продукция
  - Автомобили
    - Грузовые
    - Легковые
      - Запчасти
      - Аксессуары
- 7 организаций с различными видами деятельности и телефонами

## Особенности реализации

1. **Иерархия деятельностей**: Поддержка до 3 уровней вложенности. При поиске по виду деятельности возвращаются все организации, связанные с этим видом и всеми его дочерними видами.

2. **Географический поиск**: Реализован поиск организаций в радиусе (используя формулу Haversine) и в прямоугольной области по координатам.

3. **Аутентификация**: Все endpoints защищены статическим API ключом, передаваемым в заголовке `X-API-Key`.

4. **Валидация данных**: Все входные данные валидируются с помощью Pydantic схем.

5. **Документация**: Автоматическая документация API доступна через Swagger UI и ReDoc.

## Переменные окружения

- `DATABASE_URL` - URL подключения к базе данных PostgreSQL
- `API_KEY` - API ключ для аутентификации (по умолчанию: `test-api-key-12345`)

## Разработка

Для разработки рекомендуется использовать виртуальное окружение:

```bash
python -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Лицензия

Этот проект создан в качестве тестового задания.
