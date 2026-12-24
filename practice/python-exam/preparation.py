# class Wallet:
#     def __init__(self, balance):
#         self.balance = balance
#     def __str__(self):
#         return f"Баланс: {self.balance}"
#     def __add__(self, other):
#         return Wallet(self.balance + other.balance)
    
# wallet1 = Wallet(100)
# wallet2 = Wallet(50)
# wallet3 = wallet1 + wallet2
# print(wallet1)
# print(wallet2)
# print(wallet3)

# class Book:
#     def __init__(self, pages):
#         self.pages = pages
#     def __str__(self):
#         return f"В книге {self.pages} страниц"
#     def __eq__(self, other):
#         return self.pages == other.pages
# book1 = Book(12)
# book2 = Book(12)
# print(book1, book2)

# class Player: 
#     def __init__(self, level):
#         self.level = level
#     def __gt__(self, other):
#         return self.level > other.level
    
# player1 = Player(10)
# player2 = Player(5)
# print(player1 > player2)

# class Team:
#     def __init__(self, members):
#         self.members = members
#     def __len__(self):
#         return len(self.members)
    
# my_team = Team(['fda','fdaf','uhrquh','fkjdaj'])
# print(len(my_team))

# Принципы ООП "Наследование"
# class Animal:
#     def sleep(self):
#         print('Zzzzz...')
# class Dog(Animal):
#     def bark(self):
#         print('Rawg!')
# my_dog = Dog()
# my_dog.sleep()
# my_dog.bark()

# class Employee: 
#     def __init__(self, name):
#         self.name = name
#     def work(self):
#         print('Employee is worked')
# class Programmer(Employee):
#     def write_code(self):
#         print('Write code on PHYTON')
# emp = Programmer('Kirill')
# emp.work()
# emp.write_code()

# Принципы ООП "Инкапсуляция"
# class Cat:
#     def __init__(self, age):
#         self._age = age
#     @property
#     def age(self):
#         return self._age
#     @age.setter
#     def age(self, new_age):
#         if new_age >= self._age:
#             self._age = new_age
#         else:
#             print('Ошибка: Возраст кошки не может уменьшиться')

# class BankAccount:
#     def __init__(self, balance):
#         self._balance = balance
#     @property
#     def balance(self):
#         return self._balance
#     @balance.setter
#     def balance(self, new_balance):
#         # 1. Проверяем НОВОЕ значение (new_balance), а не текущее
#         if new_balance >= 0:
#             # 2. Сохраняем напрямую в защищенный атрибут _balance
#             self._balance = new_balance
#         else:
#             print('Баланс не может быть меньше нуля.')
# mybalanc = BankAccount(100)
# print(mybalanc.balance)
# mybalanc.balance = 10
# print(mybalanc.balance)
# mybalanc.balance = -20
# print(mybalanc.balance)

# Принципы ООП "Полиморфизм"

# class Sqare:
#     def __init__(self, side):
#         self.side = side
#     def area(self):
#        return self.side ** 2

# class Cicle:
#     def __init__(self, radius):
#         self.radius = radius
#     def area(self):
#        return 3.14 * self.radius ** 2
# shapes = [Sqare(5), Cicle(3)]
# for i in shapes:
#     print(i.area())   

# Принципы ООП "Абстракция"
# from abc import ABC, abstractmethod
# class Vehicle(ABC):
#     def __init__(self, brand):
#         self.brand = brand
#     @abstractmethod    
#     def move(self):
#         pass
# class Car(Vehicle):
#     def move(self):
#         return print(f"Машина {self.brand} едет")
    
# my_car = Car('Toyota')
# my_car.move()

# Декораторы
# def my_decorator(func):
#     def wrapper():
#         print('do')
#         func()
#         print('posle')
#     return wrapper

# @my_decorator
# def say_hellooo():
#     print('hello')
# say_hellooo()
# import time
# def time_it(func):
#     def wrapper():
#         start = time.time()
#         func()
#         end = time.time() - start
#         print(end)
#     return wrapper

