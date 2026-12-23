from django.contrib import admin
from django.urls import path
from tasks import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.board, name='board'),
    path('drivers/', views.drivers, name='drivers'),
    path('salaries/', views.salaries, name='salaries'),
    path('map/', views.map_view, name='map'),
    path('tk/', views.tk_view, name='tk'),
    path('service/', views.service_view, name='service'),  # <-- ВОТ ЭТА СТРОКА
    path('update-task-status/', views.update_task_status, name='update_task_status'),
]
