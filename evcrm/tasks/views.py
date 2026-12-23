from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import (
    Task, Driver, MileageRecord, FuelRecord, Note, Comment,
    SalaryRecord, Schedule, MonthlySettings, DriverKPI, ChecklistItem, ManagerKPI,
    RoutePoint, Warehouse, TKRecord, ServiceRecord
)
from django.db.models import Sum
import datetime, json, calendar

def board(request):
    if request.method == 'POST' and 'add_task' in request.POST:
        Task.objects.create(
            title=request.POST.get('title'),
            description=request.POST.get('description', ''),
            status=request.POST.get('status', 'todo'),
            priority=request.POST.get('priority', 'medium'),
            deadline=request.POST.get('deadline') or None, deadline_time=request.POST.get('deadline_time') or None
        )
        return redirect('board')
    if request.method == 'POST' and 'edit_task' in request.POST:
        task = get_object_or_404(Task, id=request.POST.get('task_id'))
        task.title = request.POST.get('title')
        task.description = request.POST.get('description', '')
        task.status = request.POST.get('status')
        task.priority = request.POST.get('priority')
        task.deadline = request.POST.get('deadline') or None
        task.deadline_time = request.POST.get('deadline_time') or None
        deadline_time = request.POST.get('deadline_time') or None
        task.save()
        return redirect('board')
    if request.method == 'POST' and 'delete_task' in request.POST:
        get_object_or_404(Task, id=request.POST.get('task_id')).delete()
        return redirect('board')
    if request.method == 'POST' and 'add_checklist' in request.POST:
        task = get_object_or_404(Task, id=request.POST.get('task_id'))
        txt = request.POST.get('text', '').strip()
        if txt:
            ChecklistItem.objects.create(task=task, text=txt)
        return redirect('board')

    if request.method == 'POST' and 'edit_checklist' in request.POST:
        item = get_object_or_404(ChecklistItem, id=request.POST.get('item_id'))
        txt = request.POST.get('text', '').strip()
        if txt:
            item.text = txt
            item.save()
        return redirect('board')

    if request.method == 'POST' and 'toggle_checklist' in request.POST:
        item = get_object_or_404(ChecklistItem, id=request.POST.get('item_id'))
        item.is_done = not item.is_done
        item.save()
        return redirect('board')

    if request.method == 'POST' and 'delete_checklist' in request.POST:
        get_object_or_404(ChecklistItem, id=request.POST.get('item_id')).delete()
        return redirect('board')

    if request.method == 'POST' and 'add_comment' in request.POST:
        task = get_object_or_404(Task, id=request.POST.get('task_id'))
        if request.POST.get('text'):
            Comment.objects.create(task=task, text=request.POST.get('text'))
        return redirect('board')
    return render(request, 'tasks/board.html', {
        'now': datetime.datetime.now(),
        'tasks': Task.objects.all(),
        'notes': Note.objects.all().order_by('-created_at'),
        'today': datetime.date.today(),
        'board_columns': [('todo', 'Надо сделать'), ('in_progress', 'В работе'), ('done', 'Готово')]
    })