# @time_it
# def say_hello():
#     print('hellooooooo')

# say_hello()

# class Student:
#     total_students = 0  # Переменная класса

#     def __init__(self, name):
#         self.name = name
#         Student.total_students += 1

#     @classmethod
#     def get_total_students(cls):
#         # Имеет доступ к cls.total_students, но не к self.name
#         return f"Всего студентов: {cls.total_students}" 

#     @staticmethod
#     def is_adult(age):
#         # Не имеет доступа ни к cls, ни к self. Просто выполняет проверку.
#         return age >= 18 

# # Использование
# student1 = Student('Валера')
# student2 = Student('Бабиджон')
# print(Student.get_total_students())  # Выведет: Всего студентов: 0
# print(Student.is_adult(20))          # Выведет: True

# Итераторы и генираторы
# def simple_generator():
#     print("Начинаем!")
#     yield 1
#     print("Продолжаем...")
#     yield 2

# gen = simple_generator()
# print(next(gen)) # Напечатает "Начинаем!" и выдаст 1
# print(next(gen)) # Напечатает "Продолжаем..." и выдаст 2

# def count_up_to(n):
#     for i in range(1, n+1):
#         print(f"Подготавливаем {i}...")
#         yield i
#         print(f"Только что выдали {i}!")
# gen = count_up_to(3)
# print(next(gen))
# print(next(gen))
# print(next(gen))


# class Book:
#     def __init__(self, title, pages):
#         self.title = title
#         self.pages = pages
        
#     def __lt__(self, other):
#         # Сравниваем книги по количеству страниц
#         return self.pages < other.pages
        
# book1 = Book("Гарри Поттер", 600)
# book2 = Book("Властелин Колец", 500)
# print(book1 > book2)

# class Book:
#     def __init__(self, title):
#         self.title = title
        
#     def __contains__(self, keyword):
#         # Проверяем, есть ли слово в названии
#         return keyword in self.title
        
# my_book = Book("Властелин Колец")
# print("Колец" in my_book) # Выведет True [4]

# class Walet:
#     def __init__(self, balance):
#         self.balance = balance
#     def __add__(self, other):
#         return Walet(self.balance + other.balance)
# wallet1 = Walet(50)
# wallet2 = Walet(100)
# wallet3 = wallet1 + wallet2
# print(wallet3.balance)

# class Box:
#     def __init__(self, widht, height, depth):
#         self.widht = widht
#         self.height = height
#         self.depth = depth
#     def __eq__(self, other):
#         volome1 = self.widht * self.height * self.depth
#         volome2 = self.widht * self.height * self.depth
#         return volome1 == volome2
# box1 = Box(1, 2, 2)
# box2 = Box(2, 1, 2)
# print(box1 == box2)

# class Multipy:
#     def __init__(self, factor):
#         self.factor = factor
#     def __call__(self, vall):
#         return vall * self.factor
# double = Multipy(2)
# triple = Multipy(3)
# print(double(5))
# print(triple(2))

# class Counter:
#     def __init__(self):
#         self.vallue = 0
#     def __call__(self):
#         self.vallue += 1
#         return self.vallue
# my_counter = Counter()
# print(my_counter())
# print(my_counter())
# print(my_counter())

# __slots__ , enum, @dataclass
# class Points2D:
#     __slots__ = ('x' , 'y')

#     def __init__(self, x, y):
#         self.x = x
#         self.y = y

# class Points3D:
#     __slots__ = ('z')

#     def __init__(self, x, y, z):
#         super().__init__(x,y)
#         self.z = z

# class Person:
#     __slots__ = ('name', 'age')

#     def __init__(self, name, age):
#         self.name = name
#         self.age = age
# class Employee(Person):
#     __slots__ = ('salary',)
    
#     def __init__(self, name, age, salary):
#         super().__init__(name, age)
#         self.salary = salary
# emp1 = Employee('Ванек', 18, 90000)
# print(f"Сотрудник: {emp1.name}. Возрастом: {emp1.age}. Имеет вилку:{emp1.salary}")

