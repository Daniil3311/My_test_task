## Backend Developer Test Task – Payout Service

Небольшой REST‑сервис для управления заявками на выплату средств.  
Стек: **Python 3.10+**, **Django 4.2+**, **DRF**, **Celery + Redis**, **PostgreSQL**.

### Основные возможности
- **Создание заявки на выплату** через REST API.
- **Асинхронная обработка заявки** с помощью Celery.
- **Просмотр списка и деталей заявок** (c текущим статусом).

### Локальный запуск (без Docker)
1. **Установить зависимости**
   ```bash
   pip install -r requirements.txt
   ```

2. **Настроить переменные окружения** (можно использовать `.env`, пример ниже):
   ```bash
   copy .env.example .env  # Windows PowerShell
   ```

3. **Применить миграции**
   ```bash
   python manage.py migrate
   ```

4. **Запустить Django‑сервер**
   ```bash
   python manage.py runserver
   ```

5. **Запустить Celery‑воркер** (в отдельном окне терминала)
   ```bash
   celery -A payouts_service worker -l info
   ```

### Переменные окружения
Сервис по умолчанию настроен на PostgreSQL и Redis через переменные окружения:

- **База данных**
  - `DB_NAME` – имя БД
  - `DB_USER` – пользователь
  - `DB_PASSWORD` – пароль
  - `DB_HOST` – хост (например, `localhost`)
  - `DB_PORT` – порт (обычно `5432`)

- **Celery / Redis**
  - `CELERY_BROKER_URL` – брокер задач  
    пример: `redis://localhost:6379/0`
  - `CELERY_RESULT_BACKEND` – хранилище результатов  
    пример: `redis://localhost:6379/1`

Если переменные окружения не заданы, настройки по умолчанию описаны в `payouts_service/settings.py`.

### Запуск в Docker / docker-compose

1. **Создать `.env` в корне проекта** (можно взять значения из раздела выше):
   - `DB_NAME`, `DB_USER`, `DB_PASSWORD` – будут использованы и Django, и Postgres-контейнером.
   - `CELERY_BROKER_URL` и `CELERY_RESULT_BACKEND` можно не указывать: в `docker-compose.yml` по умолчанию используется `redis://redis:6379/0` и `redis://redis:6379/1`.

2. **Запустить стек сервисов** (поднимутся контейнеры `web` (Django), `worker` (Celery), `db` (Postgres), `redis`):
   ```bash
   docker compose up --build
   ```

3. **Доступ к сервису**:
   - API: `http://localhost:8000/api/payouts/`
   - Admin (при создании суперпользователя): `http://localhost:8000/admin/`

4. **Типичный сценарий**:
   - Отправить POST на `http://localhost:8000/api/payouts/` с телом:
     ```json
     {
       "recipient": "user@example.com",
       "amount": "100.50"
     }
     ```
     - Через несколько секунд Celery‑воркер обновит статус заявки (`processing` → `completed` / `failed`).

### API (черновой контракт)
- **POST** `/api/payouts/` – создать заявку
- **GET** `/api/payouts/` – список всех заявок
- **GET** `/api/payouts/{id}/` – детали конкретной заявки

После создания заявки запускается Celery‑задача, которая асинхронно изменяет её статус
(`pending` → `processing` → `completed` / `failed`).

### Формат данных

- **Модель заявки (`PayoutRequest`)**:
  - `id` – внутренний числовой идентификатор.
  - `external_id` – публичный UUID, который можно использовать во внешних системах.
  - `recipient` – e‑mail получателя (или другой идентификатор получателя).
  - `amount` – сумма выплаты (Decimal, 2 знака после запятой).
  - `status` – один из: `pending`, `processing`, `completed`, `failed`.
  - `error_message` – текст ошибки при неуспешной выплате.
  - `created_at` / `updated_at` – временные метки создания/обновления.

### Примеры запросов (curl)

- **Создать заявку**:
  ```bash
  curl -X POST "http://localhost:8000/api/payouts/" \
       -H "Content-Type: application/json" \
       -d '{
         "recipient": "user@example.com",
         "amount": "100.50"
       }'
  ```

- **Получить список заявок**:
  ```bash
  curl "http://localhost:8000/api/payouts/"
  ```

- **Получить конкретную заявку**:
  ```bash
  curl "http://localhost:8000/api/payouts/1/"
  ```
