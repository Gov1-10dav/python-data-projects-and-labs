"""Variant 18: data storage and patterns without input/output logic."""

from __future__ import annotations

import copy
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from collections.abc import Iterator
from pathlib import Path
from typing import TextIO

import solid
import patterns

COLORS = ("black", "white", "red", "green", "blue", "yellow", "cyan", "magenta")


# 2.6 FLYWEIGHT: nodes with the same color share one immut  able style object.
@dataclass(frozen=True)
class Background:
    """Hold an immutable background color shared by nodes."""
    color: str

# Flyweight
class BackgroundFactory:
    """Reuse one Background object for each color."""

    def __init__(self) -> None:
        """Start with an empty color cache."""
        self._cache: dict[str, Background] = {}

    def get(self, color: str) -> Background:
        """Return the shared background for a supported color.

        Args:
            color: Name of a supported background color.

        Returns:
            A cached Background instance.

        Raises:
            ValueError: If the color is unsupported.
        """
        if color not in COLORS:
            raise ValueError("Неизвестный цвет")
        if color not in self._cache:
            self._cache[color] = Background(color)
        return self._cache[color]


# 2.6 COMPOSITE
@dataclass
class Entry:
    """Represent one counterparty leaf in the folder tree."""
    id: int
    model: solid.Counterparty
    background: Background
    locked: bool = False

    @property
    def name(self) -> str:
        """Return the counterparty name.

        Returns:
            The current model name.
        """
        return self.model.name

# Composite
@dataclass
class Folder:
    """Represent a folder that can contain entries and subfolders."""
    id: int
    name: str
    background: Background
    locked: bool = False
    children: list[Folder | Entry] = field(default_factory=list)


Node = Folder | Entry


def iter_nodes(root: Node) -> Iterator[Node]:
    """Yield a node and its descendants.

    Args:
        root: Starting node of a subtree.

    Yields:
        Every descendant, including root.
    """
    yield root
    if isinstance(root, Folder):
        for child in root.children:
            yield from iter_nodes(child)


# 2.6 PROXY: every modification checks access before reaching the actual object.
class ProtectionProxy:
    """Allow edits only when the target and its ancestors are unlocked."""

    def __init__(self, node: Node, ancestor_locked: bool = False) -> None:
        """Store a protected node and its parent-lock state.

        Args:
            node: The real object being protected.
            ancestor_locked: Whether a parent folder is locked.
        """
        self._node = node
        self._ancestor_locked = ancestor_locked

    def check(self, deleting: bool = False) -> None:
        """Reject modifications of locked nodes.

        Args:
            deleting: Also check all descendants when removing a folder.

        Raises:
            PermissionError: If a protected node would be modified.
        """
        if self._ancestor_locked or self._node.locked:
            raise PermissionError("Объект или родительская папка заблокированы")
        if deleting and any(node.locked for node in iter_nodes(self._node)):
            raise PermissionError("В папке есть заблокированные объекты")

    def update(self, name: str | None, detail: str | None) -> None:
        """Validate and change a folder or counterparty.

        Args:
            name: New name, or None to keep it.
            detail: Account answer or legal form, or None to keep it.
        """
        self.check()
        node = self._node
        clean_name = solid.NameValidator().validate(name) if name is not None else None
        if isinstance(node, Folder):
            if detail is not None:
                raise ValueError("У папки нет дополнительного поля")
            if clean_name is not None:
                node.name = clean_name
        elif isinstance(node.model, solid.IndividualEntrepreneur):
            value = solid.YesNoParser().parse(detail) if detail is not None else None
            if clean_name is not None:
                node.model.name = clean_name
            if value is not None:
                node.model.has_bank_account = value
        else:
            form = solid.LegalFormValidator().validate(detail) if detail is not None else None
            if clean_name is not None:
                node.model.name = clean_name
            if form is not None:
                node.model.legal_form = form


