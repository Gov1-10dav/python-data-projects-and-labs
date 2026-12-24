import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import logging
import colorlog
import os

from parsing import parse_housing_data
from first2 import get_task2_stats
from grafiki import generate_graph_images
from stats_analysis import get_all_stats
import json
from pathlib import Path

_local_path = Path(__file__).with_name(".local.json")
_local = json.loads(_local_path.read_text(encoding="utf-8")) if _local_path.is_file() else {}

# === НАСТРОЙКА ЛОГИРОВАНИЯ (Пункт 6) ===
# Настраиваем логгер
logger = logging.getLogger('housing_bot')
logger.setLevel(logging.DEBUG) # Ловим абсолютно всё

# 1. Обработчик для записи в файл py_log.log
file_handler = logging.FileHandler('py_log.log', encoding='utf-8')
file_formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s", datefmt='%H:%M:%S')
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)

# 2. Обработчик для вывода в терминал (с цветами!)
console_handler = logging.StreamHandler()
color_formatter = colorlog.ColoredFormatter(
    "%(log_color)s%(asctime)s - %(levelname)s - %(message)s",
    datefmt='%H:%M:%S',
    log_colors={
        'DEBUG': 'cyan',
        'INFO': 'green',
        'WARNING': 'yellow',
        'ERROR': 'red',
        'CRITICAL': 'red,bg_white',
    }
)
console_handler.setFormatter(color_formatter)
logger.addHandler(console_handler)


# === НАСТРОЙКА БОТА ===
# Вставь сюда токен, который выдал @BotFather
BOT_TOKEN = os.environ.get("BOT_TOKEN") or _local["BOT_TOKEN"]
bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.send_message(message.chat.id, "Привет! Я бот-аналитик рынка недвижимости. Введи команду /housing для запуска работы.")

@bot.message_handler(commands=['housing'])
def handle_housing(message):
    chat_id = message.chat.id
    logger.info(f"Пользователь запустил команду /housing")

    # --- ЭТАП 1: Парсинг ---
    bot.send_message(chat_id, "Начинаю парсинг данных с сайта... ⏳")
    logger.debug("Запущен процесс парсинга (Пункт 1)")

    parse_result = parse_housing_data()
    bot.send_message(chat_id, parse_result)

    if "❌" in parse_result:
        logger.error("Произошла ошибка при парсинге данных!")
        return

    logger.info("Парсинг успешно завершен")

    # --- ЭТАП 2: Расчеты ---
    bot.send_message(chat_id, "Выполняю статистические расчеты... 🧮")
    logger.debug("Сбор статистики Pandas (Пункт 2)")

    stats_text = get_task2_stats()
    bot.send_message(chat_id, stats_text, parse_mode="Markdown")

    logger.info("Расчеты отправлены пользователю")

    # --- ЭТАП 3 и 7: Графики и сохранение в PDF ---
    bot.send_message(chat_id, "Строю графики и отправляю их в чат...")
    logger.debug("Отрисовка графиков (Пункт 3)")

    # Получаем список файлов с графиками
    image_files = generate_graph_images()

    if image_files:
        for img_path in image_files:
            if os.path.exists(img_path):
                with open(img_path, 'rb') as photo:
                    # Отправляем именно как фото, чтобы оно сразу отображалось
                    bot.send_photo(chat_id, photo)
        logger.info("Графики успешно отправлены в чат")
    else:
        bot.send_message(chat_id, " Не удалось создать графики.")
        logger.warning("Графики не созданы")

        # --- ЭТАП 4: Статистика из cheack.py ---
    bot.send_message(chat_id, "Провожу статистические тесты (Хи-квадрат, t-test, ANOVA)... 🧪")
    logger.debug("Статистический анализ SciPy (Пункт 4)")

    # Вызываем функцию твоего коллеги
    stats4_text, stats4_images = get_all_stats()

    # Отправляем текстовые выводы
    bot.send_message(chat_id, stats4_text, parse_mode="Markdown")

    # Отправляем 4 графика со статистикой в чат
    if stats4_images:
        for img_path in stats4_images:
            if os.path.exists(img_path):
                with open(img_path, 'rb') as photo:
                    bot.send_photo(chat_id, photo)
        logger.info("Графики со статистическими тестами отправлены")
    else:
        bot.send_message(chat_id, "❌ Не удалось создать графики для статистики.")
        logger.warning("Графики для 4 пункта не созданы")

    # --- ЭТАП 5: Кнопка "Поделиться" ---
    markup = InlineKeyboardMarkup()
    share_button = InlineKeyboardButton(
        text="Поделиться мной",
        switch_inline_query="Хавай"
    )
    markup.add(share_button)

    bot.send_message(
        chat_id,
        "Анализ полностью завершен! Если результаты были полезны, нажми на кнопку ниже, чтобы выбрать, кому меня переслать:",
        reply_markup=markup
    )
    logger.info("Полный цикл команды /housing успешно отработал")

if __name__ == "__main__":
    # Проверка работы всех 5 уровней логирования по заданию:
    logger.debug("Тестовое сообщение уровня DEBUG")
    logger.info("Тестовое сообщение уровня INFO")
    logger.warning("Тестовое сообщение уровня WARNING")
    logger.error("Тестовое сообщение уровня ERROR")
    logger.critical("Тестовое сообщение уровня CRITICAL")

    logger.info("Бот успешно запущен! Жду сообщений в Telegram...")
    bot.infinity_polling()
