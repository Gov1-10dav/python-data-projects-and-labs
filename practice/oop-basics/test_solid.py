"""Straightforward unit tests for the SOLID counterparty application."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import solid


class TestInterfaces(unittest.TestCase):
    """Check the restrictions of abstract interfaces."""

    def test_interfaces_cannot_be_created(self):
        """An abstract interface must reject direct instantiation."""
        interfaces = [
            solid.INameReader, solid.IBankAccountReader, solid.ILegalFormReader,
            solid.IInfoReader, solid.IEntry, solid.INameValidator,
            solid.IBankAccountValidator, solid.ILegalFormValidator,
            solid.IFormatter, solid.IInput, solid.IOutput, solid.IYesNoParser,
            solid.IEntryCreator, solid.IIndividualEntrepreneurFactory,
            solid.ILegalEntityFactory, solid.IEntryAdder, solid.IEntryReader,
            solid.IEntryFilter, solid.IPresenter, solid.Counterparty,
        ]
        for interface in interfaces:
            with self.assertRaises(TypeError):
                interface()


class TestValidators(unittest.TestCase):
    """Check valid and invalid input for each validator."""

    def test_name_validator(self):
        """A name is stripped and must not become empty."""
        validator = solid.NameValidator()
        self.assertEqual(validator.validate("  Альфа  "), "Альфа")
        with self.assertRaises(ValueError):
            validator.validate("   ")
        with self.assertRaises(TypeError):
            validator.validate(123)

    def test_bank_account_validator(self):
        """Only actual Boolean values are accepted."""
        validator = solid.BankAccountValidator()
        self.assertIs(validator.validate(True), True)
        self.assertIs(validator.validate(False), False)
        with self.assertRaises(TypeError):
            validator.validate(1)

    def test_legal_form_validator(self):
        """Only ООО, АО and ПАО are valid legal forms."""
        validator = solid.LegalFormValidator()
        self.assertEqual(validator.validate(" ооо "), "ООО")
        with self.assertRaises(ValueError):
            validator.validate("ЗАО")


class TestModels(unittest.TestCase):
    """Check model fields, inheritance and injected validators."""

    def test_individual_entrepreneur(self):
        """An entrepreneur stores validated name and account status."""
        item = solid.IndividualEntrepreneur(
            " Анна ", True, solid.NameValidator(), solid.BankAccountValidator()
        )
        self.assertIsInstance(item, solid.Counterparty)
        self.assertEqual(item.get_name(), "Анна")
        self.assertTrue(item.get_bank_account())
        item.has_bank_account = False
        self.assertFalse(item.has_bank_account)

    def test_legal_entity(self):
        """A legal entity normalizes the legal form."""
        item = solid.LegalEntity(
            "Альфа", " пао ", solid.NameValidator(), solid.LegalFormValidator()
        )
        self.assertEqual(item.get_legal_form(), "ПАО")
        with self.assertRaises(ValueError):
            item.legal_form = "ЗАО"

    def test_model_uses_injected_validator(self):
        """The model calls the validator supplied to its constructor."""
        name_validator = Mock(spec=solid.INameValidator)
        name_validator.validate.return_value = "Альфа"
        item = solid.LegalEntity(
            "Input", "ООО", name_validator, solid.LegalFormValidator()
        )
        self.assertEqual(item.get_name(), "Альфа")
        name_validator.validate.assert_called_once_with("Input")


class TestFormattersAndFactories(unittest.TestCase):
    """Check formatting, entry composition and factories."""

    def test_individual_entrepreneur_formatter(self):
        """The formatter reads data without printing anything."""
        model = solid.IndividualEntrepreneur(
            "Алиса", True, solid.NameValidator(), solid.BankAccountValidator()
        )
        formatter = solid.IndividualEntrepreneurFormatter(model, model)
        self.assertEqual(formatter.format(), "ИП: Алиса; счёт в банке: есть")

    def test_legal_entity_formatter(self):
        """The legal entity formatter returns the prepared description."""
        model = solid.LegalEntity(
            "Аврора", "АО", solid.NameValidator(), solid.LegalFormValidator()
        )
        formatter = solid.LegalEntityFormatter(model, model)
        self.assertEqual(formatter.format(), "ЮЛ: Аврора; форма: АО")

    def test_counterparty_entry(self):
        """An entry delegates name and description to its providers."""
        name = Mock(spec=solid.INameReader)
        formatter = Mock(spec=solid.IFormatter)
        name.get_name.return_value = "Альфа"
        formatter.format.return_value = "Описание"
        entry = solid.CounterpartyEntry(name, formatter)
        self.assertEqual(entry.get_name(), "Альфа")
        self.assertEqual(entry.get_info(), "Описание")
        formatter.format.assert_called_once_with()

    def test_individual_entrepreneur_factory(self):
        """The entrepreneur factory creates an IEntry."""
        factory = solid.IndividualEntrepreneurFactory(
            solid.NameValidator(), solid.BankAccountValidator()
        )
        entry = factory.create("Алексей", True)
        self.assertIsInstance(entry, solid.IEntry)
        self.assertEqual(entry.get_name(), "Алексей")
        with self.assertRaises(TypeError):
            factory.create("Алексей", "да")

    def test_legal_entity_factory(self):
        """The legal entity factory creates an IEntry."""
        factory = solid.LegalEntityFactory(
            solid.NameValidator(), solid.LegalFormValidator()
        )
        entry = factory.create("Альфа", "ооо")
        self.assertEqual(entry.get_info(), "ЮЛ: Альфа; форма: ООО")


class TestInputAndOutput(unittest.TestCase):
    """Check console, file and parsing components."""

    def test_console_input(self):
        """ConsoleInput delegates reading to the built-in input function."""
        with patch("builtins.input", return_value="Альфа") as fake_input:
            result = solid.ConsoleInput().read("Название: ")
        self.assertEqual(result, "Альфа")
        fake_input.assert_called_once_with("Название: ")

    def test_console_output(self):
        """ConsoleOutput delegates writing to the built-in print function."""
        with patch("builtins.print") as fake_print:
            solid.ConsoleOutput().write("Привет")
        fake_print.assert_called_once_with("Привет")

    def test_file_output(self):
        """FileOutput appends text to a temporary UTF-8 file."""
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "result.txt"
            solid.FileOutput(file_path).write("Альфа")
            self.assertEqual(file_path.read_text(encoding="utf-8"), "Альфа\n")

    def test_yes_no_parser(self):
        """The parser accepts valid answers and rejects unknown answers."""
        parser = solid.YesNoParser()
        self.assertTrue(parser.parse("ДА"))
        self.assertFalse(parser.parse("нет"))
        with self.assertRaises(ValueError):
            parser.parse("не знаю")

    def test_entrepreneur_creator(self):
        """The creator passes parsed input to the entrepreneur factory."""
        reader = Mock(spec=solid.IInput)
        reader.read.side_effect = ["Александр", "да"]
        factory = Mock(spec=solid.IIndividualEntrepreneurFactory)
        creator = solid.IndividualEntrepreneurCreator(reader, solid.YesNoParser(), factory)
        creator.create()
        factory.create.assert_called_once_with("Александр", True)

    def test_legal_entity_creator(self):
        """The creator passes a name and form to the legal entity factory."""
        reader = Mock(spec=solid.IInput)
        reader.read.side_effect = ["Альфа", "ООО"]
        factory = Mock(spec=solid.ILegalEntityFactory)
        creator = solid.LegalEntityCreator(reader, factory)
        creator.create()
        factory.create.assert_called_once_with("Альфа", "ООО")


class TestRepositoryFilterPresenter(unittest.TestCase):
    """Check collection, selection and presentation."""

    def test_repository(self):
        """The repository stores entries but returns a list copy."""
        repository = solid.MemoryCounterpartyRepository()
        item = Mock(spec=solid.IEntry)
        repository.add(item)
        result = repository.get_all()
        result.clear()
        self.assertEqual(repository.get_all(), [item])

    def test_name_filter(self):
        """The filter selects Cyrillic А regardless of case."""
        first = Mock(spec=solid.IEntry)
        second = Mock(spec=solid.IEntry)
        first.get_name.return_value = "Альфа"
        second.get_name.return_value = "Бета"
        result = solid.NameStartsWithFilter("А").select([first, second])
        self.assertEqual(result, [first])

    def test_presenter(self):
        """The presenter forwards the prepared description to output."""
        output = Mock(spec=solid.IOutput)
        item = Mock(spec=solid.IInfoReader)
        item.get_info.return_value = "ИП: Альфа"
        solid.CounterpartyPresenter(output).show(item)
        output.write.assert_called_once_with("ИП: Альфа")


class TestApplication(unittest.TestCase):
    """Check the application menu and dependency composition."""

    def test_application_adds_and_filters(self):
        """The application creates an entry and shows only names on А."""
        reader = Mock(spec=solid.IInput)
        reader.read.side_effect = ["1", "Альфа", "да", "2", "Бета", "ООО", "0"]
        output = Mock(spec=solid.IOutput)
        app = solid.build_app(reader, output)
        self.assertIsInstance(app, solid.CounterpartyConsoleApp)
        app.run()
        output.write.assert_any_call("ИП: Альфа; счёт в банке: есть")
        self.assertNotIn(
            "ЮЛ: Бета; форма: ООО",
            [arguments.args[0] for arguments in output.write.call_args_list]
        )

    def test_menu_can_use_a_new_creator(self):
        """A new menu option works without changing the application class."""
        reader = Mock(spec=solid.IInput)
        reader.read.side_effect = ["3", "0"]
        output = Mock(spec=solid.IOutput)
        creator = Mock(spec=solid.IEntryCreator)
        item = Mock(spec=solid.IEntry)
        item.get_name.return_value = "Бета"
        creator.create.return_value = item
        repository = solid.MemoryCounterpartyRepository()
        app = solid.CounterpartyConsoleApp(
            reader, output, {"3": ("New option", creator)},
            repository, repository, solid.NameStartsWithFilter("А"),
            solid.CounterpartyPresenter(output),
        )
        app.run()
        creator.create.assert_called_once_with()
        self.assertEqual(repository.get_all(), [item])

    def test_empty_results(self):
        """The application reports that no matching entries exist."""
        reader = Mock(spec=solid.IInput)
        reader.read.return_value = "0"
        output = Mock(spec=solid.IOutput)
        solid.build_app(reader, output).run()
        output.write.assert_any_call("Подходящих контрагентов нет.")


if __name__ == "__main__":
    unittest.main()
