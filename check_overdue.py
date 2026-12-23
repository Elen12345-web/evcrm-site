import os, django, subprocess, datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from tasks.models import Task

now = datetime.datetime.now()
sent = 0

for t in Task.objects.exclude(status='done').exclude(deadline__isnull=True):
    if t.deadline_time:
        due = datetime.datetime.combine(t.deadline, t.deadline_time)
    else:
        due = datetime.datetime.combine(t.deadline, datetime.time(23,59))

    if due < now:
        msg = f"{t.title} (до {t.deadline.strftime('%d.%m.%Y')} {t.deadline_time.strftime('%H:%M') if t.deadline_time else ''})"
        subprocess.run(['osascript','-e', f'display notification "{msg}" with title "EVCRM — просрочена задача" sound name "Glass"'])
        sent += 1

print(f"Отправлено: {sent}")
