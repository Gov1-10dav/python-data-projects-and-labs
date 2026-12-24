

from __future__ import annotations

import argparse
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass

import patterns
import solid
from storage import (COLORS, CounterpartyFacade, Entry, Folder,
                     LazyJsonDatabase)


# 2.6 ADAPTER + BRIDGE: the view is independent of its output implementation.
class IStyledOutput(ABC):
    """Define the output contract used by the console view."""

    @abstractmethod
    def write(self, text: str, background: str | None = None) -> None:
        """Display one message with an optional background color.

        Args:
            text: Text to display.
            background: Optional background color.
        """


class PlainOutput(IStyledOutput):
    """Print text in the original console style."""

    def write(self, text: str, background: str | None = None) -> None:
        """Print plain text, ignoring background colors.

        Args:
            text: Text to display.
            background: Optional color, unused in plain mode.
        """
        print(text)

# Adapter
class RichOutputAdapter(IStyledOutput):
    """Adapt rich.Console.print() to the application's IStyledOutput API."""

    def __init__(self) -> None:
        """Create a Rich console instance."""
        from rich.console import Console
        self._rich_console = Console()

    def write(self, text: str, background: str | None = None) -> None:
        """Print text through Rich, optionally adding a background.

        Args:
            text: Text to display.
            background: Valid color from the app palette, or None.
        """
        style = f"on {background}" if background else None
        self._rich_console.print(text, style=style, markup=False)

# Bridge
class ConsoleView:
    """Display the same content through interchangeable output objects."""

    def __init__(self, output: IStyledOutput) -> None:
        """Store the output implementation.

        Args:
            output: Plain output or Rich adapter.
        """
        self._output = output

    def write(self, text: str, background: str | None = None) -> None:
        """Delegate rendering to the current output implementation.

        Args:
            text: Message to render.
            background: Optional background color.
        """
        self._output.write(text, background)

    def show_tree(self, lines: list[tuple[str, str]]) -> None:
        """Display a prepared folder tree.

        Args:
            lines: Pairs of display text and background style names.
        """
        for text, color in lines:
            self.write(text, color)


# 2.5 COMMAND: each menu option contains a separate executable command.
class ICommand(ABC):
    """Declare the common interface of menu commands."""

    @abstractmethod
    def execute(self) -> None:
        """Perform the selected menu action."""


class ActionCommand(ICommand):
    """Wrap an existing action as a command object."""

    def __init__(self, action: Callable[[], None]) -> None:
        """Store an action that needs no arguments.

        Args:
            action: Function or bound method to execute.
        """
        self._action = action

    def execute(self) -> None:
        """Invoke the stored action."""
        self._action()


@dataclass
class MenuItem:
    """Hold a menu label and its command."""
    title: str
    command: ICommand


# 2.5 BUILDER: construct a menu by adding any number of commands.
class MenuBuilder:
    """Build an extensible menu one command at a time."""

    def __init__(self) -> None:
        """Create an empty menu."""
        self._items: list[MenuItem] = []

    def add(self, title: str, action: Callable[[], None]) -> MenuBuilder:
        """Append a new menu command.

        Args:
            title: Label shown to the user.
            action: No-argument callable executed when selected.

        Returns:
            The same builder to allow chained calls.
        """
        self._items.append(MenuItem(title, ActionCommand(action)))
        return self

    def build(self) -> list[MenuItem]:
        """Return a copy of the assembled menu.

        Returns:
            A list containing all configured commands.
        """
        return list(self._items)


