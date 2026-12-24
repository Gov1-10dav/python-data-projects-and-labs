from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable, Mapping
from pathlib import Path


class INameReader(ABC):
    """Define the interface for reading a counterparty name."""

    @abstractmethod
    def get_name(self) -> str:
        """Return the name without modifying the object.

        Returns:
            The current name as a string.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IBankAccountReader(ABC):
    """Define the interface for reading a bank account flag."""

    @abstractmethod
    def get_bank_account(self) -> bool:
        """Return the bank account flag.

        Returns:
            The validated Boolean account status.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class ILegalFormReader(ABC):
    """Define the interface for reading an organization legal form."""

    @abstractmethod
    def get_legal_form(self) -> str:
        """Return the legal form as a string.

        Returns:
            The normalized legal form string.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IInfoReader(ABC):
    """Define the interface for reading a formatted description."""

    @abstractmethod
    def get_info(self) -> str:
        """Return the entry description without writing it.

        Returns:
            The prepared description as a string.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IEntry(INameReader, IInfoReader):
    """Combine the name and formatted description reader interfaces."""


class INameValidator(ABC):
    """Define the interface for checking and normalizing a name."""

    @abstractmethod
    def validate(self, value: str) -> str:
        """Validate the given value and return the normalized result.

        Args:
            value: Value to validate and normalize.

        Returns:
            The stripped nonempty name.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IBankAccountValidator(ABC):
    """Define the interface for validating a bank account flag."""

    @abstractmethod
    def validate(self, value: bool) -> bool:
        """Validate the given value and return the normalized result.

        Args:
            value: Value to validate and normalize.

        Returns:
            The unchanged Boolean value.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class ILegalFormValidator(ABC):
    """Define the interface for normalizing a legal form."""

    @abstractmethod
    def validate(self, value: str) -> str:
        """Validate the given value and return the normalized result.

        Args:
            value: Value to validate and normalize.

        Returns:
            The uppercase legal form string.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IFormatter(ABC):
    """Define the interface for producing a text description."""

    @abstractmethod
    def format(self) -> str:
        """Return the formatted description without printing it.

        Returns:
            A formatted description of the entry.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IInput(ABC):
    """Define the interface for reading input text."""

    @abstractmethod
    def read(self, prompt: str) -> str:
        """Return text received from an input source.

        Args:
            prompt: Prompt passed to the input service.

        Returns:
            The input string.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IOutput(ABC):
    """Define the interface for writing output text."""

    @abstractmethod
    def write(self, message: str) -> None:
        """Send the message to an output destination.

        Args:
            message: Text message to write.

        Returns:
            None.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IYesNoParser(ABC):
    """Define the interface for parsing yes and no answers."""

    @abstractmethod
    def parse(self, answer: str) -> bool:
        """Convert a Russian yes/no answer into a Boolean value.

        Args:
            answer: User response expected to be a Russian yes/no string.

        Returns:
            True for yes and False for no.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IEntryCreator(ABC):
    """Define the interface for creating an entry from input."""

    @abstractmethod
    def create(self) -> IEntry:
        """Create and return an entry.

        Returns:
            The entry created by the injected factory.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IIndividualEntrepreneurFactory(ABC):
    """Define the interface for creating entrepreneur entries."""

    @abstractmethod
    def create(self, name: str, has_bank_account: bool) -> IEntry:
        """Create and return an entry.

        Args:
            name: Name of the individual entrepreneur.
            has_bank_account: Boolean flag indicating whether a bank account exists.

        Returns:
            A newly created entry implementing IEntry.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class ILegalEntityFactory(ABC):
    """Define the interface for creating legal entity entries."""

    @abstractmethod
    def create(self, name: str, legal_form: str) -> IEntry:
        """Create and return an entry.

        Args:
            name: Name of the legal entity.
            legal_form: Legal form of the organization (ООО, АО, or ПАО).

        Returns:
            A newly created entry implementing IEntry.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IEntryAdder(ABC):
    """Define the interface for adding entries to storage."""

    @abstractmethod
    def add(self, item: IEntry) -> None:
        """Store the provided entry.

        Args:
            item: Entry or information provider required by the method.

        Returns:
            None.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IEntryReader(ABC):
    """Define the interface for reading stored entries."""

    @abstractmethod
    def get_all(self) -> list[IEntry]:
        """Return a list of stored entries.

        Returns:
            A new list containing the stored entry references.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IEntryFilter(ABC):
    """Define the interface for selecting matching entries."""

    @abstractmethod
    def select(self, items: Iterable[IEntry]) -> list[IEntry]:
        """Return entries matching the filter criterion.

        Args:
            items: Iterable collection of entries implementing IEntry.

        Returns:
            A list of matching entries in their original order.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class IPresenter(ABC):
    """Define the interface for presenting an entry."""

    @abstractmethod
    def show(self, item: IInfoReader) -> None:
        """Pass an entry description to the output service.

        Args:
            item: Entry or information provider required by the method.

        Returns:
            None.

        Raises:
            NotImplementedError: If the abstract method body is invoked directly.
        """
        raise NotImplementedError


class NameValidator(INameValidator):
    """Validate names and remove surrounding whitespace."""

    def validate(self, value: str) -> str:
        """Validate the given value and return the normalized result.

        Args:
            value: Value to validate and normalize.

        Returns:
            The stripped nonempty name.

        Raises:
            TypeError: If the value is not a string.
            ValueError: If the stripped name is empty.
        """
        if not isinstance(value, str):
            raise TypeError("Название должно быть строкой")
        result = value.strip()
        if not result:
            raise ValueError("Название не должно быть пустым")
        return result


class BankAccountValidator(IBankAccountValidator):
    """Accept only Boolean bank account flags."""

    def validate(self, value: bool) -> bool:
        """Validate the given value and return the normalized result.

        Args:
            value: Value to validate and normalize.

        Returns:
            The unchanged Boolean value.

        Raises:
            TypeError: If the value is not exactly bool.
        """
        if type(value) is not bool:
            raise TypeError("Признак счёта должен иметь тип bool")
        return value


class LegalFormValidator(ILegalFormValidator):
    """Validate and normalize supported legal forms."""

    def validate(self, value: str) -> str:
        """Validate the given value and return the normalized result.

        Args:
            value: Value to validate and normalize.

        Returns:
            The uppercase legal form string.

        Raises:
            TypeError: If the value is not a string.
            ValueError: If the form is not ООО, АО, or ПАО.
        """
        if not isinstance(value, str):
            raise TypeError("Форма должна быть строкой")
        result = value.strip().upper()
        if result not in ("ООО", "АО", "ПАО"):
            raise ValueError("Допустимы только ООО, АО, ПАО")
        return result

class Counterparty(INameReader, ABC):
    """Store a validated counterparty name in a base model."""

    def __init__(self, name: str, validator: INameValidator) -> None:
        """Store the counterparty name using an injected validator.

        Args:
            name: Counterparty name or name provider, as required by the annotation.
            validator: Name validator implementing INameValidator.

        Returns:
            None.

        Raises:
            TypeError: If the name has an invalid type.
            ValueError: If the name is empty.

        Preconditions:
            The validator implements INameValidator.
        """
        self._name_validator = validator
        self.name = name

    @property
    def name(self) -> str:
        """Return the stored counterparty name.

        Returns:
            The stored validated name.
        """
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Validate and store the counterparty name.

        Args:
            value: Value to validate and normalize.

        Returns:
            None.

        Raises:
            TypeError: If the name is not a string.
            ValueError: If the stripped name is empty.
        """
        self._name = self._name_validator.validate(value)

    def get_name(self) -> str:
        """Return the name through the INameReader interface.

        Returns:
            The current name as a string.
        """
        return self.name


