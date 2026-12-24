"""An interactive product catalog. Prices are whole rubles."""
import os
import psycopg2


def number(label, minimum=0):
    value = int(input(label))
    if not minimum <= value <= 2147483647:
        raise ValueError("Число вне допустимого диапазона")
    return value


def text(label):
    value = input(label).strip()
    if not value:
        raise ValueError("Пустая строка")
    return value


def execute(cursor, choice):
    if choice == "2":
        cursor.execute("SELECT id, name, purchase_price, sale_price, quantity, supplier_name "
                       "FROM products ORDER BY id")
        for key, name, cost, price, qty, supplier in cursor:
            print(f"{key} | {name} | закупка {cost} руб | продажа {price} руб | {qty} шт | {supplier}")
    elif choice == "3":
        values = (text("Название: "), number("Цена закупки: "), number("Цена продажи: "),
                  number("Количество: "), text("Поставщик: "))
        cursor.execute("INSERT INTO products "
                       "(name, purchase_price, sale_price, quantity, supplier_name) "
                       "VALUES (%s, %s, %s, %s, %s) RETURNING id", values)
        print("Новый ID", cursor.fetchone()[0])
    elif choice in ("4", "5"):
        key = number("ID: ", 1)
        if choice == "4":
            cursor.execute("UPDATE products SET sale_price = %s WHERE id = %s",
                           (number("Новая цена: "), key))
        else:
            cursor.execute("DELETE FROM products WHERE id = %s", (key,))
        print("Изменено строк", cursor.rowcount)
    else:
        print("Выберите пункт от 1 до 5")


def main():
    if not os.getenv("POSTGRES_DSN"):
        raise SystemExit("Задайте POSTGRES_DSN для учебной базы")
    try:
        conn = psycopg2.connect(os.environ["POSTGRES_DSN"], connect_timeout=5)
    except psycopg2.Error:
        raise SystemExit("Не удалось подключиться к PostgreSQL") from None
    try:
        while True:
            try:
                choice = input("1 Выход / 2 Список / 3 Добавить / 4 Изменить цену / 5 Удалить > ").strip()
                if choice == "1":
                    return
                with conn, conn.cursor() as cursor:
                    execute(cursor, choice)
            except ValueError:
                print("Ошибка ввода. Нужны непустые названия, целые числа от 0 и ID от 1.")
            except psycopg2.Error as exc:
                print("Операция отменена. Код PostgreSQL", exc.pgcode)
                if conn.closed:
                    return
    except (EOFError, KeyboardInterrupt):
        return
    finally:
        conn.close()


if __name__ == "__main__":
    main()
