import psycopg2
from psycopg2 import Error
import json
import os
from pathlib import Path

_local_path = Path(__file__).with_name(".local.json")
_local = json.loads(_local_path.read_text(encoding="utf-8")) if _local_path.is_file() else {}

def main():
    connection = cursor = None
    try:

        if os.environ.get("POSTGRES_DSN"):
            connection = psycopg2.connect(os.environ["POSTGRES_DSN"])
        else:
            connection = psycopg2.connect(**_local)

        cursor = connection.cursor()
        print("Успешное подключение к PostgreSQL!")

        while True:
            print("\nМеню выбора операций (Таблица: Товары):")
            print("1 - Выход")
            print("2 - Вывод данных (Read)")
            print("3 - Добавление данных (Create)")
            print("4 - Изменение данных (Update)")
            print("5 - Удаление данных (Delete)")

            choice = input("Выберите операцию (1-5): ")

            if choice == '1':
                print("Завершение работы программы.")
                break

            elif choice == '2':
                cursor.execute("SELECT * FROM products ORDER BY id ASC;")
                records = cursor.fetchall()

                print("\n--- Список товаров ---")
                for row in records:
                    print(f"ID: {row[0]} | Название: {row[1]} | Закупка: {row[2]} руб | Продажа: {row[3]} руб | Кол-во: {row[4]} шт | Поставщик: {row[5]}")

            elif choice == '3':
                name = input("Введите наименование: ")
                pur_price = int(input("Введите цену закупки (руб): "))
                sal_price = int(input("Введите цену продажи (руб): "))
                qty = int(input("Введите количество (шт): "))
                supplier = input("Введите поставщика: ")

                insert_query = """
                    INSERT INTO products (name, purchase_price, sale_price, quantity, supplier_name)
                    VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(insert_query, (name, pur_price, sal_price, qty, supplier))
                connection.commit()
                print("Товар успешно добавлен!")

            elif choice == '4':
                prod_id = int(input("Введите ID товара для изменения: "))
                new_price = int(input("Введите новую цену продажи (руб): "))

                update_query = "UPDATE products SET sale_price = %s WHERE id = %s"
                cursor.execute(update_query, (new_price, prod_id))
                connection.commit()
                print(f"Цена товара с ID {prod_id} успешно обновлена!")

            elif choice == '5':
                prod_id = int(input("Введите ID товара для удаления: "))
                delete_query = "DELETE FROM products WHERE id = %s"
                cursor.execute(delete_query, (prod_id,))
                connection.commit()
                print(f"Товар с ID {prod_id} успешно удален!")

            else:
                print("Неверный ввод! Пожалуйста, выберите номер от 1 до 5.")

    except (Exception, Error) as error:
        print("Ошибка при работе с PostgreSQL:", error)

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()
            print("Соединение с PostgreSQL закрыто.")

if __name__ == "__main__":
    main()
