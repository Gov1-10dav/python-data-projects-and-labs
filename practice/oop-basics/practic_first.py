from abc import ABC, abstractmethod
from typing import List

class Contractor(ABC):
    def __init__(self, name: str) -> None:
        self.name = name

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip(): 
            raise ValueError("НЕ ЗАПОЛНЕНО ИМЯ КОНТРАГЕНТА") 
        self._name = value.strip()

    @abstractmethod
    def __str__(self) -> str:
        pass

class IndividualEntrepreneur(Contractor):
    def __init__(self, name: str, bank_account: bool) -> None:
        super().__init__(name)
        self.bank_account = bank_account

    @property
    def bank_account(self) -> bool:
        return self._bank_account

    @bank_account.setter
    def bank_account(self, value: bool) -> None:
        if not isinstance(value, bool):
            raise ValueError("СЧЕТ В БАНКЕ НЕ НАЙДЕН")
        self._bank_account = value

    def __str__(self) -> str:
        return f"ИП: {self.name}, СЧЕТ В БАНКЕ: {'ДА' if self.bank_account else 'НЕТ'}"

class LegalEntity(Contractor):
    def __init__(self, name: str, legal_form_of_organization: str) -> None:
        super().__init__(name)
        self.legal_form_of_organization = legal_form_of_organization

    @property
    def legal_form_of_organization(self) -> str:
        return self._legal_form_of_organization

    @legal_form_of_organization.setter
    def legal_form_of_organization(self, value: str) -> None:
        valid_forms = ["ООО", "АО", "ЗАО", "ПАО"]
        form = value.strip().upper()
        if not isinstance(value, str) or not value.strip():
            raise ValueError("НЕ ЗАПОЛНЕНА ФОРМА ОРГАНИЗАЦИИ")
        if form not in valid_forms:
            raise ValueError("НЕВЕРНАЯ ФОРМА ОРГАНИЗАЦИИ")
        self._legal_form_of_organization = form

    def __str__(self) -> str:
        return f"ЮЛ: {self.name}, ФОРМА ОРГАНИЗАЦИИ: {self.legal_form_of_organization}"

def bool_input(prompt: str) -> bool:
    while True:
        value = input(prompt).strip().lower()
        if value in ["да", "нет"]:
            return value == "да"
        print("ПОЖАЛУЙСТА, ВВЕДИТЕ 'да' ИЛИ 'нет'.")


def main():
    contractors: List[Contractor] = [
    IndividualEntrepreneur(input("ВВЕДИТЕ ИМЯ ИП: "), bool_input("ЕСТЬ ЛИ СЧЕТ В БАНКЕ? (да/нет): ")),
    LegalEntity(input("ВВЕДИТЕ ИМЯ ЮЛ: "), input("ВВЕДИТЕ ФОРМУ ОРГАНИЗАЦИИ: "))
    ]

    for contractor in contractors:
        print(contractor)

    print("ВСЕ КОНТРАГЕНТЫ НА БУКВУ А:")

    for contractor in contractors:
        if contractor.name.upper().startswith("А"):
            print(contractor)

if __name__ == "__main__":
    main()