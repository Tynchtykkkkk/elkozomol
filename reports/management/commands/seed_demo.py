import random
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from reports.models import Report, StatusHistory, Vote

DEMO_PASSWORD = "demo-pass-12345"
ACCOUNTS = [
    ("admin_demo", "admin", "Администратор Демо", True),
    ("moderator_demo", "moderator", "Модератор Демо", False),
    ("user_demo", "user", "Пользователь Демо", False),
]
CITIZENS = ["aigul", "bakyt", "chynara", "daniyar", "elmira", "farid", "gulnara", "hasan", "iskender", "jamila"]

# (название, описание, категория, город, район, адрес, широта, долгота, статус, срочность, дней назад)
DATA = [
    ("Яма на проспекте Чуй", "Глубокая яма на правой полосе, машины резко объезжают её.", "roads", "Бишкек", "Первомайский", "пр. Чуй, 120", 42.8782, 74.5871, "progress", 3, 12),
    ("Не работают фонари во дворе", "Три фонаря во дворе не горят вторую неделю, вечером опасно.", "light", "Бишкек", "Свердловский", "мкр Джал, дом 15", 42.8421, 74.6150, "review", 2, 8),
    ("Переполнены мусорные контейнеры", "Мусор не вывозят уже несколько дней, запах на весь двор.", "eco", "Бишкек", "Ленинский", "ул. Ахунбаева, 90", 42.8590, 74.5530, "new", 2, 2),
    ("Нет холодной воды", "Холодную воду отключили без предупреждения.", "water", "Ош", "Центр", "ул. Курманжан Датка, 45", 40.5310, 72.8010, "solved", 3, 40),
    ("Разбитый тротуар у школы", "Дети идут по проезжей части, плитка полностью разрушена.", "roads", "Ош", "Южный", "ул. Масалиева, 12", 40.5150, 72.8100, "progress", 3, 20),
    ("Стихийная свалка у реки", "Жители выбрасывают отходы прямо на берег.", "eco", "Ош", "Набережная", "берег реки Ак-Буура", 40.5330, 72.7900, "review", 2, 15),
    ("Яма на въезде в город", "Большая выбоина на въезде со стороны трассы, опасно для машин.", "roads", "Кара-Балта", "Въезд", "ул. Фрунзе, 3", 42.8200, 73.8600, "new", 2, 3),
    ("Прорыв водопровода", "Вода течёт по улице уже два дня, асфальт размывает.", "water", "Кара-Балта", "Центр", "ул. Ленина, 56", 42.8120, 73.8440, "progress", 3, 5),
    ("Нет освещения на остановке", "Остановка вечером в полной темноте, жители ждут автобус в тёмное время.", "light", "Кара-Балта", "Западный", "ул. Горького, 18", 42.8080, 73.8300, "solved", 2, 35),
    ("Перебои с электричеством", "Свет пропадает каждый вечер на 1–2 часа.", "power", "Джалал-Абад", "Центр", "ул. Ленина, 100", 40.9330, 72.9850, "review", 3, 10),
    ("Сломанная остановка", "Остановка без крыши и скамейки, зимой невозможно ждать.", "transport", "Джалал-Абад", "Южный", "ул. Токтогула, 8", 40.9200, 72.9700, "new", 1, 4),
    ("Опасный перекрёсток без знаков", "На перекрёстке нет знаков и разметки, часто бывают аварии.", "safety", "Токмок", "Центр", "ул. Ленина / ул. Мира", 42.8420, 75.3020, "progress", 3, 18),
    ("Мусор в парке", "В парке нет урн, территория завалена отходами.", "eco", "Токмок", "Парковый", "городской парк", 42.8480, 75.2900, "new", 1, 6),
    ("Нерегулярный автобус", "Маршрут задерживается, интервалы более часа.", "transport", "Токмок", "Северный", "автостанция", 42.8350, 75.3150, "rejected", 1, 25),
    ("Разрушена дорога к больнице", "Дорога к районной больнице в ямах, скорая едет медленно.", "roads", "Нарын", "Центр", "ул. Ленина, 30", 41.4300, 75.9900, "review", 3, 14),
    ("Не горит уличное освещение", "Целая улица без света уже месяц.", "light", "Нарын", "Новый район", "ул. Токтогула, 77", 41.4200, 76.0000, "new", 2, 1),
    ("Нет воды в селе", "Воду подают лишь на 2 часа в сутки.", "water", "Нарын", "Окраина", "село Ак-Мойнок", 41.4100, 75.9700, "progress", 2, 9),
    ("Яма возле рынка", "Яма около входа на рынок, пешеходам приходится обходить.", "roads", "Каракол", "Рынок", "ул. Токтогула, 25", 42.4900, 78.3950, "solved", 2, 50),
    ("Переполненная мусорка", "Контейнеры у туристической зоны не опустошаются.", "eco", "Каракол", "Прибрежный", "ул. Жумабек, 4", 42.4700, 78.4100, "new", 1, 2),
    ("Небезопасный пешеходный переход", "У школы нет светофора и разметки на переходе.", "safety", "Каракол", "Школьный", "ул. Абдрахманова, 60", 42.4950, 78.3900, "review", 3, 7),
    ("Нет электричества в доме", "Дом остаётся без света при каждой непогоде.", "power", "Талас", "Центр", "ул. Манаса, 40", 42.5230, 72.2430, "new", 2, 3),
    ("Стоячая вода на дороге", "После дождя дорога превращается в болото, не проехать.", "roads", "Чолпон-Ата", "Курортный", "ул. Ленина, 200", 42.6500, 77.0800, "progress", 2, 11),
    ("Дым от сжигания мусора", "Рядом с жилыми домами регулярно сжигают мусор.", "eco", "Бишкек", "Октябрьский", "ул. Маймак, 10", 42.8300, 74.5300, "solved", 3, 60),
]