# Base repository plus two independent logging DECORATORS.
class IRepository(ABC):
    """Define storage operations used by the application."""

    @abstractmethod
    def get_root(self) -> Folder:
        """Return the root folder.

        Returns:
            Root Folder of the repository.
        """

    @abstractmethod
    def get(self, node_id: int) -> Node:
        """Find a node by ID.

        Args:
            node_id: Identifier of an existing node.

        Returns:
            The requested Folder or Entry.
        """

    @abstractmethod
    def add(self, parent_id: int, node: Node) -> None:
        """Add a node to a folder.

        Args:
            parent_id: Destination folder identifier.
            node: Node to store.
        """

    @abstractmethod
    def edit(self, node_id: int, name: str | None, detail: str | None) -> None:
        """Update an existing node.

        Args:
            node_id: Identifier of the target node.
            name: Optional new name.
            detail: Optional account answer or legal form.
        """

    @abstractmethod
    def remove(self, node_id: int) -> None:
        """Remove a node from the tree.

        Args:
            node_id: Identifier of the node to remove.
        """

    @abstractmethod
    def set_locked(self, node_id: int, locked: bool) -> None:
        """Change the read-only flag.

        Args:
            node_id: Identifier of the node.
            locked: Whether the node must be protected.
        """


class TreeRepository(IRepository):
    """Keep all counterparties in a nested in-memory tree."""

    def __init__(self, root: Folder) -> None:
        """Store the tree root.

        Args:
            root: Root folder of the repository.
        """
        self._root = root

    def get_root(self) -> Folder:
        """Return the repository root.

        Returns:
            Root Folder.
        """
        return self._root

    def _find(self, node_id: int) -> tuple[Node, Folder | None, bool]:
        """Locate a node together with its parent and ancestor-lock state.

        Args:
            node_id: Identifier of a node.

        Returns:
            Node, parent folder, and whether an ancestor is locked.

        Raises:
            ValueError: If the identifier is unknown.
        """
        def visit(folder: Folder, parent: Folder | None, ancestor_locked: bool) -> tuple[Node, Folder | None, bool] | None:
            """Search a subtree while tracking parent lock status."""
            if folder.id == node_id:
                return folder, parent, ancestor_locked
            for child in folder.children:
                if child.id == node_id:
                    return child, folder, (ancestor_locked or folder.locked)
                if isinstance(child, Folder):
                    result = visit(child, folder, ancestor_locked or folder.locked)
                    if result is not None:
                        return result
            return None

        result = visit(self._root, None, False)
        if result is None:
            raise ValueError(f"Объект №{node_id} не найден")
        return result

    def get(self, node_id: int) -> Node:
        """Find a node by ID.

        Args:
            node_id: Node identifier.

        Returns:
            Existing folder or counterparty.
        """
        return self._find(node_id)[0]

    def add(self, parent_id: int, node: Node) -> None:
        """Add a new node to an unlocked folder.

        Args:
            parent_id: Identifier of the destination folder.
            node: New folder or counterparty.

        Raises:
            ValueError: If the parent is not a folder.
            PermissionError: If the parent cannot be changed.
        """
        parent, _, ancestor_locked = self._find(parent_id)
        if not isinstance(parent, Folder):
            raise ValueError("Нужен номер папки, а не контрагента")
        ProtectionProxy(parent, ancestor_locked).check()
        if any(existing.id == node.id for existing in iter_nodes(self._root)):
            raise ValueError("Номер уже используется")
        parent.children.append(node)

    def edit(self, node_id: int, name: str | None, detail: str | None) -> None:
        """Change a node through the protection proxy.

        Args:
            node_id: Identifier of the modified node.
            name: New name, or None.
            detail: Additional field value, or None.
        """
        node, _, ancestor_locked = self._find(node_id)
        ProtectionProxy(node, ancestor_locked).update(name, detail)

    def remove(self, node_id: int) -> None:
        """Remove an unlocked node, including its subtree.

        Args:
            node_id: Identifier of the deleted node.

        Raises:
            PermissionError: If the node or a descendant is protected.
        """
        node, parent, ancestor_locked = self._find(node_id)
        if parent is None:
            raise ValueError("Корневую папку удалять нельзя")
        ProtectionProxy(node, ancestor_locked).check(deleting=True)
        parent.children.remove(node)

    def set_locked(self, node_id: int, locked: bool) -> None:
        """Set or clear the node's read-only flag.

        Args:
            node_id: Identifier of the target node.
            locked: New lock status.
        """
        node, parent, ancestor_locked = self._find(node_id)
        if parent is None:
            raise ValueError("Нельзя блокировать корневую папку")
        if ancestor_locked:
            raise PermissionError("Сначала разблокируйте родительскую папку")
        node.locked = locked