class CounterpartyCLI:
    """Handle only user input and output; delegate business logic to facade."""

    def __init__(self, facade: CounterpartyFacade, view: ConsoleView) -> None:
        """Store the facade and output view.

        Args:
            facade: System API for counterparty operations.
            view: Output abstraction for ordinary or colored presentation.
        """
        self._facade = facade
        self._view = view
        reader = solid.ConsoleInput()
        self._ip_creator = patterns.EntrepreneurCreator(reader, facade.ip_factory)
        self._legal_creator = patterns.LegalEntityCreator(reader, facade.legal_factory)
        self._menu = (MenuBuilder()
            .add("Добавить ИП", self.add_entrepreneur)
            .add("Добавить юридическое лицо", self.add_legal_entity)
            .add("Показать дерево", self.show_tree)
            .add("Показать контрагентов на букву А", self.show_a)
            .add("Создать папку", self.add_folder)
            .add("Изменить объект", self.edit_node)
            .add("Удалить объект", self.delete_node)
            .add("Клонировать контрагента", self.clone_node)
            .add("Заблокировать / разблокировать", self.change_lock)
            .add("Выбрать цвет новых объектов", self.change_color)
            .add("Закрыть файл базы данных", self.close_database)
            .build())

    @staticmethod
    def _number(prompt: str) -> int:
        """Read a nonnegative node identifier.

        Args:
            prompt: User-facing input prompt.

        Returns:
            An integer identifier.
        """
        value = int(input(prompt))
        if value < 0:
            raise ValueError("Номер не может быть отрицательным")
        return value

    @staticmethod
    def _optional(prompt: str) -> str | None:
        """Read an optional value, treating Enter as unchanged.

        Args:
            prompt: User-facing prompt.

        Returns:
            Entered string or None if empty.
        """
        answer = input(prompt).strip()
        return answer if answer else None

    def add_entrepreneur(self) -> None:
        """Read entrepreneur data and create it through Factory Method."""
        parent_id = self._number("Номер папки (0 — корень): ")
        model = self._ip_creator.create_model()
        new_id = self._facade.add_model(parent_id, model)
        self._view.write(f"Создан ИП №{new_id}")

    def add_legal_entity(self) -> None:
        """Read legal entity data and create it through Factory Method."""
        parent_id = self._number("Номер папки (0 — корень): ")
        model = self._legal_creator.create_model()
        new_id = self._facade.add_model(parent_id, model)
        self._view.write(f"Создано ЮЛ №{new_id}")

    def show_tree(self) -> None:
        """Display nested folders and entities, including their IDs."""
        self._view.show_tree(self._facade.list_tree())

    def show_a(self) -> None:
        """Display counterparties whose names start with Cyrillic A."""
        matches = self._facade.list_starting_with_a()
        if not matches:
            self._view.write("Контрагентов на букву А нет")
        for line in matches:
            self._view.write(line)

    def add_folder(self) -> None:
        """Read and create a nested folder."""
        parent_id = self._number("Номер родительской папки (0 — корень): ")
        name = input("Название новой папки: ")
        new_id = self._facade.add_folder(parent_id, name)
        self._view.write(f"Создана папка №{new_id}")

    def edit_node(self) -> None:
        """Read replacements and change an existing folder or entry."""
        node_id = self._number("Номер объекта: ")
        node = self._facade.get(node_id)
        name = self._optional(f"Название [{node.name}] (Enter — оставить): ")
        detail = None
        if isinstance(node, Entry) and isinstance(node.model, solid.IndividualEntrepreneur):
            current = "да" if node.model.has_bank_account else "нет"
            detail = self._optional(f"Счёт в банке [{current}] (да/нет, Enter — оставить): ")
        elif isinstance(node, Entry):
            detail = self._optional(f"Форма [{node.model.legal_form}] (Enter — оставить): ")
        self._facade.edit(node_id, name, detail)
        self._view.write("Изменения сохранены")

    def delete_node(self) -> None:
        """Delete an existing node after entering its identifier."""
        node_id = self._number("Номер удаляемого объекта: ")
        self._facade.delete(node_id)
        self._view.write("Объект удалён")

    def clone_node(self) -> None:
        """Clone an entry with optional replacement values."""
        node_id = self._number("Номер исходного контрагента: ")
        original = self._facade.get(node_id)
        if not isinstance(original, Entry):
            raise ValueError("Выберите ИП или ЮЛ, а не папку")
        parent_id = self._number("Номер папки для копии: ")
        name = self._optional(f"Имя [{original.name}] (Enter — оставить): ")
        detail = None
        if isinstance(original.model, solid.IndividualEntrepreneur):
            current = "да" if original.model.has_bank_account else "нет"
            detail = self._optional(f"Счёт [{current}] (Enter — оставить): ")
        else:
            detail = self._optional(f"Форма [{original.model.legal_form}] (Enter — оставить): ")
        new_id = self._facade.clone(node_id, parent_id, name, detail)
        self._view.write(f"Копия создана под номером {new_id}")

    def change_lock(self) -> None:
        """Select a node and change its read-only state."""
        node_id = self._number("Номер объекта: ")
        lock = solid.YesNoParser().parse(input("Заблокировать (да/нет)? "))
        self._facade.set_locked(node_id, lock)
        self._view.write("Статус защиты изменён")

    def change_color(self) -> None:
        """Change the shared color for subsequently created nodes."""
        self._view.write("Доступные цвета: " + ", ".join(COLORS))
        color = input("Цвет: ").strip().lower()
        self._facade.change_color(color)
        self._view.write("Новые объекты будут иметь выбранный фон")

    def close_database(self) -> None:
        """Close the JSON file explicitly and switch to memory mode."""
        self._facade.close_database()
        self._view.write("Файл закрыт. Теперь работа идёт без сохранения в файл.")

    def run(self) -> None:
        """Execute selected menu commands until the user exits."""
        while True:
            self._view.write("\n=== КОНТРАГЕНТЫ: вариант 18 ===")
            for index, item in enumerate(self._menu, 1):
                self._view.write(f"{index}. {item.title}")
            self._view.write("0. Выход")
            try:
                choice = input("Выберите пункт: ").strip()
                if choice == "0":
                    return
                index = int(choice)
                if not 1 <= index <= len(self._menu):
                    raise ValueError("Такого пункта нет")
                self._menu[index - 1].command.execute()
            except (ValueError, TypeError, PermissionError, OSError, KeyError, IndexError) as error:
                self._view.write(f"Ошибка: {error}")
            except (EOFError, KeyboardInterrupt):
                return


