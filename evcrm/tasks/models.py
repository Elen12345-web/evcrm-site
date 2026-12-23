from django.db import models

class Task(models.Model):
    STATUS_CHOICES = [('todo', 'Надо сделать'), ('in_progress', 'В работе'), ('done', 'Готово')]
    PRIORITY_CHOICES = [('low', 'Низкий'), ('medium', 'Средний'), ('high', 'Высокий')]
    title = models.CharField(max_length=200, verbose_name="Название задачи")
    description = models.TextField(blank=True, verbose_name="Описание")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='todo', verbose_name="Статус")
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium', verbose_name="Приоритет")
    deadline = models.DateField(null=True, blank=True, verbose_name="Крайний срок")
    deadline_time = models.TimeField(null=True, blank=True, verbose_name="Время")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    def __str__(self): return self.title
    class Meta: verbose_name = "Задача"; verbose_name_plural = "Задачи"

class Driver(models.Model):
    name = models.CharField(max_length=100, verbose_name="ФИО водителя")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    ROLE_CHOICES = [("driver","Водитель"),("manager","Руководитель")]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="driver", verbose_name="Роль")
    telegram_id = models.CharField(max_length=50, blank=True, null=True, verbose_name="Telegram ID")
    def __str__(self): return self.name
    class Meta: verbose_name = "Водитель"; verbose_name_plural = "Водители"

class MileageRecord(models.Model):
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, verbose_name="Водитель", null=True, blank=True)
    date = models.DateField(verbose_name="Дата")
    odometer = models.FloatField(verbose_name="Показания спидометра", null=True, blank=True)
    is_day_off = models.BooleanField(default=False, verbose_name="Выходной день")
    def __str__(self): return f"{self.driver.name if self.driver else '-'} - {self.date}"
    class Meta: verbose_name = "Пробег"; verbose_name_plural = "Пробег авто"

class FuelRecord(models.Model):
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, verbose_name="Водитель")
    date = models.DateField(verbose_name="Дата")
    liters = models.FloatField(verbose_name="Количество литров")
    cost = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Стоимость")
    def __str__(self): return f"{self.driver.name} - {self.date}"
    class Meta: verbose_name = "Заправка"; verbose_name_plural = "Заправки"

class Note(models.Model):
    text = models.TextField(verbose_name="Текст заметки")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    def __str__(self): return self.text[:50]
    class Meta: verbose_name = "Заметка"; verbose_name_plural = "Заметки"

class Comment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='comments', verbose_name="Задача")
    text = models.TextField(verbose_name="Текст комментария")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    def __str__(self): return f"Комментарий к {self.task.title}"
    class Meta: verbose_name = "Комментарий"; verbose_name_plural = "Комментарии"

class SalaryRecord(models.Model):
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, verbose_name="Водитель")
    date = models.DateField(verbose_name="Дата")
    points_count = models.IntegerField(default=0, verbose_name="Количество точек")
    suppliers_count = models.IntegerField(default=0, verbose_name="Поставщики")
    orders_count = models.IntegerField(default=0, verbose_name="Заказы")
    is_replacement = models.BooleanField(default=False, verbose_name="Замена курьера")
    post_count = models.IntegerField(default=0, verbose_name="Белпочта/Европочта")
    courier_count = models.IntegerField(default=0, verbose_name="Курьер")
    tk_ds_count = models.IntegerField(default=0, verbose_name="ТК Д24/СЭ")
    def __str__(self): return f"{self.driver.name} - {self.date}"
    class Meta: verbose_name = "Запись ЗП"; verbose_name_plural = "ЗП водителей"; unique_together = ('driver', 'date')

class Schedule(models.Model):
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, verbose_name="Водитель")
    date = models.DateField(verbose_name="Дата")
    is_working = models.BooleanField(default=True, verbose_name="Работает")
    def __str__(self): return f"{self.driver.name} - {self.date}"
    class Meta: verbose_name = "График работы"; verbose_name_plural = "График работы"