# from enum import Enum

# class Mode(Enum):
#     READ = "read"
#     WRITE = "write"
#     APPEND = "append"

# curren_mode = Mode.READ

# if curren_mode == Mode.READ:
#     print('Режим чтения')

# from enum import Enum

# class OrderStatus(Enum):
#     NEW = 1
#     PROCESSING = 2
#     SHIPPED = 3

# my_order = OrderStatus.NEW

# if my_order == OrderStatus.NEW: 
#     print('Заказ создан')

# from dataclasses import dataclass

# @dataclass
# class Person:
#     name: str
#     price: float
#     quantity: int = 1
# myfriend = Person('Валера', 43.23)
# print(myfriend)

# Паттерны проектирования в ООП, паттерны создания
# паттерн ОДИНОЧКА
# class SingletonMeta(type):
#     # Словарь для хранения созданных экземпляров
#     _instances = {}

#     def __call__(cls, *args, **kwargs):
#         # Проверяем, создавался ли уже объект этого класса
#         if cls not in cls._instances:
#             # Если нет — создаем и сохраняем в словарь
#             instance = super().__call__(*args, **kwargs)
#             cls._instances[cls] = instance
#         # Возвращаем сохраненный объект
#         return cls._instances[cls]

# # Указываем, что класс строится по правилам нашего метакласса
# class Singleton(metaclass=SingletonMeta):
#     def some_business_logic(self):
#         pass

# s1 = Singleton()
# s2 = Singleton()
# print(id(s1) == id(s2)) # Выведет True, это один и тот же объект
# паттерн ФАБРИЧНЫЙ
# from abc import ABC, abstractmethod

# # Общий интерфейс, который должны выполнять все продукты
# class Product(ABC):
#     @abstractmethod
#     def operation(self) -> str:
#         pass

# # Конкретный продукт (например, Грузовик)
# class ConcreteProduct1(Product):
#     def operation(self) -> str:
#         return "{Result of the ConcreteProduct1}"

# # Базовый класс создателя (например, Логистика)
# class Creator(ABC):
#     @abstractmethod
#     def factory_method(self):
#         pass

#     def some_operation(self) -> str:
#         # Вызываем фабричный метод, чтобы получить объект-продукт
#         product = self.factory_method()
#         return f"Creator worked with {product.operation()}"

# # Конкретный создатель (например, Дорожная логистика)
# class ConcreteCreator1(Creator):
#     def factory_method(self) -> Product:
#         return ConcreteProduct1()

# Паттерны структуры АДАПТЕР
# class Target:
#     def request(self) -> str:
#         return "Стандартное поведение целевого класса."

# class Adaptee:
#     # Несовместимый интерфейс, который нужно адаптировать
#     def specific_request(self) -> str:
#         return ".eetpadA eht fo roivaheb laicepS"

# class Adapter(Target, Adaptee):
#     # Адаптер делает интерфейсы совместимыми
#     def request(self) -> str:
#         return f"Адаптер перевел: {self.specific_request()[::-1]}"

# # Использование
# adapter = Adapter()
# print(adapter.request()) # Выведет: Адаптер перевел: Special behavior of the Adaptee.

# from abc import ABC, abstractmethod

# # 1. Базовый интерфейс для всех компонентов и декораторов
# class Component(ABC):
#     @abstractmethod
#     def operation(self) -> str:
#         pass

# # 2. Конкретный компонент с базовым поведением
# class ConcreteComponent(Component):
#     def operation(self) -> str:
#         return "ConcreteComponent"

# # 3. Базовый класс Декоратора, хранящий ссылку на вложенный объект
# class Decorator(Component):
#     def __init__(self, component: Component) -> None:
#         self._component = component

#     @property
#     def component(self) -> Component:
#         return self._component

#     # Делегирует работу обёрнутому компоненту
#     def operation(self) -> str:
#         return self._component.operation()