def select_database() -> LazyJsonDatabase:
    """Select a file mode without opening a file immediately.

    Returns:
        Configured lazy JSON database.
    """
    print("Режим: 1 — новая база, 2 — открыть базу, 3 — без файла")
    choice = input("Выбор: ").strip()
    if choice == "1":
        return LazyJsonDatabase("new", input("Имя нового файла JSON: ").strip())
    if choice == "2":
        return LazyJsonDatabase("existing", input("Имя существующего JSON: ").strip())
    if choice == "3":
        return LazyJsonDatabase("memory")
    raise ValueError("Выберите 1, 2 или 3")


def main() -> None:
    """Parse flags, configure patterns, and start the application."""
    parser = argparse.ArgumentParser(description="Вариант 18: паттерны 2.5 и 2.6")
    parser.add_argument("--colored", action="store_true", help="Цветной вывод через rich")
    parser.add_argument("--log", metavar="FILE", help="Текстовый лог операций")
    parser.add_argument("--log-json", metavar="FILE", help="JSON-лог операций")
    args = parser.parse_args()
    if args.log and args.log_json and args.log == args.log_json:
        parser.error("Для двух журналов нужны разные файлы")
    try:
        output: IStyledOutput = RichOutputAdapter() if args.colored else PlainOutput()
    except ImportError:
        parser.error("Для --colored установите библиотеку: pip install rich")
    try:
        database = select_database()
    except (ValueError, EOFError) as error:
        output.write(f"Ошибка выбора базы: {error}")
        return
    facade = CounterpartyFacade(database, args.log, args.log_json)
    try:
        CounterpartyCLI(facade, ConsoleView(output)).run()
    finally:
        facade.close_database()


if __name__ == "__main__":
    main()
