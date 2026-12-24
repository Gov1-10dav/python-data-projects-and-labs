"""Readable unit tests for the 2.5 and 2.6 patterns project."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import patterns
import solid
from app import ActionCommand, ConsoleView, CounterpartyCLI, ICommand, IStyledOutput, MenuBuilder, PlainOutput, RichOutputAdapter
from storage import (BackgroundFactory, CounterpartyFacade, Entry, Folder,
                     IRepository, LazyJsonDatabase, ProtectionProxy)


class TestCreationalPatterns(unittest.TestCase):
    """Test factories, menu commands, prototype and lazy storage."""

    def test_abstract_interfaces_cannot_be_created(self) -> None:
        """Unimplemented interfaces reject direct instantiation."""
        with self.assertRaises(TypeError):
            IStyledOutput()
        with self.assertRaises(TypeError):
            ICommand()
        with self.assertRaises(TypeError):
            IRepository()

    def test_factories_make_both_counterparties(self) -> None:
        """Both families create the correct model and formatter."""
        app = CounterpartyFacade()
        ip = app.ip_factory.create_model("Альфа", "да")
        company = app.legal_factory.create_model("Аврора", "ооо")
        self.assertIsInstance(ip, solid.IndividualEntrepreneur)
        self.assertIsInstance(company, solid.LegalEntity)
        self.assertIn("ИП:", app.ip_factory.create_formatter(ip).format())
        self.assertIn("ЮЛ:", app.legal_factory.create_formatter(company).format())

    def test_factory_method(self) -> None:
        """Creator delegates object creation to its factory method."""
        reader = Mock(spec=solid.IInput)
        reader.read.side_effect = ["Альфа", "да"]
        factory = CounterpartyFacade().ip_factory
        creator = patterns.EntrepreneurCreator(reader, factory)
        self.assertIsInstance(creator.create_model(), solid.IndividualEntrepreneur)

    def test_menu_builder_and_command(self) -> None:
        """The builder assembles executable commands."""
        calls = []
        menu = MenuBuilder().add("Показать", lambda: calls.append("ok")).build()
        self.assertEqual(menu[0].title, "Показать")
        menu[0].command.execute()
        self.assertEqual(calls, ["ok"])

    def test_prototype_makes_independent_copy(self) -> None:
        """Changing a clone does not change its source."""
        app = CounterpartyFacade()
        original = app.add_model(0, app.ip_factory.create_model("Альфа", "да"))
        duplicate = app.clone(original, 0, "Астра", "нет")
        self.assertEqual(app.get(original).name, "Альфа")
        self.assertTrue(app.get(original).model.has_bank_account)
        self.assertEqual(app.get(duplicate).name, "Астра")
        self.assertFalse(app.get(duplicate).model.has_bank_account)
        self.assertIsNot(app.get(original).model, app.get(duplicate).model)

    def test_prototype_enter_keeps_old_values(self) -> None:
        """None means preserving existing values when cloning."""
        app = CounterpartyFacade()
        original = app.add_model(0, app.legal_factory.create_model("Аврора", "ПАО"))
        duplicate = app.clone(original, 0)
        self.assertEqual(app.get(duplicate).model.legal_form, "ПАО")

    def test_lazy_file_opens_only_on_access(self) -> None:
        """Choosing a new DB does not immediately create its file."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "new.json"
            database = LazyJsonDatabase("new", str(path))
            app = CounterpartyFacade(database)
            self.assertFalse(path.exists())
            self.assertFalse(database.is_open)
            app.list_tree()
            self.assertTrue(path.exists())
            self.assertTrue(database.is_open)
            app.close_database()
            self.assertFalse(database.is_open)

    def test_json_reopen(self) -> None:
        """A saved folder and counterparty are restored from JSON."""
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "data.json")
            first = CounterpartyFacade(LazyJsonDatabase("new", path))
            parent = first.add_folder(0, "Поставщики")
            first.add_model(parent, first.ip_factory.create_model("Альфа", "да"))
            first.close_database()
            second = CounterpartyFacade(LazyJsonDatabase("existing", path))
            self.assertEqual(second.get(parent).name, "Поставщики")
            self.assertEqual(second.get(2).name, "Альфа")
            second.close_database()

    def test_bad_json_is_not_silently_erased(self) -> None:
        """Invalid database structure causes an explicit error."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.json"
            path.write_text('{"unexpected": 1}', encoding="utf-8")
            app = CounterpartyFacade(LazyJsonDatabase("existing", str(path)))
            with self.assertRaises(KeyError):
                app.list_tree()
            app.close_database()


class TestStructuralPatterns(unittest.TestCase):
    """Test repository, proxy, composite, logs, flyweight and facade."""

    def test_console_menu_exit(self) -> None:
        """The console menu ends on option zero."""
        output = Mock(spec=IStyledOutput)
        ui = CounterpartyCLI(CounterpartyFacade(), ConsoleView(output))
        with patch("builtins.input", return_value="0"):
            ui.run()
        self.assertTrue(output.write.called)

    def test_bad_edit_keeps_original_name(self) -> None:
        """Invalid details cannot partially rename a counterparty."""
        app = CounterpartyFacade()
        number = app.create_legal_entity(0, "Аврора", "ООО")
        with self.assertRaises(ValueError):
            app.edit(number, "Новая", "ЗАО")
        self.assertEqual(app.get(number).name, "Аврора")

    def test_add_edit_remove(self) -> None:
        """The facade supports creating, editing and deleting entries."""
        app = CounterpartyFacade()
        item = app.add_model(0, app.legal_factory.create_model("Аврора", "ООО"))
        app.edit(item, "Альфа", "АО")
        self.assertEqual(app.get(item).model.legal_form, "АО")
        app.delete(item)
        with self.assertRaises(ValueError):
            app.get(item)

    def test_nested_folders(self) -> None:
        """Folders can contain folders, which can contain entries."""
        app = CounterpartyFacade()
        parent = app.add_folder(0, "Регионы")
        child = app.add_folder(parent, "Москва")
        app.add_model(child, app.ip_factory.create_model("Альфа", "нет"))
        self.assertEqual(len(app.get(parent).children), 1)
        self.assertEqual(len(app.get(child).children), 1)

    def test_locked_entry_cannot_be_edited_or_removed(self) -> None:
        """The protection proxy rejects changes to a locked object."""
        app = CounterpartyFacade()
        number = app.add_model(0, app.ip_factory.create_model("Альфа", "да"))
        app.set_locked(number, True)
        with self.assertRaises(PermissionError):
            app.edit(number, "Бета", None)
        with self.assertRaises(PermissionError):
            app.delete(number)
        app.set_locked(number, False)
        app.edit(number, "Бета", None)
        self.assertEqual(app.get(number).name, "Бета")

    def test_locked_folder_blocks_children(self) -> None:
        """Parent locking prevents editing or adding to its subtree."""
        app = CounterpartyFacade()
        folder = app.add_folder(0, "Секрет")
        item = app.add_model(folder, app.legal_factory.create_model("Аврора", "ООО"))
        app.set_locked(folder, True)
        with self.assertRaises(PermissionError):
            app.delete(item)
        with self.assertRaises(PermissionError):
            app.add_folder(folder, "Новая")
        app.set_locked(folder, False)
        app.delete(folder)
        with self.assertRaises(ValueError):
            app.get(item)

    def test_locked_descendant_blocks_parent_delete(self) -> None:
        """Deleting a folder cannot bypass a protected descendant."""
        app = CounterpartyFacade()
        folder = app.add_folder(0, "Папка")
        item = app.add_model(folder, app.ip_factory.create_model("Альфа", "да"))
        app.set_locked(item, True)
        with self.assertRaises(PermissionError):
            app.delete(folder)

    def test_color_flyweight_reuses_object(self) -> None:
        """Two objects with the same color share one Background instance."""
        colors = BackgroundFactory()
        self.assertIs(colors.get("blue"), colors.get("blue"))

    def test_new_color_only_affects_new_items(self) -> None:
        """Changing the active color does not recolor existing entries."""
        app = CounterpartyFacade()
        one = app.add_folder(0, "Первая")
        app.change_color("red")
        two = app.add_folder(0, "Вторая")
        self.assertEqual(app.get(one).background.color, "blue")
        self.assertEqual(app.get(two).background.color, "red")

    def test_plain_bridge(self) -> None:
        """The view can use an ordinary console output implementation."""
        with patch("builtins.print") as printer:
            ConsoleView(PlainOutput()).write("Привет", "blue")
            printer.assert_called_once_with("Привет")

    def test_rich_adapter(self) -> None:
        """Rich output supports the same write(text, background) operation."""
        adapter = RichOutputAdapter()
        with patch.object(adapter._rich_console, "print") as printer:
            adapter.write("Привет", "green")
            printer.assert_called_once_with("Привет", style="on green", markup=False)

    def test_both_logs_work_independently(self) -> None:
        """The decorator chain can produce text and valid JSON logs."""
        with tempfile.TemporaryDirectory() as folder:
            text_log = Path(folder) / "audit.txt"
            json_log = Path(folder) / "audit.json"
            app = CounterpartyFacade(text_log=str(text_log), json_log=str(json_log))
            number = app.add_folder(0, "Отдел")
            app.edit(number, "Другая папка", None)
            self.assertIn("add: id=1", text_log.read_text(encoding="utf-8"))
            events = json.loads(json_log.read_text(encoding="utf-8"))
            self.assertEqual([x["action"] for x in events], ["add", "edit"])

    def test_log_only_text(self) -> None:
        """Plain logging works without JSON logging."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "only.txt"
            app = CounterpartyFacade(text_log=str(path))
            app.add_folder(0, "Пример")
            self.assertTrue(path.exists())

    def test_original_variant_filters_letter_a(self) -> None:
        """The variant 18 Cyrillic A filter remains available."""
        app = CounterpartyFacade()
        app.add_model(0, app.ip_factory.create_model("Альфа", "да"))
        app.add_model(0, app.legal_factory.create_model("Бета", "ООО"))
        self.assertEqual(len(app.list_starting_with_a()), 1)

    def test_invalid_form_is_rejected(self) -> None:
        """Original model validation still prevents unsupported legal forms."""
        app = CounterpartyFacade()
        with self.assertRaises(ValueError):
            app.legal_factory.create_model("Аврора", "ЗАО")


if __name__ == "__main__":
    unittest.main()