class IndividualEntrepreneur(Counterparty, IBankAccountReader):
    """Represent an entrepreneur and bank account status."""

    def __init__(
        self,
        name: str,
        has_bank_account: bool,
        name_validator: INameValidator,
        account_validator: IBankAccountValidator,
    ) -> None:
        """Create an entrepreneur and validate the provided data.

        Args:
            name: Counterparty name or name provider, as required by the annotation.
            has_bank_account: Boolean flag indicating whether a bank account exists.
            name_validator: Name validator implementing INameValidator.
            account_validator: Bank account flag validator implementing IBankAccountValidator.

        Returns:
            None.

        Raises:
            TypeError: If a field has an invalid type.
            ValueError: If the name is empty.
        """
        super().__init__(name, name_validator)
        self._account_validator = account_validator
        self.has_bank_account = has_bank_account

    @property
    def has_bank_account(self) -> bool:
        """Return the bank account flag.

        Returns:
            The validated Boolean account status.
        """
        return self._has_bank_account

    @has_bank_account.setter
    def has_bank_account(self, value: bool) -> None:
        """Validate and store the bank account flag.

        Args:
            value: Value to validate and normalize.

        Returns:
            None.

        Raises:
            TypeError: If the value is not exactly bool.
        """
        self._has_bank_account = self._account_validator.validate(value)

    def get_bank_account(self) -> bool:
        """Return the Boolean bank account flag.

        Returns:
            The validated Boolean account status.
        """
        return self.has_bank_account


