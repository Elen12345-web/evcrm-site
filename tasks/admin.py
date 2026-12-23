from django.contrib import admin
from .models import Task, Driver, MileageRecord, FuelRecord, Note, Comment, SalaryRecord, Schedule, MonthlySettings, DriverKPI, RoutePoint, Warehouse, TKRecord, ServiceRecord

admin.site.register(Task)
admin.site.register(Driver)
admin.site.register(MileageRecord)
admin.site.register(FuelRecord)
admin.site.register(Note)
admin.site.register(Comment)
admin.site.register(SalaryRecord)
admin.site.register(Schedule)
admin.site.register(MonthlySettings)
admin.site.register(DriverKPI)
admin.site.register(RoutePoint)
admin.site.register(Warehouse)
admin.site.register(TKRecord)
admin.site.register(ServiceRecord)

from .models import ManagerKPI
admin.site.register(ManagerKPI)
