import os
import csv
import time
from datetime import datetime  # 👈 Добавили встроенный модуль для работы с датами
import clickhouse_connect


# === НАСТРОЙКИ ПОДКЛЮЧЕНИЯ И ИНФРАСТРУКТУРЫ ===
CH_HOST = os.environ["CH_HOST"]
CH_PORT = int(os.environ["CH_PORT"])
CH_USER = os.environ["CH_USER"]
CH_PASSWORD = os.environ["CH_PASSWORD"]
CH_DATABASE = os.environ["CH_DATABASE"]

EXTRACT_DIR = 'extracted_cheese_data'

# === НАСТРОЙКИ ОГРАНИЧЕНИЯ ДАННЫХ ===
BATCH_SIZE = 50_000           # Оптимальный размер пачки для стабильной отправки
MAX_ROWS_TO_LOAD = 1_000_000  # Загружаем первый миллион строк

def log_step(message):
    print("\n" + "="*60)
    print(f"[{time.strftime('%H:%M:%S')}] ⏳ {message}")
    print("="*60)

def main():
    script_start = time.time()
    
    # Шаг 1: Поиск распакованного файла
    log_step("ШАГ 1: ПОИСК РАСПАКОВАННОГО ФАЙЛА НА ДИСКЕ")
    tsv_path = None
    
    for root, dirs, files in os.walk(EXTRACT_DIR):
        for file in files:
            if file.lower().endswith(('.tsv', '.csv', '.txt')):
                tsv_path = os.path.join(root, file)
                break
        if tsv_path:
            break

    if not tsv_path:
        print(f"❌ Файлы не найдены в папке '{EXTRACT_DIR}'!")
        return
        
    print(f"🎯 Нашли целевой файл: {tsv_path}")
    
    # Шаг 2: Чтение данных и импорт
    log_step(f"ШАГ 2: ПОТОКОВАЯ ЗАГРУЗКА В CLICKHOUSE (ЛИМИТ: {MAX_ROWS_TO_LOAD} СТРОК)")
    print("🔌 Устанавливаем защищенное соединение с Yandex Cloud...")
    
    client = clickhouse_connect.get_client(
        host=CH_HOST,
        port=CH_PORT,
        username=CH_USER,
        password=CH_PASSWORD,
        database=CH_DATABASE,
        secure=True,
        verify=True
    )
    print("✅ Соединение успешно установлено.")
    
    with open(tsv_path, mode='r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter='\t') 
        header = next(reader) # Пропускаем заголовок файла
        
        print("\n🚀 Запускаем цикл импорта...")
        batch = []
        total_inserted = 0
        load_start_time = time.time()
        
        for row in reader:
            if not row or total_inserted >= MAX_ROWS_TO_LOAD:
                break
                
            try:
                # Превращаем текстовую дату '2025-11-16 21:24:42.000' в объект datetime
                parsed_date = datetime.fromisoformat(row[2])
                
                # Строгий маппинг колонок под структуру нашей таблицы [cite: 21-29]
                processed_row = [
                    str(row[0]),                           # customer_id (user_id)
                    parsed_date,                           # date_time (date_actual) -> Теперь передаем объект даты!
                    str(row[3]),                           # name (title)
                    float(row[4].replace(',', '.')),       # amount (sum)
                    float(row[5].replace(',', '.')),       # quantity
                    str(row[1]),                           # synthetic_user_id (id)
                    1 if row[6].lower() == 'true' else 0,  # is_marketplace (is_mm)
                    str(row[7])                            # receipt_id (check_id)
                ]
                batch.append(processed_row)
            except (ValueError, IndexError):
                # Пропускаем только поврежденные строки
                continue
                
            if len(batch) >= BATCH_SIZE:
                client.insert('staging_receipts', batch)
                total_inserted += len(batch)
                
                progress_percent = int(total_inserted * 100 / MAX_ROWS_TO_LOAD)
                print(f"   [ИНФО] Отправлен пакет из {len(batch)} строк. "
                      f"Всего в базе: {total_inserted}/{MAX_ROWS_TO_LOAD} ({progress_percent}%)")
                batch = []
                
        # Дозаливаем остаток пакета, если он есть
        if batch and total_inserted < MAX_ROWS_TO_LOAD:
            client.insert('staging_receipts', batch)
            total_inserted += len(batch)
            print(f"   [ИНФО] Отправлен финальный пакет. Всего в базе: {total_inserted}")
            
        load_duration = time.time() - load_start_time
        print(f"\n|__ 🎉 Импорт успешно завершен! {total_inserted} строк загружено за {load_duration:.1f} сек.")
        print(f"    Скорость: {int(total_inserted / load_duration)} строк/сек.")

    total_duration = time.time() - script_start
    log_step(f"ОБЩЕЕ ВРЕМЯ ВЫПОЛНЕНИЯ СКРИПТА: {total_duration:.2f} СЕК.")

if __name__ == '__main__':
    main()