@csrf_exempt
def update_task_status(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            task = Task.objects.get(id=data.get('task_id'))
            task.status = data.get('status')
            task.save()
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error'}, status=405)

def drivers(request):
    if request.method == 'POST' and 'add_record' in request.POST:
        date = request.POST.get('date')
        is_day_off = request.POST.get('is_day_off') == 'on'
        if is_day_off:
            MileageRecord.objects.create(date=date, is_day_off=True, odometer=0, driver=None)
        else:
            driver = get_object_or_404(Driver, id=request.POST.get('driver'))
            MileageRecord.objects.create(driver=driver, date=date, odometer=request.POST.get('odometer'), is_day_off=False)
            if request.POST.get('has_fuel') == 'on':
                FuelRecord.objects.create(
                    driver=driver, date=date,
                    liters=request.POST.get('liters'),
                    cost=request.POST.get('cost')
                )
        return redirect('drivers')
    if request.method == 'POST' and 'delete_mileage' in request.POST:
        get_object_or_404(MileageRecord, id=request.POST.get('record_id')).delete()
        return redirect('drivers')

    if request.method == 'POST' and 'edit_mileage' in request.POST:
        record = get_object_or_404(MileageRecord, id=request.POST.get('record_id'))
        record.is_day_off = request.POST.get('is_day_off') == 'on'
        if not record.is_day_off:
            record.driver_id = request.POST.get('driver')
            record.odometer = request.POST.get('odometer')
        record.date = request.POST.get('date')
        record.save()
        return redirect('drivers')
    if request.method == 'POST' and 'delete_fuel' in request.POST:
        get_object_or_404(FuelRecord, id=request.POST.get('record_id')).delete()
        return redirect('drivers')

    if request.method == 'POST' and 'edit_fuel' in request.POST:
        record = get_object_or_404(FuelRecord, id=request.POST.get('record_id'))
        record.driver_id = request.POST.get('driver')
        record.date = request.POST.get('date')
        record.liters = request.POST.get('liters')
        record.cost = request.POST.get('cost')
        record.save()
        return redirect('drivers')

    available_months = MileageRecord.objects.dates('date', 'month', order='DESC')
    selected_month_str = request.GET.get('month')
    selected_date = datetime.date.today().replace(day=1)
    if selected_month_str:
        try: selected_date = datetime.date(*map(int, selected_month_str.split('-')), 1)
        except: pass
    elif available_months: selected_date = available_months[0]

    num_days = calendar.monthrange(selected_date.year, selected_date.month)[1]
    for day in range(1, num_days + 1):
        cur = datetime.date(selected_date.year, selected_date.month, day)
        if cur.weekday() == 6 and not MileageRecord.objects.filter(date=cur).exists():
            MileageRecord.objects.create(date=cur, is_day_off=True, odometer=0, driver=None)

    mileage_records = list(MileageRecord.objects.filter(date__year=selected_date.year, date__month=selected_date.month).order_by('date'))
    fuel_records = list(FuelRecord.objects.filter(date__year=selected_date.year, date__month=selected_date.month).order_by('date'))

    total_daily_mileage = 0
    for record in mileage_records:
        record.daily_mileage = None
        if record.is_day_off: continue
        prev = MileageRecord.objects.filter(date__lt=record.date, is_day_off=False).order_by('-date').first()
        if prev and record.odometer >= prev.odometer:
            record.daily_mileage = record.odometer - prev.odometer
            total_daily_mileage += record.daily_mileage

    total_liters = sum(r.liters for r in fuel_records)
    total_cost = sum(r.cost for r in fuel_records)
    return render(request, 'tasks/drivers.html', {
        'mileage_records': mileage_records,
        'fuel_records': fuel_records,
        'all_drivers': Driver.objects.filter(is_active=True),
        'available_months': available_months,
        'selected_month': selected_date.strftime('%Y-%m'),
        'total_liters': round(total_liters, 2),
        'total_cost': round(total_cost, 2),
        'total_mileage': round(total_daily_mileage, 2),
        'avg_consumption': round((total_liters / total_daily_mileage) * 100, 2) if total_daily_mileage else 0
    })

def salaries(request):
    role = request.GET.get('role', 'driver')
    drivers_qs = Driver.objects.filter(is_active=True, role=role)
    available_months = Schedule.objects.dates('date', 'month', order='DESC')
    selected_month_str = request.GET.get('month')
    selected_date = datetime.date.today().replace(day=1)
    if selected_month_str:
        try: selected_date = datetime.date(*map(int, selected_month_str.split('-')), 1)
        except: pass
    elif available_months: selected_date = available_months[0]

    monthly_settings, _ = MonthlySettings.objects.get_or_create(month=selected_date)

    if request.method == 'POST' and 'save_schedule' in request.POST:
        num_days = calendar.monthrange(selected_date.year, selected_date.month)[1]
        for driver in drivers_qs:
            for day in range(1, num_days + 1):
                cur = datetime.date(selected_date.year, selected_date.month, day)
                is_working = f"work_{driver.id}_{cur.strftime('%Y-%m-%d')}" in request.POST
                Schedule.objects.update_or_create(driver=driver, date=cur, defaults={'is_working': is_working})
        return redirect(f'/salaries/?role={role}&month={selected_date.strftime("%Y-%m")}')

    if request.method == 'POST' and 'save_manager_kpi' in request.POST:
        driver = get_object_or_404(Driver, id=request.POST.get('driver_id'))
        mk, _ = ManagerKPI.objects.get_or_create(driver=driver, month=selected_date)
        mk.no_clients = 'no_clients' in request.POST
        mk.realizations = int(request.POST.get('realizations', 0) or 0)
        mk.service_deals = int(request.POST.get('service_deals', 0) or 0)
        mk.save()
        return redirect(f'/salaries/?role=manager&month={selected_date.strftime("%Y-%m")}')

    if request.method == 'POST' and 'save_kpi' in request.POST:
        driver = get_object_or_404(Driver, id=request.POST.get('driver_id'))
        kpi, _ = DriverKPI.objects.get_or_create(driver=driver, month=selected_date)
        kpi.kpi_vehicle = 'kpi_vehicle' in request.POST
        kpi.kpi_courier = 'kpi_courier' in request.POST
        kpi.kpi_cash = 'kpi_cash' in request.POST
        kpi.kpi_deadline = 'kpi_deadline' in request.POST
        kpi.save()
        return redirect(f'/salaries/?role={role}&month={selected_date.strftime("%Y-%m")}')

    if request.method == 'POST' and 'save_daily_stats' in request.POST:
        record = get_object_or_404(SalaryRecord, id=request.POST.get('record_id'))
        record.points_count = int(request.POST.get('points_count', 0) or 0)
        record.suppliers_count = int(request.POST.get('suppliers_count', 0) or 0)
        record.orders_count = int(request.POST.get('orders_count', 0) or 0)
        record.is_replacement = 'is_replacement' in request.POST
        record.save()
        return redirect(f'/salaries/?role={role}&month={selected_date.strftime("%Y-%m")}')

    schedule_records = Schedule.objects.filter(date__year=selected_date.year, date__month=selected_date.month)
    schedule_dict = {}
    for r in schedule_records:
        if r.driver_id not in schedule_dict: schedule_dict[r.driver_id] = {}
        schedule_dict[r.driver_id][r.date] = r.is_working
        if r.is_working:
            SalaryRecord.objects.get_or_create(driver=r.driver, date=r.date)

    for r in SalaryRecord.objects.filter(date__year=selected_date.year, date__month=selected_date.month):
        if schedule_dict.get(r.driver_id, {}).get(r.date) is False:
            r.delete()

    salary_records = list(SalaryRecord.objects.filter(date__year=selected_date.year, date__month=selected_date.month, driver__role=role).order_by('date', 'driver'))

    drivers_stats = []
    total_all_salary = 0
    for driver in Driver.objects.filter(is_active=True, role=role):
        driver_recs = [r for r in salary_records if r.driver_id == driver.id]
        
        # Суммируем точки = Поставщики + Заказы (если points_count пустой, используем сумму)
        d_points = 0
        for r in driver_recs:
            day_points = (r.points_count if r.points_count else (r.suppliers_count + r.orders_count))
            if r.is_replacement:
                day_points *= 2
            d_points += day_points

        if d_points <= 200:
            d_points_salary = d_points * 3
        else:
            d_points_salary = (200 * 3) + ((d_points - 200) * 4)

        working_days = Schedule.objects.filter(
            driver=driver,
            date__year=selected_date.year,
            date__month=selected_date.month,
            is_working=True
        ).count()

        if driver.role == 'manager':
            d_base_salary = 1950
        else:
            if working_days >= 14:
                d_base_salary = 1000
            else:
                d_base_salary = (working_days / 14) * 1000

        kpi, _ = DriverKPI.objects.get_or_create(driver=driver, month=selected_date)
        d_kpi_bonus = kpi.total_bonus
        if driver.role == 'manager':
            mk, _ = ManagerKPI.objects.get_or_create(driver=driver, month=selected_date)
            d_kpi_bonus = 150 if mk.no_clients else 0
            r = mk.realizations
            if 200 <= r < 300: d_kpi_bonus += 150
            elif 300 <= r < 500: d_kpi_bonus += 200
            elif 500 <= r < 700: d_kpi_bonus += 300
            elif 700 <= r < 1000: d_kpi_bonus += 500
            elif r >= 1000: d_kpi_bonus += 800
            d_kpi_bonus += mk.service_deals

        manager_kpi = None
        if driver.role == 'manager':
            manager_kpi, _ = ManagerKPI.objects.get_or_create(driver=driver, month=selected_date)

        d_total = d_base_salary + d_kpi_bonus + d_points_salary
        total_all_salary += d_total

        drivers_stats.append({
            'manager_kpi': manager_kpi,
            'driver': driver,
            'points': d_points,
            'points_salary': round(d_points_salary, 2),
            'kpi': kpi,
            'kpi_bonus': d_kpi_bonus,
            'working_days': working_days,
            'base_salary': round(d_base_salary, 2),
            'total_salary': round(d_total, 2)
        })

    return render(request, 'tasks/salaries.html', {
        'all_drivers': drivers_qs,
        'available_months': available_months,
        'selected_month': selected_date.strftime('%Y-%m'),
        'days_in_month': [datetime.date(selected_date.year, selected_date.month, d) for d in range(1, calendar.monthrange(selected_date.year, selected_date.month)[1] + 1)],
        'schedule_dict': schedule_dict,
        'schedule_list': schedule_records,
        'salary_records': salary_records,
        'monthly_settings': monthly_settings,
        'total_month_suppliers': sum(r.suppliers_count for r in salary_records),
        'total_month_orders': sum(r.orders_count for r in salary_records),
        'total_month_salary': round(total_all_salary, 2),
        'drivers_stats': drivers_stats,
    })

def map_view(request):
    if request.method == 'POST' and 'add_warehouse' in request.POST:
        name = request.POST.get('name')
        lat = request.POST.get('lat')
        lng = request.POST.get('lng')
        if name and lat and lng:
            Warehouse.objects.create(name=name, latitude=float(lat), longitude=float(lng))
        return redirect('map')
    return render(request, 'tasks/map.html', {'warehouses': Warehouse.objects.all()})

def tk_view(request):
    if request.method == 'POST' and 'add_tk' in request.POST:
        TKRecord.objects.create(
            date=request.POST.get('date'),
            post_count=int(request.POST.get('post_count', 0) or 0),
            courier_count=int(request.POST.get('courier_count', 0) or 0),
            tk_ds_count=int(request.POST.get('tk_ds_count', 0) or 0)
        )
        return redirect('tk')

    if request.method == 'POST' and 'update_field' in request.POST:
        record = get_object_or_404(TKRecord, id=request.POST.get('record_id'))
        field = request.POST.get('field_name')
        val = int(request.POST.get('value', 0) or 0)
        if field == 'post_count': record.post_count = val
        elif field == 'courier_count': record.courier_count = val
        elif field == 'tk_ds_count': record.tk_ds_count = val
        record.save()
        total = record.post_count + record.courier_count + record.tk_ds_count
        return JsonResponse({'status': 'success', 'new_total': total})

    if request.method == 'POST' and 'delete_tk' in request.POST:
        get_object_or_404(TKRecord, id=request.POST.get('record_id')).delete()
        return redirect('tk')

    records = TKRecord.objects.all().order_by('-date')
    return render(request, 'tasks/tk.html', {
        'records': records,
        'total_post': sum(r.post_count for r in records),
        'total_cr': sum(r.courier_count for r in records),
        'total_ds': sum(r.tk_ds_count for r in records),
    })

def service_view(request):
    if request.method == 'POST' and 'add_service' in request.POST:
        ServiceRecord.objects.create(
            date=request.POST.get('date'),
            order_number=request.POST.get('order_number', ''),
            payment_type=request.POST.get('payment_type', 'client')
        )
        return redirect('service')

    if request.method == 'POST' and 'update_payment' in request.POST:
        record = get_object_or_404(ServiceRecord, id=request.POST.get('record_id'))
        record.payment_type = request.POST.get('payment_type')
        record.save()
        return redirect('service')

    if request.method == 'POST' and 'delete_service' in request.POST:
        get_object_or_404(ServiceRecord, id=request.POST.get('record_id')).delete()
        return redirect('service')

    records = ServiceRecord.objects.all().order_by('-date')
    return render(request, 'tasks/service.html', {
        'records': records,
        'total_sum': sum(r.price for r in records),
    })
