from __future__ import annotations

from abc import ABC, abstractmethod

import solid


# ABSTRACT FACTORY
class IEntryFamilyFactory(ABC):
    """Declare operations for creating a model and its formatter."""

    @abstractmethod
    def create_model(self, name: str, details: str) -> solid.Counterparty:
        """Create a validated counterparty model.

        Args:
            name: Name entered by the user.
            details: A type-specific value entered by the user.

        Returns:
            A newly created counterparty model.
        """
        raise NotImplementedError

    @abstractmethod
    def create_formatter(self, model: solid.Counterparty) -> solid.IFormatter:
        """Create a formatter belonging to the same model family.

        Args:
            model: Model to describe.

        Returns:
            A formatter compatible with the model.
        """
        raise NotImplementedError


class EntrepreneurFamilyFactory(IEntryFamilyFactory):
    """Create an entrepreneur model and its matching formatter."""

    def __init__(
        self,
        name_validator: solid.INameValidator,
        account_validator: solid.IBankAccountValidator,
        yes_no_parser: solid.IYesNoParser,
    ) -> None:
        """Store dependencies used to build entrepreneur products.

        Args:
            name_validator: Service validating counterparty names.
            account_validator: Service validating Boolean account flags.
            yes_no_parser: Service converting a yes/no answer to bool.
        """
        self._name_validator = name_validator
        self._account_validator = account_validator
        self._yes_no_parser = yes_no_parser

    def create_model(self, name: str, details: str) -> solid.Counterparty:
        """Create an entrepreneur from a name and yes/no answer.

        Args:
            name: Entrepreneur name.
            details: Answer stating whether a bank account exists.

        Returns:
            A validated IndividualEntrepreneur model.

        Raises:
            TypeError: If the supplied values have invalid types.
            ValueError: If the name or answer is invalid.
        """
        has_account = self._yes_no_parser.parse(details)
        return solid.IndividualEntrepreneur(
            name, has_account, self._name_validator, self._account_validator
        )

    def create_formatter(self, model: solid.Counterparty) -> solid.IFormatter:
        """Create an entrepreneur formatter for the supplied model.

        Args:
            model: Entrepreneur model to format.

        Returns:
            The matching entrepreneur formatter.

        Raises:
            TypeError: If the model lacks the bank-account interface.
        """
        if not isinstance(model, solid.IBankAccountReader):
            raise TypeError("Ожидалась модель ИП")
        return solid.IndividualEntrepreneurFormatter(model, model)

# FABRIC
class LegalEntityFamilyFactory(IEntryFamilyFactory):
    """Create a legal entity model and its matching formatter."""

    def __init__(
        self,
        name_validator: solid.INameValidator,
        form_validator: solid.ILegalFormValidator,
    ) -> None:
        """Store dependencies used to build legal-entity products.

        Args:
            name_validator: Service validating counterparty names.
            form_validator: Service validating the legal form.
        """
        self._name_validator = name_validator
        self._form_validator = form_validator

    def create_model(self, name: str, details: str) -> solid.Counterparty:
        """Create a legal entity from a name and legal form.

        Args:
            name: Organization name.
            details: Legal form, such as ООО, АО, or ПАО.

        Returns:
            A validated LegalEntity model.

        Raises:
            TypeError: If the supplied values have invalid types.
            ValueError: If the name or legal form is invalid.
        """
        return solid.LegalEntity(
            name, details, self._name_validator, self._form_validator
        )

    def create_formatter(self, model: solid.Counterparty) -> solid.IFormatter:
        """Create a legal-entity formatter for the supplied model.

        Args:
            model: Legal entity model to format.

        Returns:
            The matching legal-entity formatter.

        Raises:
            TypeError: If the model lacks the legal-form interface.
        """
        if not isinstance(model, solid.ILegalFormReader):
            raise TypeError("Ожидалась модель юридического лица")
        return solid.LegalEntityFormatter(model, model)