# Decorator
class RepositoryDecorator(IRepository):
    """Forward repository operations and report successful changes."""

    def __init__(self, repository: IRepository) -> None:
        """Store the decorated repository.

        Args:
            repository: Another repository implementing IRepository.
        """
        self._repository = repository

    def get_root(self) -> Folder:
        """Return the wrapped repository's root.

        Returns:
            Root folder.
        """
        return self._repository.get_root()

    def get(self, node_id: int) -> Node:
        """Delegate a lookup.

        Args:
            node_id: Node identifier.

        Returns:
            The matching node.
        """
        return self._repository.get(node_id)

    def _record(self, action: str, node_id: int) -> None:
        """Record an operation; subclasses customize output.

        Args:
            action: Storage operation name.
            node_id: Affected node identifier.
        """
        pass

    def add(self, parent_id: int, node: Node) -> None:
        """Add and log a node.

        Args:
            parent_id: Destination folder ID.
            node: New node.
        """
        self._repository.add(parent_id, node)
        self._record("add", node.id)

    def edit(self, node_id: int, name: str | None, detail: str | None) -> None:
        """Edit and log a node.

        Args:
            node_id: Target ID.
            name: Optional new name.
            detail: Optional new details.
        """
        self._repository.edit(node_id, name, detail)
        self._record("edit", node_id)

    def remove(self, node_id: int) -> None:
        """Delete and log a node.

        Args:
            node_id: Target ID.
        """
        self._repository.remove(node_id)
        self._record("remove", node_id)

    def set_locked(self, node_id: int, locked: bool) -> None:
        """Change and log a lock status.

        Args:
            node_id: Target ID.
            locked: New lock status.
        """
        self._repository.set_locked(node_id, locked)
        self._record("lock" if locked else "unlock", node_id)

# Decorator
class TextLogRepository(RepositoryDecorator):
    """Log successful changes to a plain text file."""

    def __init__(self, repository: IRepository, path: str) -> None:
        """Store the log destination.

        Args:
            repository: Repository to decorate.
            path: Output file path.
        """
        super().__init__(repository)
        self._path = Path(path)

    def _record(self, action: str, node_id: int) -> None:
        """Append one readable log line.

        Args:
            action: Operation name.
            node_id: Affected object ID.
        """
        with self._path.open("a", encoding="utf-8") as stream:
            stream.write(f"{action}: id={node_id}\n")

# Decorator
class JsonLogRepository(RepositoryDecorator):
    """Log successful changes to a JSON array file."""

    def __init__(self, repository: IRepository, path: str) -> None:
        """Store the JSON log destination.

        Args:
            repository: Repository to decorate.
            path: Output file path.
        """
        super().__init__(repository)
        self._path = Path(path)

    def _record(self, action: str, node_id: int) -> None:
        """Append an event to the JSON array.

        Args:
            action: Operation name.
            node_id: Affected object ID.
        """
        if self._path.exists():
            with self._path.open("r", encoding="utf-8") as stream:
                events = json.load(stream)
        else:
            events = []
        events.append({"action": action, "id": node_id})
        with self._path.open("w", encoding="utf-8") as stream:
            json.dump(events, stream, ensure_ascii=False, indent=2)


