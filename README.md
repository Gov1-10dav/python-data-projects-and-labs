# Инженерия данных на Python и SQL

| Проект | Стек | Что можно проверить |
|---|---|---|
| [Удержание клиентов](projects/postgresql-customer-retention/) | PostgreSQL, CTE, LAG | Почему 90 дней без заказов и 91 день дают разные когорты и как считается GMV за 360 дней |
| [Загрузка чеков](projects/clickhouse-etl/) | Python, ClickHouse | Чтение TSV пакетами по 50 000 строк, пропуск пустых и подсчёт ошибок |
| [Аномалии поисковой активности](projects/ots-anomaly-detection/) | pandas, Parquet, Matplotlib | Как два порога влияют на OTS и почему число групп отличается от числа пар «респондент — день» |
| [Рейтинг продаж](projects/mongodb-sales-analysis/) | MongoDB, PyMongo | Проверка JSON, повторная загрузка по ID и соединение коллекций через `$lookup` |
| [Геоанализ](projects/geospatial-analysis/) | H3, GeoPandas, Folium | Агрегация дневных Parquet по ячейкам и разложение временного ряда |
| [Каталог товаров](projects/postgresql-crud/) | PostgreSQL, psycopg2 | Создание таблицы, параметризованные операции и проверка пользовательского ввода |

**Курсовой проект** — [доступность прокатных самокатов в Москве](https://github.com/Gov1-10dav/moscow-sim-availability). Передача модельных снимков через Kafka, обработка в PySpark, хранение в Parquet и два дашборда в Superset.

## Как начать

Откройте каталог проекта из таблицы. В нём есть README с примером и пошаговой проверкой. Для Python использовалась версия 3.12. Создайте отдельное окружение `python -m venv .venv`, активируйте его и установите зависимости выбранного проекта. Шаблоны `.env.example` служат справкой. Скрипты читают переменные окружения, файлы шаблонов не загружаются автоматически.

## Автоматические проверки

[GitHub Actions](https://github.com/Gov1-10dav/python-data-projects-and-labs/actions/workflows/tests.yml) запускает [тесты](.github/workflows/tests.yml) при каждом push и pull request. Для проверки GMV поднимается временный PostgreSQL. Загрузчик ClickHouse тестируется с подменой клиента, а MongoDB — с mongomock. Тесты не используют рабочие базы и личные данные.

## Учебные проекты

- [Справочник контрагентов](projects/counterparty-manager/) — ООП, паттерны проектирования, JSON и модульные тесты.
- [Каталог аптек](projects/pharmacy-catalog/) и [Telegram-бот о доступности жилья](projects/housing-bot/).
- [Лабораторные работы и командный проект InnovaTransport](labs/) — статистика, регрессия и видеоаналитика. В разделе указан мой вклад.

## Практика

[Основы ООП](practice/oop-basics/) · [Подготовка к экзамену](practice/python-exam/) · [Matplotlib](practice/matplotlib/) · [unittest](practice/unit-testing/)