class LegalEntity(Counterparty, ILegalFormReader):
    """Represent a legal entity with a validated legal form."""

    def __init__(
        self,
        name: str,
        legal_form: str,
        name_validator: INameValidator,
        form_validator: ILegalFormValidator,
    ) -> None:
        """Create a legal entity and validate its fields.

        Args:
            name: Counterparty name or name provider, as required by the annotation.
            legal_form: Legal form of the organization (ООО, АО, or ПАО).
            name_validator: Name validator implementing INameValidator.
            form_validator: Legal form validator implementing ILegalFormValidator.

        Returns:
            None.

        Raises:
            TypeError: If a field has an invalid type.
            ValueError: If the name or legal form is invalid.
        """
        super().__init__(name, name_validator)
        self._form_validator = form_validator
        self.legal_form = legal_form

    @property
    def legal_form(self) -> str:
        """Return the stored legal form.

        Returns:
            The normalized legal form.
        """
        return self._legal_form

    @legal_form.setter
    def legal_form(self, value: str) -> None:
        """Validate and store the legal form.

        Args:
            value: Value to validate and normalize.

        Returns:
            None.

        Raises:
            TypeError: If the value is not a string.
            ValueError: If the form is unsupported.
        """
        self._legal_form = self._form_validator.validate(value)

    def get_legal_form(self) -> str:
        """Return the normalized legal form.

        Returns:
            The normalized legal form string.
        """
        return self.legal_form

class IndividualEntrepreneurFormatter(IFormatter):
    """Format entrepreneur information without performing output."""

    def __init__(self, name: INameReader, account: IBankAccountReader) -> None:
        """Store the name and bank account providers.

        Args:
            name: Provider implementing INameReader.
            account: Provider implementing IBankAccountReader.

        Returns:
            None.
        """
        self._name = name
        self._account = account

    def format(self) -> str:
        """Return the entrepreneur name and account status as text.

        Returns:
            A formatted description of the entry.
        """
        state = "есть" if self._account.get_bank_account() else "нет"
        return f"ИП: {self._name.get_name()}; счёт в банке: {state}"


class LegalEntityFormatter(IFormatter):
    """Format legal entity information without modifying the model."""

    def __init__(self, name: INameReader, form: ILegalFormReader) -> None:
        """Store the name and legal form providers.

        Args:
            name: Provider implementing INameReader.
            form: Provider implementing ILegalFormReader.

        Returns:
            None.
        """
        self._name = name
        self._form = form

    def format(self) -> str:
        """Return the legal entity name and form as text.

        Returns:
            A formatted description of the entry.
        """
        return f"ЮЛ: {self._name.get_name()}; форма: {self._form.get_legal_form()}"


class CounterpartyEntry(IEntry):
    """Combine a name provider and a separate text formatter."""

    def __init__(self, name_reader: INameReader, formatter: IFormatter) -> None:
        """Store the name provider and its matching formatter.

        Args:
            name_reader: Provider implementing INameReader.
            formatter: Formatter implementing IFormatter for the same model.

        Returns:
            None.

        Preconditions:
            The formatter describes the same model as the name provider.
        """
        self._name_reader = name_reader
        self._formatter = formatter

    def get_name(self) -> str:
        """Delegate name retrieval to the name provider.

        Returns:
            The current name as a string.
        """
        return self._name_reader.get_name()

    def get_info(self) -> str:
        """Delegate formatting to the injected formatter.

        Returns:
            The prepared description as a string.
        """
        return self._formatter.format()