# 2.5 LAZY INITIALIZATION: the file handle is opened on first read/write.
class LazyJsonDatabase:
    """Defer opening a JSON file and keep its handle until close()."""

    def __init__(self, mode: str = "memory", path: str | None = None) -> None:
        """Choose a persistence mode without opening any files.

        Args:
            mode: One of memory, new, existing.
            path: Filename for new or existing database modes.
        """
        if mode not in ("memory", "new", "existing"):
            raise ValueError("Неизвестный режим базы данных")
        if mode != "memory" and (not path or not path.strip()):
            raise ValueError("Введите имя файла")
        self.mode = mode
        self.path = path
        self._stream: TextIO | None = None

    @property
    def is_open(self) -> bool:
        """Report whether the file has been opened.

        Returns:
            True when a file handle is currently active.
        """
        return self._stream is not None

    def _open(self) -> None:
        """Open the selected database only on first access."""
        if self.mode == "memory" or self._stream is not None:
            return
        assert self.path is not None
        path = Path(self.path)
        if self.mode == "new":
            self._stream = path.open("x+", encoding="utf-8")
            json.dump({"id": 0, "name": "Все контрагенты", "color": "white", "locked": False, "kind": "folder", "children": []}, self._stream, ensure_ascii=False)
            self._stream.flush()
        else:
            self._stream = path.open("r+", encoding="utf-8")

    def read(self) -> dict | None:
        """Read JSON from the selected database.

        Returns:
            Parsed data, or None in memory mode.

        Raises:
            OSError: If the file cannot be opened.
            ValueError: If JSON data is invalid.
        """
        if self.mode == "memory":
            return None
        self._open()
        assert self._stream is not None
        self._stream.seek(0)
        return json.load(self._stream)

    def write(self, data: dict) -> None:
        """Overwrite the contents without closing the file.

        Args:
            data: JSON-compatible repository data.
        """
        if self.mode == "memory":
            return
        self._open()
        assert self._stream is not None
        self._stream.seek(0)
        json.dump(data, self._stream, ensure_ascii=False, indent=2)
        self._stream.truncate()
        self._stream.flush()

    def close(self) -> None:
        """Close the file handle explicitly and continue in memory mode."""
        if self._stream is not None:
            self._stream.close()
            self._stream = None
        self.mode = "memory"


# 2.5 PROTOTYPE: copy an existing model instead of entering all fields again.
class CounterpartyPrototype:
    """Clone a validated counterparty independently of its original."""

    def clone(self, model: solid.Counterparty, name: str | None, detail: str | None) -> solid.Counterparty:
        """Copy a model and optionally change its fields.

        Args:
            model: Original entrepreneur or legal entity.
            name: Optional new name.
            detail: Optional account answer or legal form.

        Returns:
            An independent counterparty object.
        """
        duplicate = copy.copy(model)
        if name is not None:
            duplicate.name = name
        if detail is not None:
            if isinstance(duplicate, solid.IndividualEntrepreneur):
                duplicate.has_bank_account = solid.YesNoParser().parse(detail)
            else:
                duplicate.legal_form = detail
        return duplicate


def encode_node(node: Node) -> dict:
    """Convert a tree node into JSON-compatible values.

    Args:
        node: Folder or entry to serialize.

    Returns:
        A dictionary describing the node and descendants.
    """
    common = {"id": node.id, "name": node.name, "color": node.background.color, "locked": node.locked}
    if isinstance(node, Folder):
        return {**common, "kind": "folder", "children": [encode_node(x) for x in node.children]}
    if isinstance(node.model, solid.IndividualEntrepreneur):
        return {**common, "kind": "entrepreneur", "has_bank_account": node.model.has_bank_account}
    return {**common, "kind": "legal", "legal_form": node.model.legal_form}


def decode_node(data: dict, colors: BackgroundFactory,
                ip_factory: patterns.IEntryFamilyFactory,
                legal_factory: patterns.IEntryFamilyFactory) -> Node:
    """Rebuild an object tree from JSON values.

    Args:
        data: Dictionary created by encode_node().
        colors: Shared background factory.
        ip_factory: Abstract factory for entrepreneurs.
        legal_factory: Abstract factory for legal entities.

    Returns:
        Reconstructed object tree.
    """
    common = (data["id"], colors.get(data["color"]), data["locked"])
    if data["kind"] == "folder":
        name = solid.NameValidator().validate(data["name"])
        folder = Folder(common[0], name, common[1], common[2])
        folder.children = [decode_node(x, colors, ip_factory, legal_factory) for x in data["children"]]
        return folder
    if data["kind"] == "entrepreneur":
        detail = "да" if data["has_bank_account"] else "нет"
        model = ip_factory.create_model(data["name"], detail)
    elif data["kind"] == "legal":
        model = legal_factory.create_model(data["name"], data["legal_form"])
    else:
        raise ValueError("Неизвестный тип контрагента в JSON")
    return Entry(common[0], model, common[1], common[2])