class MonthlySettings(models.Model):
    month = models.DateField(verbose_name="Месяц", unique=True)
    kpi_vehicle = models.BooleanField(default=True, verbose_name="KPI: Обслуживание ТС")
    kpi_courier = models.BooleanField(default=True, verbose_name="KPI: Курьерская дисциплина")
    kpi_cash = models.BooleanField(default=True, verbose_name="KPI: Кассовая дисциплина")
    kpi_deadline = models.BooleanField(default=True, verbose_name="KPI: Соблюдение сроков")
    @property
    def total_kpi(self):
        bonus = 0
        if self.kpi_vehicle: bonus += 50
        if self.kpi_courier: bonus += 50
        if self.kpi_cash: bonus += 50
        if self.kpi_deadline: bonus += 50
        return bonus
    class Meta: verbose_name = "Настройки на месяц"; verbose_name_plural = "Настройки на месяц"

class DriverKPI(models.Model):
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, verbose_name="Водитель")
    month = models.DateField(verbose_name="Месяц")
    kpi_vehicle = models.BooleanField(default=True, verbose_name="KPI: Обслуживание ТС")
    kpi_courier = models.BooleanField(default=True, verbose_name="KPI: Курьерская дисциплина")
    kpi_cash = models.BooleanField(default=True, verbose_name="KPI: Кассовая дисциплина")
    kpi_deadline = models.BooleanField(default=True, verbose_name="KPI: Соблюдение сроков")

    @property
    def total_bonus(self):
        bonus = 0
        if self.kpi_vehicle: bonus += 50
        if self.kpi_courier: bonus += 50
        if self.kpi_cash: bonus += 50
        if self.kpi_deadline: bonus += 50
        return bonus

    class Meta:
        verbose_name = "KPI Водителя"
        verbose_name_plural = "KPI Водителей"
        unique_together = ('driver', 'month')

class RoutePoint(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название точки")
    latitude = models.FloatField(verbose_name="Широта")
    longitude = models.FloatField(verbose_name="Долгота")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Точка маршрута"
        verbose_name_plural = "Точки маршрута"

class Warehouse(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название склада")
    latitude = models.FloatField(verbose_name="Широта")
    longitude = models.FloatField(verbose_name="Долгота")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Склад"
        verbose_name_plural = "Склады"

class TKRecord(models.Model):
    date = models.DateField(verbose_name="Дата")
    post_count = models.IntegerField(default=0, verbose_name="Белпочта/Европочта")
    courier_count = models.IntegerField(default=0, verbose_name="Курьер")
    tk_ds_count = models.IntegerField(default=0, verbose_name="ТК Д24/СЭ")

    def __str__(self):
        return f"ТК за {self.date}"

    class Meta:
        verbose_name = "Запись ТК"
        verbose_name_plural = "Учет ТК"

class ServiceRecord(models.Model):
    PAYMENT_CHOICES = [
        ('client', 'Оплачено за счет клиента'),
        ('company', 'Оплачено за счет компании'),
        ('supplier', 'Оплачено за счет поставщика'),
        ('no_defect', 'Без дефектов'),
    ]
    
    date = models.DateField(verbose_name="Дата")
    order_number = models.CharField(max_length=5, verbose_name="Номер (5 цифр)", blank=True)
    payment_type = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='client', verbose_name="Статус оплаты")

    @property
    def price(self):
        if self.payment_type == 'client': return 10
        if self.payment_type == 'company': return 5
        if self.payment_type == 'supplier': return 9
        if self.payment_type == 'no_defect': return 2
        return 0

    def __str__(self):
        return f"Сервис за {self.date} ({self.order_number})"

    class Meta:
        verbose_name = "Запись сервиса"
        verbose_name_plural = "Сервис"


class ManagerKPI(models.Model):
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, verbose_name="Руководитель")
    month = models.DateField(verbose_name="Месяц")
    no_clients = models.BooleanField(default=False, verbose_name="Отсутствие клиентов в инстанции")
    realizations = models.IntegerField(default=0, verbose_name="Количество реализаций")
    service_deals = models.IntegerField(default=0, verbose_name="Закрытые сделки по сервису")

    class Meta:
        verbose_name = "KPI руководителя"
        verbose_name_plural = "KPI руководителей"
        unique_together = ('driver', 'month')


class ChecklistItem(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='checklist')
    text = models.CharField(max_length=300, verbose_name="Пункт чек-листа")
    is_done = models.BooleanField(default=False, verbose_name="Выполнено")

    def __str__(self):
        return self.text