class IndividualEntrepreneurFactory(IIndividualEntrepreneurFactory):
    """Build an entrepreneur model and its formatted entry."""

    def __init__(
        self,
        name_validator: INameValidator,
        account_validator: IBankAccountValidator,
    ) -> None:
        """Store validators used to construct entrepreneurs.

        Args:
            name_validator: Name validator implementing INameValidator.
            account_validator: Bank account flag validator implementing IBankAccountValidator.

        Returns:
            None.
        """
        self._name_validator = name_validator
        self._account_validator = account_validator

    def create(self, name: str, has_bank_account: bool) -> IEntry:
        """Create an entrepreneur together with its formatter.

        Args:
            name: Name of the individual entrepreneur.
            has_bank_account: Boolean flag indicating whether a bank account exists.

        Returns:
            A newly created entry implementing IEntry.

        Raises:
            TypeError: If a field has an invalid type.
            ValueError: If the name is empty.
        """
        model = IndividualEntrepreneur(
            name, has_bank_account, self._name_validator, self._account_validator
        )
        formatter = IndividualEntrepreneurFormatter(model, model)
        return CounterpartyEntry(model, formatter)


class LegalEntityFactory(ILegalEntityFactory):
    """Build a legal entity model and its formatted entry."""

    def __init__(
        self, name_validator: INameValidator, form_validator: ILegalFormValidator
    ) -> None:
        """Store validators used to construct legal entities.

        Args:
            name_validator: Name validator implementing INameValidator.
            form_validator: Legal form validator implementing ILegalFormValidator.

        Returns:
            None.
        """
        self._name_validator = name_validator
        self._form_validator = form_validator

    def create(self, name: str, legal_form: str) -> IEntry:
        """Create a legal entity together with its formatter.

        Args:
            name: Name of the legal entity.
            legal_form: Legal form of the organization (ООО, АО, or ПАО).

        Returns:
            A newly created entry implementing IEntry.

        Raises:
            TypeError: If a field has an invalid type.
            ValueError: If the name or form is invalid.
        """
        model = LegalEntity(name, legal_form, self._name_validator, self._form_validator)
        formatter = LegalEntityFormatter(model, model)
        return CounterpartyEntry(model, formatter)

class ConsoleInput(IInput):
    """Read text from the standard console input."""

    def read(self, prompt: str) -> str:
        """Read a line of text from the input source.

        Args:
            prompt: Prompt passed to the input service.

        Returns:
            The input string.

        Raises:
            EOFError: If the input stream closes.
            KeyboardInterrupt: If input is interrupted.
        """
        return input(prompt)


class ConsoleOutput(IOutput):
    """Write text to the standard console output."""

    def write(self, message: str) -> None:
        """Write the provided message to the output destination.

        Args:
            message: Text message to write.

        Returns:
            None.
        """
        print(message)


class FileOutput(IOutput):
    """Append output messages to a UTF-8 text file."""

    def __init__(self, path: Path) -> None:
        """Remember the destination file path.

        Args:
            path: Path to the output file.

        Returns:
            None.

        Preconditions:
            The parent directory exists and is writable when write() is called.
        """
        self._path = path

    def write(self, message: str) -> None:
        """Append the message followed by a newline to the file.

        Args:
            message: Text message to write.

        Returns:
            None.

        Raises:
            OSError: If the path cannot be written.
        """
        with self._path.open("a", encoding="utf-8") as file:
            file.write(message + "\n")


