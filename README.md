# PRM_Service

Калькулятор рейсов для маломобильных пассажиров (PRM — Passengers with Reduced Mobility).
Пассажир вводит время вылета, тип рейса и код мобильности (WCHR/WCHS/WCHC/BLND/DEAF/DPNA),
сервис рассчитывает персональный план: когда подать заявку на сопровождение, когда приехать
в аэропорт, когда пройти досмотр и посадку.

Онлайн-регистрация и багаж не учитываются: расчёт построен только вокруг потребностей
маломобильного пассажира.

Работает на Android-телефоне как веб-приложение (PWA): открывается в браузере,
добавляется на главный экран, после первой загрузки оболочка доступна офлайн.

## Структура

```
app/
  calculator.py        логика расчёта (таймлайн, коды мобильности IATA)
  schemas.py           Pydantic-схемы запроса и ответа
  main.py              FastAPI-приложение
  routers/calculator.py  POST /api/v1/calculate
  static/              PWA-интерфейс (index.html, manifest, service worker, иконка)
tests/                 pytest: логика калькулятора и API
```

## Запуск локально

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

- Приложение на телефоне: `http://<IP-компьютера>:8000` (телефон и компьютер в одной Wi-Fi сети)
- Swagger-документация API: `http://localhost:8000/docs`

## Запуск в Docker

```bash
docker build -t prm-service .
docker run -p 8000:8000 prm-service
```

## Установка на Android

1. Откройте адрес сервиса в Chrome на телефоне.
2. Меню → «Добавить на главный экран».
3. Приложение открывается как отдельное окно, без адресной строки.

## API

`POST /api/v1/calculate`

```json
{
  "departure_time": "2025-07-01T12:00:00",
  "trip_type": "domestic",
  "mobility_code": "WCHR"
}
```

Ответ содержит `recommended_arrival` и пошаговый `timeline` с временными точками:
заявка PRM (не позднее 48 ч), открытие регистрации, приезд в аэропорт, досмотр,
посадка, закрытие посадки.

`GET /api/v1/health` — проверка живости сервиса.

## Тесты

```bash
pytest
ruff check app tests
```

## Настройка

Пороговые значения (время до вылета, надбавки по кодам мобильности) заданы
константами в `app/calculator.py` и легко выносятся в конфигурацию.
