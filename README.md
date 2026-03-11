# Платёжный шлюз (с интеграцией провайдера)

- принимает платёжные заявки (выплаты) от мерчантов
- проверяет доступный баланс мерчанта перед созданием заявки
- при создании заявки отправляет запрос на обработку внешнему провайдеру
- принимает и обрабатывает вебхуки (уведомления) от провайдера об изменении статуса заявки
- обновляет статус заявки и списывает средства с баланса мерчанта только при успешном статусе от провайдера


### Стек:
- Python 3.12
- FastAPI (асинхронный)
- SQLAlchemy 2.0 + Alembic
- PostgreSQL
- Redis
- Docker + docker-compose
- pytest


### Установка и запуск
- git clone https://github.com/SheenShaman/payment_gateway
- cd payment_gateway
- python -m venv .venv
- source .venv/bin/activate
- pip install poetry
- poetry install
- uvicorn app.main:app
- http://127.0.0.1:8000/docs

### Запуск docker-compose
`docker compose up --build`

### Запуск тестов
`pytest -v`