# # 4. Конкретные декораторы добавляют своё поведение
# class ConcreteDecoratorA(Decorator):
#     def operation(self) -> str:
#         # Вызываем родительский метод и модифицируем результат
#         return f"ConcreteDecoratorA({self.component.operation()})"

# class ConcreteDecoratorB(Decorator):
#     def operation(self) -> str:
#         return f"ConcreteDecoratorB({self.component.operation()})"

# # --- Использование в клиентском коде ---
# # Создаем простой объект
# simple = ConcreteComponent()
# print(f"Базовый объект: {simple.operation()}") 
# # Вывод: ConcreteComponent

# # Оборачиваем его в первый декоратор, а затем результат — во второй
# decorator1 = ConcreteDecoratorA(simple)
# decorator2 = ConcreteDecoratorB(decorator1)

# print(f"Обёрнутый объект: {decorator2.operation()}") 
# # Вывод: ConcreteDecoratorB(ConcreteDecoratorA(ConcreteComponent))

# ФАСАД
# Сложные подсистемы
# class VideoCompressor:
#     def compress(self): 
#         return "Видео сжато."

# class AudioExtractor:
#     def extract(self): 
#         return "Аудио извлечено."

# # Наш Фасад
# class VideoConverterFacade:
#     def __init__(self):
#         self.video = VideoCompressor()
#         self.audio = AudioExtractor()

#     def convert(self):
#         # Фасад сам знает, в каком порядке дергать подсистемы
#         return f"{self.video.compress()} {self.audio.extract()}"

# # Клиентский код: мы обращаемся только к Фасаду, не вникая в подсистемы
# converter = VideoConverterFacade()
# print(converter.convert())
# ЦЕПОЧКА ОБЯЗАННОСТЕЙ
# class AbstractHandler:
#     _next_handler = None

#     def set_next(self, handler):
#         self._next_handler = handler
#         return handler # Возвращаем обработчик для удобного связывания

#     def handle(self, request):
#         # Если сам не обработал, передаем дальше по цепочке
#         if self._next_handler:
#             return self._next_handler.handle(request)
#         return None

# class MonkeyHandler(AbstractHandler):
#     def handle(self, request):
#         if request == "Банан":
#             return "Обезьяна съела Банан"
#         return super().handle(request) # Передаем дальше

# class DogHandler(AbstractHandler):
#     def handle(self, request):
#         if request == "Мясо":
#             return "Собака съела Мясо"
#         return super().handle(request) # Передаем дальше
    
# class Huuandog(AbstractHandler):
#     def handle(self, request):
#         if request == "Хуйня":
#             return "Хуяндог сьел Хуйню"
#         return super().handle(request)

# # 1. Создаем обработчики
# monkey = MonkeyHandler()
# dog = DogHandler()
# huandog = Huuandog()

# # 2. Связываем их в цепочку: Обезьяна -> Собака
# monkey.set_next(dog)
# dog.set_next(huandog)
# # 3. Отправляем запрос в начало цепочки
# print(monkey.handle("Хуйня")) # Выведет: Собака съела Мясо

# КОМАНДА
# from abc import ABC, abstractmethod

# # 1. Общий интерфейс команд
# class Command(ABC):
#     @abstractmethod
#     def execute(self) -> None:
#         pass

# # 2. Получатель (тот, кто содержит реальную бизнес-логику)
# class Receiver:
#     def do_something(self, data: str) -> None:
#         print(f"Получатель реально выполняет работу с данными: {data}")

# # 3. Конкретная сложная команда
# class ComplexCommand(Command):
#     def __init__(self, receiver: Receiver, data: str) -> None:
#         # Команда запоминает, кому и какие данные передать
#         self._receiver = receiver
#         self._data = data

#     def execute(self) -> None:
#         print("Команда перенаправляет запрос получателю...")
#         self._receiver.do_something(self._data)

# # 4. Отправитель (например, кнопка интерфейса)
# class Invoker:
#     def set_command(self, command: Command):
#         self._command = command