# 2.6 FACADE: domain operations go through this class; no input()/print() here.
class CounterpartyFacade:
    """Provide one simple API for creating, editing and storing counterparties."""

    def __init__(self, database: LazyJsonDatabase | None = None,
                 text_log: str | None = None, json_log: str | None = None) -> None:
        """Configure factories, tree storage, logging and database.

        Args:
            database: Optional lazy JSON storage.
            text_log: Optional plain text log filename.
            json_log: Optional JSON log filename.
        """
        self._db = database if database is not None else LazyJsonDatabase()
        self._colors = BackgroundFactory()
        self.current_color = "blue"
        self._next_id = 1
        self._text_log = text_log
        self._json_log = json_log
        self._ip_factory = patterns.EntrepreneurFamilyFactory(
            solid.NameValidator(), solid.BankAccountValidator(), solid.YesNoParser())
        self._legal_factory = patterns.LegalEntityFamilyFactory(
            solid.NameValidator(), solid.LegalFormValidator())
        self._repo = self._wrap(Folder(0, "Все контрагенты", self._colors.get("white")))
        self._loaded = False
        self._prototype = CounterpartyPrototype()

    @property
    def ip_factory(self) -> patterns.IEntryFamilyFactory:
        """Return the entrepreneur family factory.

        Returns:
            Abstract factory for entrepreneurs.
        """
        return self._ip_factory

    @property
    def legal_factory(self) -> patterns.IEntryFamilyFactory:
        """Return the legal entity family factory.

        Returns:
            Abstract factory for legal entities.
        """
        return self._legal_factory

    @property
    def database(self) -> LazyJsonDatabase:
        """Return the database service.

        Returns:
            Lazy database configuration.
        """
        return self._db

    def _wrap(self, root: Folder) -> IRepository:
        """Decorate storage with independently selected loggers.

        Args:
            root: Repository tree root.

        Returns:
            The repository, optionally wrapped with decorators.
        """
        repository: IRepository = TreeRepository(root)
        if self._text_log:
            repository = TextLogRepository(repository, self._text_log)
        if self._json_log:
            repository = JsonLogRepository(repository, self._json_log)
        return repository

    def _ensure_loaded(self) -> None:
        """Load the database once, at the first actual data operation."""
        if self._loaded:
            return
        data = self._db.read()
        if data is not None:
            # Serialized root is stored directly, with all its descendants.
            root = decode_node(data, self._colors, self._ip_factory, self._legal_factory)
            if not isinstance(root, Folder) or root.id != 0:
                raise ValueError("Неверный корень базы данных")
            self._repo = self._wrap(root)
            self._next_id = max(node.id for node in iter_nodes(root)) + 1
        self._loaded = True

    def _save(self) -> None:
        """Persist the entire tree after a successful modification."""
        self._db.write(encode_node(self._repo.get_root()))

    def change_color(self, color: str) -> None:
        """Select the background used by subsequently created objects.

        Args:
            color: One of the supported color names.
        """
        self._colors.get(color)
        self.current_color = color

    def get(self, node_id: int) -> Node:
        """Retrieve a folder or counterparty by ID.

        Args:
            node_id: Requested identifier.

        Returns:
            Existing tree node.
        """
        self._ensure_loaded()
        return self._repo.get(node_id)

    def create_entrepreneur(self, parent_id: int, name: str, account: str) -> int:
        """Create and store an entrepreneur using the abstract factory.

        Args:
            parent_id: Destination folder ID.
            name: Entrepreneur name.
            account: Bank account answer (да or нет).

        Returns:
            New entry ID.
        """
        return self.add_model(parent_id, self._ip_factory.create_model(name, account))

    def create_legal_entity(self, parent_id: int, name: str, form: str) -> int:
        """Create and store a legal entity using the abstract factory.

        Args:
            parent_id: Destination folder ID.
            name: Legal entity name.
            form: Legal form (ООО, АО or ПАО).

        Returns:
            New entry ID.
        """
        return self.add_model(parent_id, self._legal_factory.create_model(name, form))

    def add_model(self, parent_id: int, model: solid.Counterparty) -> int:
        """Insert a validated model into the chosen folder.

        Args:
            parent_id: Target folder identifier.
            model: New entrepreneur or legal entity.

        Returns:
            Identifier of the new entry.
        """
        self._ensure_loaded()
        new_id = self._next_id
        self._repo.add(parent_id, Entry(new_id, model, self._colors.get(self.current_color)))
        self._next_id += 1
        self._save()
        return new_id

    def add_folder(self, parent_id: int, name: str) -> int:
        """Create a nested folder.

        Args:
            parent_id: Parent folder identifier.
            name: New folder name.

        Returns:
            Identifier of the new folder.
        """
        self._ensure_loaded()
        name = solid.NameValidator().validate(name)
        new_id = self._next_id
        self._repo.add(parent_id, Folder(new_id, name, self._colors.get(self.current_color)))
        self._next_id += 1
        self._save()
        return new_id

    def edit(self, node_id: int, name: str | None, detail: str | None) -> None:
        """Edit an existing entry or folder through repository and proxy.

        Args:
            node_id: Modified node ID.
            name: Optional replacement name.
            detail: Optional account flag or legal form string.
        """
        self._ensure_loaded()
        self._repo.edit(node_id, name, detail)
        self._save()

    def delete(self, node_id: int) -> None:
        """Delete a node unless it is protected.

        Args:
            node_id: Deleted node identifier.
        """
        self._ensure_loaded()
        self._repo.remove(node_id)
        self._save()

    def set_locked(self, node_id: int, locked: bool) -> None:
        """Enable or disable editing restrictions.

        Args:
            node_id: Target identifier.
            locked: True to protect, False to unlock.
        """
        self._ensure_loaded()
        self._repo.set_locked(node_id, locked)
        self._save()

    def clone(self, node_id: int, parent_id: int,
              name: str | None = None, detail: str | None = None) -> int:
        """Clone an entity without changing the original.

        Args:
            node_id: Identifier of the original entry.
            parent_id: Target folder for the clone.
            name: Replacement name or None.
            detail: Replacement account flag or legal form, or None.

        Returns:
            Identifier of the independent copy.
        """
        original = self.get(node_id)
        if not isinstance(original, Entry):
            raise ValueError("Клонировать можно только контрагента")
        new_model = self._prototype.clone(original.model, name, detail)
        return self.add_model(parent_id, new_model)

    def list_tree(self) -> list[tuple[str, str]]:
        """Prepare a printable tree with the corresponding background colors.

        Returns:
            Pairs of display text and background color.
        """
        self._ensure_loaded()
        result: list[tuple[str, str]] = []

        def visit(node: Node, depth: int) -> None:
            """Append a node description and recurse into folders."""
            prefix = "  " * depth
            lock = " [ЗАБЛОКИРОВАН]" if node.locked else ""
            if isinstance(node, Folder):
                label = f"{prefix}[Папка #{node.id}] {node.name}{lock}"
            elif isinstance(node.model, solid.IndividualEntrepreneur):
                label = f"{prefix}#{node.id} {self._ip_factory.create_formatter(node.model).format()}{lock}"
            else:
                label = f"{prefix}#{node.id} {self._legal_factory.create_formatter(node.model).format()}{lock}"
            result.append((label, node.background.color))
            if isinstance(node, Folder):
                for child in node.children:
                    visit(child, depth + 1)

        visit(self._repo.get_root(), 0)
        return result

    def list_starting_with_a(self) -> list[str]:
        """Return descriptions of counterparties beginning with Cyrillic A.

        Returns:
            Descriptions of all matching entries in nested folders.
        """
        self._ensure_loaded()
        matches: list[str] = []
        for node in iter_nodes(self._repo.get_root()):
            if isinstance(node, Entry) and node.name.casefold().startswith("а"):
                if isinstance(node.model, solid.IndividualEntrepreneur):
                    matches.append(self._ip_factory.create_formatter(node.model).format())
                else:
                    matches.append(self._legal_factory.create_formatter(node.model).format())
        return matches

    def close_database(self) -> None:
        """Close a previously opened database file explicitly."""
        self._db.close()

