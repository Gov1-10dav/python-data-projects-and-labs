# Лабораторные работы и командный проект

- [Удовлетворённость сотрудников](hr-regression/cmllike.ipynb) — сравнение трёх моделей регрессии по RMSE и поиск выбросов с Isolation Forest. Нужны pandas, NumPy, scikit-learn и локальный файл `WA_Fn-UseC_-HR-Employee-Attrition.csv`.
- [Статистика нападений акул](shark-attacks/pandasZ.ipynb) — подготовка данных, визуализация и проверка гипотез. Нужны pandas, NumPy, Matplotlib, SciPy, Seaborn, Plotly и локальный файл `global_shark_attacks.csv`.

Для этих двух работ откройте ноутбук в его каталоге, положите рядом исходный CSV и запустите ячейки последовательно. Данные не входят в репозиторий.

## InnovaTransport

[Командный репозиторий](https://github.com/ne5ermind/traffic-analysis) · [Снимок исходников](innova-transport/) · [Инструкции](innova-transport/README.md)

Приложение команды анализирует потоки транспорта и пешеходов по видео. Для локального запуска из `labs/innova-transport` подготовьте веса командой `python scripts/fetch_weights.py --model yolo11s.pt`, затем выполните `docker compose up --build -d`. Видео, модели и база SQLite не входят в снимок. Вложенная конфигурация GitHub Actions принадлежит исходному проекту и здесь автоматически не запускается.

### Мой вклад

В [PR № 69](https://github.com/ne5ermind/traffic-analysis/pull/69) я [перенёс состояние интерфейса в Redux Toolkit](https://github.com/ne5ermind/traffic-analysis/commit/e18beac5d6131bc7a63e2b2ee285ffc2985d0ca6) и [перенёс синхронизацию в listener middleware](https://github.com/ne5ermind/traffic-analysis/commit/bac2a328188cd31cc89331db935875d446457249). При смене видео или интервала устаревшие запросы отменяются. Поведение проверяется [тестами интерфейса](innova-transport/tests/workspace-middleware.test.mjs).