#     def click(self) -> None:
#         print("Кнопка нажата. Запуск команды!")
#         self._command.execute()

# # --- Использование ---
# receiver = Receiver()
# # Создаем команду и связываем её с получателем
# command = ComplexCommand(receiver, "Сохранить отчет")

# button = Invoker()
# button.set_command(command) # Привязываем команду к кнопке

# # Пользователь кликает на кнопку
# button.click()

# class myStack:
#     def __init__(self):
#         self.arr = []
        
#     def push(self, x):
#         # Добавляем новый элемент наверх стека
#         self.arr.append(x)
        
#     def pop(self):
#         # Если стек пуст, возвращаем предупреждение
#         if not self.arr:
#             return "Стек пуст"
#         # Извлекаем и возвращаем самый верхний (последний) элемент
#         return self.arr.pop()
    
# class TextEditorHistory:
#     def __init__(self):
#         # Редактор сначала пуст, поэтому создаем пустой список (наш стек)
#         self.history = []
        
#     def type_text(self, text):
#         # Обязательно указываем self. Укладываем текст наверх стека
#         self.history.append(text)
        
#     def undo(self):
#         # Если история пуста (список пустой), отменять нечего
#         if not self.history:
#             return "Отменять нечего"
#         # Метод pop() берет самый последний элемент, удаляет его из списка и возвращает нам
#         return self.history.pop()
    
# editor = TextEditorHistory()
# editor.type_text('Ghbdtn')
# editor.type_text('Vbh')
# print(editor.undo())
# print(editor.undo())
# print(editor.undo())
# print(editor.undo())

# class ShopQueue:
#     def __init__(self):
#         self.clients = []
#     def add_person(self, name):
#         self.clients.append(name)
#     def serve_person(self):
#         if not self.clients:
#             return f"Очередь пуста"
#         return self.clients.pop(0)
    
# shop = ShopQueue()
# shop.add_person('Valera')
# shop.add_person('Vik')
# shop.add_person('Sik')
# print(shop.clients)
# print(shop.serve_person())
# print(shop.serve_person())
# print(shop.serve_person())
# print(shop.serve_person())

# class Node:
#     def __init__(self, data):
#         self.data = data 
#         self.next = None
# node1 = Node(10)
# node2 = Node(20)
# node3 = Node(30)
# node1.next = node2
# node2.next = node3

# current_node = node1  # Берем первый узел как стартовую точку

# while current_node is not None:  # Пока мы не дошли до конца (до пустоты)
#     print(current_node.data)     # Печатаем данные текущего узла
#     current_node = current_node.next  # Шагаем дальше по ссылке
# nums = [4,5,6,7,8,9]
# num = [i * 10 for i in nums if i > 5]
# print(num)
# words = ['лес', 'солнце', 'кот', 'дерево', 'дом']
# word = [i for i in words if len(i)>3]
# print(word)
# info = ('Иван', 25, 'Москва')
# name, age, city = info
# print(name)
# print(age)
# print(city)
# text = 'abracadabra'
# text = set(text)
# print(text)
# nums = (5, 2, 8, 1, 3)
# nums = sorted(nums)
# print(tuple(nums))
# hobbies1 = {'чтение', 'плавание', 'музыка'}
# hobbies2 = {'плавание', 'танцы', 'кино'}
# hobbies3 = hobbies1 & hobbies2
# print(hobbies3)
# words = ['Кот', 'Программист', 'Код']
# word = {i: len(i) for i in words}
# print(word)

# scores = ['6','7','8','9','10']

# winner, *others, loser = scores
# print(winner)
# import heapq
# tasks = [-6, -5, -4]  # Изначальные элементы тоже с минусом
# heapq.heapify(tasks)

# heapq.heappush(tasks, -4)
# heapq.heappush(tasks, -5)
# print(heapq.heappop(tasks) * -1)  # Теперь выведет максимальное: 6

class Node:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None
root = Node(10)