# FACTORYZ METHOD
class BaseEntryCreator(solid.IEntryCreator, ABC):
    """Create a complete entry using an overridable factory method."""

    def __init__(
        self, reader: solid.IInput, family_factory: IEntryFamilyFactory
    ) -> None:
        """Store the input service and an abstract factory.

        Args:
            reader: Input source implementing IInput.
            family_factory: Factory creating a model and its formatter.
        """
        self._reader = reader
        self._family_factory = family_factory

    @abstractmethod
    def factory_method(self) -> solid.Counterparty:
        """Create the particular model selected by the subclass.

        Returns:
            A model created from user input.
        """
        raise NotImplementedError

    def create_model(self) -> solid.Counterparty:
        """Create a model through the subclass factory method.

        Returns:
            A newly created counterparty model.
        """
        return self.factory_method()

    def create(self) -> solid.IEntry:
        """Assemble the model and matching formatter into an entry.

        Returns:
            An IEntry with a validated model and matching formatter.

        Raises:
            EOFError: If user input ends.
            TypeError: If input data is of an invalid type.
            ValueError: If user input is not valid.
        """
        model = self.create_model()  # Calls the subclass factory method.
        formatter = self._family_factory.create_formatter(model)
        return solid.CounterpartyEntry(model, formatter)

# Factoryz
class EntrepreneurCreator(BaseEntryCreator):
    """Read entrepreneur details and create its specific model."""

    def factory_method(self) -> solid.Counterparty:
        """Read and construct an entrepreneur model.

        Returns:
            A validated entrepreneur model.

        Raises:
            EOFError: If input ends.
            TypeError: If input has an invalid type.
            ValueError: If input contains invalid values.
        """
        name = self._reader.read("Название ИП: ")
        details = self._reader.read("Есть банковский счёт (да/нет)? ")
        return self._family_factory.create_model(name, details)

# Factoryz
class LegalEntityCreator(BaseEntryCreator):
    """Read legal-entity details and create its specific model."""

    def factory_method(self) -> solid.Counterparty:
        """Read and construct a legal-entity model.

        Returns:
            A validated legal-entity model.

        Raises:
            EOFError: If input ends.
            TypeError: If input has an invalid type.
            ValueError: If input contains invalid values.
        """
        name = self._reader.read("Название юридического лица: ")
        details = self._reader.read("Форма (ООО/АО/ПАО): ")
        return self._family_factory.create_model(name, details)


def build_app(
    reader: solid.IInput | None = None,
    output: solid.IOutput | None = None,
) -> solid.CounterpartyConsoleApp:
    """Build the original console app with pattern-based creators.

    Args:
        reader: Optional input source; console input is used by default.
        output: Optional output destination; console output is used by default.

    Returns:
        A counterparty application configured with both patterns.
    """
    input_service = reader if reader is not None else solid.ConsoleInput()
    output_service = output if output is not None else solid.ConsoleOutput()
    name_validator = solid.NameValidator()
# fabric
    entrepreneur_factory = EntrepreneurFamilyFactory(
        name_validator, solid.BankAccountValidator(), solid.YesNoParser()
    )
    legal_factory = LegalEntityFamilyFactory(name_validator, solid.LegalFormValidator())

    # Each new counterparty kind adds a family factory and one menu entry.
    options: dict[str, tuple[str, solid.IEntryCreator]] = {
        "1": ("Добавить ИП", EntrepreneurCreator(input_service, entrepreneur_factory)),
        "2": ("Добавить юридическое лицо", LegalEntityCreator(input_service, legal_factory)),
    }

    repository = solid.MemoryCounterpartyRepository()
    return solid.CounterpartyConsoleApp(
        input_service,
        output_service,
        options,
        repository,
        repository,
        solid.NameStartsWithFilter("А"),
        solid.CounterpartyPresenter(output_service),
    )


def main() -> None:
    """Start the extended variant 18 application."""
    build_app().run()


if __name__ == "__main__":
    main()