class YesNoParser(IYesNoParser):
    """Convert Russian yes and no answers to Boolean values."""

    def parse(self, answer: str) -> bool:
        """Convert a Russian yes/no answer into a Boolean value.

        Args:
            answer: User response expected to be a Russian yes/no string.

        Returns:
            True for yes and False for no.

        Raises:
            TypeError: If the answer is not a string.
            ValueError: If the answer is neither yes nor no.
        """
        if not isinstance(answer, str):
            raise TypeError("Ответ должен быть строкой")
        normalized = answer.strip().casefold()
        if normalized == "да":
            return True
        if normalized == "нет":
            return False
        raise ValueError("Введите «да» или «нет»")


class IndividualEntrepreneurCreator(IEntryCreator):
    """Read entrepreneur details and delegate creation to a factory."""

    def __init__(
        self,
        reader: IInput,
        answer_parser: IYesNoParser,
        factory: IIndividualEntrepreneurFactory,
    ) -> None:
        """Store input, parser, and factory dependencies.

        Args:
            reader: Input service implementing IInput.
            answer_parser: Parser implementing IYesNoParser.
            factory: Factory implementing the relevant entry factory interface.

        Returns:
            None.
        """
        self._reader = reader
        self._parser = answer_parser
        self._factory = factory

    def create(self) -> IEntry:
        """Read an entrepreneur name and account flag, then create an entry.

        Returns:
            The entry created by the injected factory.

        Raises:
            EOFError: If the input stream closes.
            TypeError: If the input type is invalid.
            ValueError: If the entered data is invalid.
        """
        name = self._reader.read("Название ИП: ")
        answer = self._reader.read("Есть банковский счёт (да/нет)? ")
        return self._factory.create(name, self._parser.parse(answer))


class LegalEntityCreator(IEntryCreator):
    """Read legal entity details and delegate creation to a factory."""

    def __init__(self, reader: IInput, factory: ILegalEntityFactory) -> None:
        """Store input and factory dependencies.

        Args:
            reader: Input service implementing IInput.
            factory: Factory implementing the relevant entry factory interface.

        Returns:
            None.
        """
        self._reader = reader
        self._factory = factory

    def create(self) -> IEntry:
        """Read the legal entity name and legal form, then create an entry.

        Returns:
            The entry created by the injected factory.

        Raises:
            EOFError: If the input stream closes.
            TypeError: If the input type is invalid.
            ValueError: If the entered data is invalid.
        """
        name = self._reader.read("Название юридического лица: ")
        form = self._reader.read("Форма (ООО/АО/ПАО): ")
        return self._factory.create(name, form)


class MemoryCounterpartyRepository(IEntryAdder, IEntryReader):
    """Store entries in memory and expose reading and writing separately."""

    def __init__(self) -> None:
        """Initialize an empty in-memory entry list.

        Returns:
            None.
        """
        self._items: list[IEntry] = []

    def add(self, item: IEntry) -> None:
        """Append an entry to the repository.

        Args:
            item: Entry or information provider required by the method.

        Returns:
            None.

        Preconditions:
            The item implements IEntry; this is not checked at runtime.
        """
        self._items.append(item)

    def get_all(self) -> list[IEntry]:
        """Return a copy of the stored entry list.

        Returns:
            A new list containing the stored entry references.
        """
        return list(self._items)


class NameStartsWithFilter(IEntryFilter):
    """Select entries whose names start with the specified prefix."""

    def __init__(self, prefix: str) -> None:
        """Validate and normalize the matching prefix.

        Args:
            prefix: Nonempty case-insensitive name prefix.

        Returns:
            None.

        Raises:
            TypeError: If the prefix is not a string.
            ValueError: If the stripped prefix is empty.
        """
        if not isinstance(prefix, str):
            raise TypeError("Префикс должен быть строкой")
        self._prefix = prefix.strip().casefold()
        if not self._prefix:
            raise ValueError("Префикс не должен быть пустым")

    def select(self, items: Iterable[IEntry]) -> list[IEntry]:
        """Return entries whose names match the configured prefix.

        Args:
            items: Iterable collection of entries implementing IEntry.

        Returns:
            A list of matching entries in their original order.

        Preconditions:
            Every item provides get_name() returning a string.
        """
        return [item for item in items if item.get_name().casefold().startswith(self._prefix)]


