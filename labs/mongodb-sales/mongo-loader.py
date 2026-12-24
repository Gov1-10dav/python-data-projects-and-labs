import os
import json
from pymongo import MongoClient

def main():
    client = MongoClient(os.environ["MONGODB_URI"])
    db = client[os.environ["MONGODB_DATABASE"]]

    print("\n=== Загрузка данных ===")
    data_file_path = input("Введите имя файла с данными: ").strip()

    if not os.path.exists(data_file_path):
        print("❌ Ошибка: Файл данных не найден!")
        return

  
    file_name = os.path.basename(data_file_path)
    collection_name = file_name.replace(".json", "")

    try:
        with open(data_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Ошибка при чтении файла данных: {e}")
        return

    collection = db[collection_name]
    collection.drop()

    if isinstance(data, list) and len(data) > 0:
        collection.insert_many(data)
        print(f"В коллекцию '{collection_name}' загружено {len(data)} документов.")
    elif isinstance(data, dict):
        collection.insert_one(data)
        print(f"В коллекцию '{collection_name}' загружен 1 документ.")
    else:
        print("Файл данных пуст или имеет неверный формат.")
        return

    print("\n=== Выполнение конвейера агрегации ===")
    agg_file_path = input("Введите имя файла конвейера или Enter для пропуска: ").strip()

    if not agg_file_path:
        print("Агрегация пропущена. Завершение программы.")
        return

    if not os.path.exists(agg_file_path):
        print("Файл агрегации не найден!")
        return

    try:
        with open(agg_file_path, 'r', encoding='utf-8') as f:
            pipeline = json.load(f)
    except Exception as e:
        print(f"Ошибка при чтении файла агрегации: {e}")
        return

    print(f"\n Применяем конвейер к коллекции '{collection_name}'...")
    try:
        result = list(collection.aggregate(pipeline))
        print("\n--- РЕЗУЛЬТАТ АГРЕГАЦИИ ---")
        print(json.dumps(result, ensure_ascii=False, indent=4))
    except Exception as e:
        print(f"Ошибка при выполнении агрегации: {e}")

if __name__ == "__main__":
    main()