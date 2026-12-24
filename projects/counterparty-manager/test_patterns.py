"""Check Factory Method and Abstract Factory in variant 18."""

import unittest
from unittest.mock import Mock

import solid
import patterns


class TestAbstractFactory(unittest.TestCase):
    """Check that concrete factories create compatible products."""

    def test_factory_interface_is_abstract(self) -> None:
        """An abstract factory cannot be instantiated directly."""
        with self.assertRaises(TypeError):
            patterns.IEntryFamilyFactory()

    def test_entrepreneur_family(self) -> None:
        """The entrepreneur family creates an entrepreneur and its formatter."""
        factory = patterns.EntrepreneurFamilyFactory(
            solid.NameValidator(), solid.BankAccountValidator(), solid.YesNoParser()
        )
        model = factory.create_model("  Альфа ", "да")
        formatter = factory.create_formatter(model)
        self.assertEqual(model.get_name(), "Альфа")
        self.assertEqual(formatter.format(), "ИП: Альфа; счёт в банке: есть")

    def test_legal_family(self) -> None:
        """The legal family creates a legal entity and its formatter."""
        factory = patterns.LegalEntityFamilyFactory(
            solid.NameValidator(), solid.LegalFormValidator()
        )
        model = factory.create_model("Аврора", "ооо")
        formatter = factory.create_formatter(model)
        self.assertEqual(formatter.format(), "ЮЛ: Аврора; форма: ООО")

    def test_family_rejects_invalid_value(self) -> None:
        """Invalid legal forms are rejected by the existing validator."""
        factory = patterns.LegalEntityFamilyFactory(
            solid.NameValidator(), solid.LegalFormValidator()
        )
        with self.assertRaises(ValueError):
            factory.create_model("Альфа", "ЗАО")

    def test_incompatible_model_rejected(self) -> None:
        """A legal formatter is not produced for an entrepreneur model."""
        legal_factory = patterns.LegalEntityFamilyFactory(
            solid.NameValidator(), solid.LegalFormValidator()
        )
        model = solid.IndividualEntrepreneur(
            "Альфа", True, solid.NameValidator(), solid.BankAccountValidator()
        )
        with self.assertRaises(TypeError):
            legal_factory.create_formatter(model)


class TestFactoryMethod(unittest.TestCase):
    """Check that entry creators use their specific factory methods."""

    def test_creator_base_is_abstract(self) -> None:
        """The common creator cannot run without a factory method."""
        with self.assertRaises(TypeError):
            patterns.BaseEntryCreator()

    def test_entrepreneur_creator(self) -> None:
        """The factory method reads input and builds an entrepreneur entry."""
        reader = Mock(spec=solid.IInput)
        reader.read.side_effect = ["Алиса", "нет"]
        factory = patterns.EntrepreneurFamilyFactory(
            solid.NameValidator(), solid.BankAccountValidator(), solid.YesNoParser()
        )
        creator = patterns.EntrepreneurCreator(reader, factory)
        item = creator.create()
        self.assertEqual(item.get_info(), "ИП: Алиса; счёт в банке: нет")

    def test_legal_creator(self) -> None:
        """The factory method reads input and builds a legal-entity entry."""
        reader = Mock(spec=solid.IInput)
        reader.read.side_effect = ["Аврора", "ПАО"]
        factory = patterns.LegalEntityFamilyFactory(
            solid.NameValidator(), solid.LegalFormValidator()
        )
        creator = patterns.LegalEntityCreator(reader, factory)
        item = creator.create()
        self.assertEqual(item.get_info(), "ЮЛ: Аврора; форма: ПАО")


class TestApplication(unittest.TestCase):
    """Check the same console workflow with the new factories."""

    def test_app_creates_both_kinds(self) -> None:
        """The complete app reads both entity types and filters by А."""
        reader = Mock(spec=solid.IInput)
        reader.read.side_effect = ["1", "Альфа", "да", "2", "Бета", "ООО", "0"]
        output = Mock(spec=solid.IOutput)
        patterns.build_app(reader, output).run()
        output.write.assert_any_call("ИП: Альфа; счёт в банке: есть")
        shown_messages = [args.args[0] for args in output.write.call_args_list]
        self.assertNotIn("ЮЛ: Бета; форма: ООО", shown_messages)


if __name__ == "__main__":
    unittest.main()