class CounterpartyPresenter(IPresenter):
    """Send formatted entries to an injected output service."""

    def __init__(self, output: IOutput) -> None:
        """Store the output dependency.

        Args:
            output: Output service implementing IOutput, or None to use the console.

        Returns:
            None.
        """
        self._output = output

    def show(self, item: IInfoReader) -> None:
        """Pass an entry description to the output service.

        Args:
            item: Entry or information provider required by the method.

        Returns:
            None.
        """
        self._output.write(item.get_info())

class CounterpartyConsoleApp:
    """Coordinate the menu, creation, storage, filtering, and output."""

    def __init__(
        self,
        reader: IInput,
        output: IOutput,
        menu: Mapping[str, tuple[str, IEntryCreator]],
        adder: IEntryAdder,
        source: IEntryReader,
        selector: IEntryFilter,
        presenter: IPresenter,
    ) -> None:
        """Store all interfaces required to run the console menu.

        Args:
            reader: Input service implementing IInput.
            output: Output service implementing IOutput, or None to use the console.
            menu: Mapping of choice keys to labels and entry creators.
            adder: Repository service implementing IEntryAdder.
            source: Repository service implementing IEntryReader.
            selector: Selection service implementing IEntryFilter.
            presenter: Presentation service implementing IPresenter.

        Returns:
            None.

        Preconditions:
            The key "0" is reserved for exit and dependencies implement their interfaces.
        """
        self._reader = reader
        self._output = output
        self._menu = dict(menu)
        self._adder = adder
        self._source = source
        self._selector = selector
        self._presenter = presenter

    def show_results(self) -> None:
        """Select and display matching entries.

        Returns:
            None.
        """
        matches = self._selector.select(self._source.get_all())
        self._output.write("\nКонтрагенты на букву «А»:")
        if not matches:
            self._output.write("Подходящих контрагентов нет.")
        for item in matches:
            self._presenter.show(item)

    def run(self) -> None:
        """Read and process menu options until the exit command.

        Returns:
            None.
        """
        while True:
            self._output.write("\n=== Контрагенты ===")
            for key, (label, _) in self._menu.items():
                self._output.write(f"{key} — {label}")
            self._output.write("0 — завершить ввод и показать результат")
            try:
                choice = self._reader.read("Выбор: ").strip()
                if choice == "0":
                    break
                option = self._menu.get(choice)
                if option is None:
                    self._output.write("Ошибка: выберите доступный пункт меню.")
                    continue
                _, creator = option
                item = creator.create()
                self._adder.add(item)
                self._output.write("Контрагент добавлен.")
            except (TypeError, ValueError) as error:
                self._output.write(f"Ошибка: {error}")
            except (EOFError, KeyboardInterrupt):
                self._output.write("Ввод завершён пользователем.")
                break
        self.show_results()


def build_app(reader: IInput | None = None, output: IOutput | None = None) -> CounterpartyConsoleApp:
    """Construct and connect the application components.

    Args:
        reader: Input service; None uses ConsoleInput in build_app().
        output: Output service implementing IOutput, or None to use the console.

    Returns:
        A configured CounterpartyConsoleApp instance.

    Preconditions:
        Any supplied reader and output objects implement their declared interfaces.
    """
    input_service = reader if reader is not None else ConsoleInput()
    output_service = output if output is not None else ConsoleOutput()
    name_validator = NameValidator()
    account_validator = BankAccountValidator()
    form_validator = LegalFormValidator()
    ip_factory = IndividualEntrepreneurFactory(name_validator, account_validator)
    entity_factory = LegalEntityFactory(name_validator, form_validator)
    options: dict[str, tuple[str, IEntryCreator]] = {
        "1": ("Добавить ИП", IndividualEntrepreneurCreator(input_service, YesNoParser(), ip_factory)),
        "2": ("Добавить юридическое лицо", LegalEntityCreator(input_service, entity_factory)),
    }
    repository = MemoryCounterpartyRepository()
    selector = NameStartsWithFilter("А")
    presenter = CounterpartyPresenter(output_service)
    return CounterpartyConsoleApp(
        input_service, output_service, options, repository, repository, selector, presenter
    )


def main() -> None:
    """Build and run the console application.

    Returns:
        None.
    """
    build_app().run()


if __name__ == "__main__":
    main()
