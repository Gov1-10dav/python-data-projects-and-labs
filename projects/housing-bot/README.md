# Telegram-бот для анализа доступности жилья

Бот собирает данные World Population Review, дополняет их через REST Countries и отправляет графики и результаты статистических тестов. Результат зависит от структуры сайта и доступности внешних API.

В отдельном окружении выполните `python -m pip install pyTelegramBotAPI colorlog requests beautifulsoup4 pandas numpy matplotlib seaborn scipy`. Задайте переменную окружения `BOT_TOKEN` и запустите `python chatbot.py`. Команда боту — `/housing`. Не добавляйте токен и выгрузки в Git.
