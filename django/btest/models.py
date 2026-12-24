from django.db import models

# если null = false - обязательно к заполнению в бд
# если blank = false - обязательно к заполнению на сайте
# auto_now_add - добавляет дату добавления
# db_index - индексирует


# здесь таблицы для бд
class Pharmacy(models.Model):
    number = models.CharField(max_length=50, verbose_name="Номер аптеки")
    address = models.TextField(verbose_name="Адрес")
    metro_station = models.CharField(
        max_length=100, null=True, blank=True, verbose_name="ближайшая станцй метро"
    )

    def __str__(self):
        return f"Аптека №{self.number}"

    class Meta:
        verbose_name = "Аптека"
        verbose_name_plural = "Аптеки"
        ordering = ["number"]


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ["name"]


class Medicine(models.Model):
    name = models.CharField(max_length=150, verbose_name="Название")
    dosage = models.CharField(max_length=50, verbose_name="Доза")
    volume = models.CharField(max_length=50, verbose_name="Обьем или Кол-во")
    manufacturer = models.CharField(max_length=150, verbose_name="Производитель")
    prescription = models.BooleanField(default=False, verbose_name="Нужен ли рецепт")
    price = models.FloatField(verbose_name="Цена")

    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, verbose_name="Категория"
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Лекарство"
        verbose_name_plural = "Лекарства"
        ordering = ["name"]


class Availability(models.Model):
    pharmacy = models.ForeignKey(
        Pharmacy, on_delete=models.CASCADE, verbose_name="Аптека"
    )
    medicine = models.ForeignKey(
        Medicine, on_delete=models.CASCADE, verbose_name="Лекарство"
    )

    package_count = models.IntegerField(default=0, verbose_name="Количество упаковок")

    def __str__(self):
        return f"{self.medicine.name} в аптеке №{self.pharmacy.number}"

    class Meta:
        verbose_name = "Наличие"
        verbose_name_plural = "Наличие"
