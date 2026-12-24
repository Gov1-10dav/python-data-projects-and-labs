# Проекты и лабораторные работы на Python

В репозитории собраны четыре проекта, пять лабораторных работ и три подборки упражнений. Для запуска переходите в каталог выбранной работы. Скрипты читают параметры подключения из переменных окружения или из файла `.local.json` рядом со скриптом. Файлы настроек исключены из Git. В ноутбуках сохранены код и пояснения, результаты выполнения очищены.

## Проекты

| Проект | Что делает | Как запустить |
| --- | --- | --- |
| [Аномалии OTS](polusem) | Считает дневные значения по брендам и категориям, находит выбросы и сравнивает показатели до и после очистки. | Установить зависимости из `requirements.txt`, поместить Parquet в `data_train/` и выполнить `python solution_Alferov_KA_SHAD-111.py`. Таблицы и графики появятся в `output/`. |
| [Анализ геоданных](geoproject) | Группирует наблюдения по устройствам и ячейкам H3, строит карту и анализирует временной ряд. | Открыть `geopython.ipynb` в Jupyter. Нужны дневные файлы `2025-02/geo_*.parquet` с полями `Latitude`, `Longitude`, `DeviceID`, `LocalTime`. Использовать синтетические данные. Последняя ячейка отправляет границы зон во внешний сервис OpenStreetMap. |
| [Бот для анализа доступности жилья](parser) | Собирает показатели по странам и строит четыре графика. Выполняет t-тест, проверку χ², ANOVA и расчёт корреляции. | Установить `pyTelegramBotAPI colorlog requests beautifulsoup4 pandas numpy matplotlib seaborn scipy`. Задать `BOT_TOKEN`, запустить `python chatbot.py` и отправить боту команду `/housing`. Парсинг зависит от структуры сайта World Population Review. |
| [Каталог аптек](django) | Учитывает лекарства и остатки в аптеках. Содержит модели, миграции, формы и шаблоны Django. | Для локальной разработки установить Django 6, задать `DJANGO_SECRET_KEY`. Выполнить по очереди `python manage.py migrate`, `python manage.py createsuperuser` и `python manage.py runserver`. |

Для анализа OTS обязательны поля `SubjectID`, `researchdate`, `CategoryNameDelivery` и `Brand`. При наличии `Weight` скрипт учитывает веса. Наблюдение помечается, если показатель превышает и 99-й перцентиль для пары «категория — бренд», и 95-й перцентиль по всей выборке.

Для геоанализа понадобятся pandas, NumPy, PyArrow, H3, GeoPandas, Shapely, Folium, mapclassify, Matplotlib, statsmodels и OSMnx. Поле времени должно иметь тип datetime.

## Лабораторные работы

### [Загрузка чеков в ClickHouse](clichouse)

Скрипт `etl_process.py` читает TSV с заголовком из `extracted_cheese_data/` и записывает до 1 000 000 строк пакетами по 50 000. Нужны пакет `clickhouse-connect`, доверенный сертификат сервера и переменные `CH_HOST`, `CH_PORT`, `CH_USER`, `CH_PASSWORD`, `CH_DATABASE`.

В таблице `staging_receipts` ожидаются столбцы в порядке `customer_id, date_time, name, amount, quantity, synthetic_user_id, is_marketplace, receipt_id`. Порядок исходных полей TSV указан в коде преобразования.

### [Загрузка JSON и рейтинг продаж в MongoDB](mongodb)

**Использовать отдельную учебную базу. Загрузчик удаляет прежнюю коллекцию с именем входного файла перед импортом.**

Установить `pymongo` и задать `MONGODB_URI` и `MONGODB_DATABASE`. Запустить `python mongo-loader.py` для `products.json`, пропустив агрегацию. При следующем запуске выбрать `operations.json` и конвейер `pipeline_rating.json`. Он объединяет продажи со справочником и сортирует товары по числу проданных единиц.

### [Консольный каталог в PostgreSQL](PostgresSql-Practic)

Установить `psycopg2-binary`, задать строку подключения `POSTGRES_DSN` и запустить `python app.py`. Нужна учебная таблица `products` с полями `id, name, purchase_price, sale_price, quantity, supplier_name` и автогенерацией идентификатора. Меню позволяет просматривать, добавлять и удалять товары, а также менять цену.

### Анализ данных в Jupyter

- [Удовлетворённость сотрудников](CML) — сравнение трёх моделей регрессии по RMSE и поиск выбросов с Isolation Forest. Нужны pandas, NumPy, scikit-learn и файл `WA_Fn-UseC_-HR-Employee-Attrition.csv`.
- [Статистика нападений акул](practic_work_2) — подготовка данных, визуализация и проверка гипотез. Нужны pandas, NumPy, Matplotlib, SciPy, Seaborn, Plotly и файл `global_shark_attacks.csv`.

## Практика

- [Конспект и упражнения по Python](exam%20preparation)
- [Построение графиков в Matplotlib](practic_franework)
- [Пример модульного теста на unittest](unittest)

## Данные и конфигурация

Крупные и персональные наборы данных, локальные базы, журналы и готовые отчёты не входят в репозиторий. Примеры JSON с данными MongoDB остаются локальными. В репозитории хранится только описание конвейера. Не сохраняйте токены и пароли в исходниках. Перед коммитом ноутбуков очищайте выводы ячеек.