class Command(BaseCommand):
    help = "Заполняет базу демонстрационными данными (вымышленные обращения)"

    def handle(self, *args, **options):
        rnd = random.Random(7)
        users = {}
        for username, role, name, superuser in ACCOUNTS:
            user, _ = User.objects.get_or_create(username=username, defaults={
                "email": username + "@example.com", "first_name": name,
                "is_staff": superuser, "is_superuser": superuser})
            user.set_password(DEMO_PASSWORD)
            user.save()
            user.profile.role = role
            user.profile.save()
            users[username] = user
        citizens = []
        for name in CITIZENS:
            user, created = User.objects.get_or_create(username=name, defaults={"email": name + "@example.com", "first_name": name.capitalize()})
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            citizens.append(user)

        if Report.objects.filter(description__contains="(демо-данные)").exists():
            self.stdout.write("Демо-обращения уже созданы, пропускаю.")
        else:
            now = timezone.now()
            moderator = users["moderator_demo"]
            for title, desc, cat, city, district, address, lat, lng, status, urgency, days in DATA:
                author = rnd.choice(citizens + [users["user_demo"]])
                report = Report.objects.create(title=title, description=desc + " (демо-данные)", category=cat, city=city,
                                               district=district, address=address, lat=lat, lng=lng,
                                               author=author, status=status, urgency=urgency)
                created = now - timedelta(days=days)
                StatusHistory.objects.create(report=report, new_status="new", changed_by=author)
                chain = {"new": [], "review": ["review"], "progress": ["review", "progress"],
                         "solved": ["review", "progress", "solved"], "rejected": ["rejected"]}[status]
                prev = "new"
                for step, nxt in enumerate(chain, start=1):
                    StatusHistory.objects.create(report=report, old_status=prev, new_status=nxt, changed_by=moderator,
                                                 comment="Демо-изменение статуса")
                    prev = nxt
                    StatusHistory.objects.filter(report=report, new_status=nxt).update(created=created + timedelta(days=step))
                StatusHistory.objects.filter(report=report, new_status="new").update(created=created)
                Report.objects.filter(pk=report.pk).update(created=created, updated=created + timedelta(days=len(chain)))
                for voter in rnd.sample(citizens, rnd.randint(0, len(citizens) - 2)):
                    if voter != author:
                        Vote.objects.get_or_create(report=report, user=voter)
            self.stdout.write(self.style.SUCCESS("Создано демо-обращений: %d" % len(DATA)))
        self.stdout.write("Тестовые аккаунты (пароль для всех: %s):" % DEMO_PASSWORD)
        for username, role, _, _ in ACCOUNTS:
            self.stdout.write("  %s — %s" % (username, role))
