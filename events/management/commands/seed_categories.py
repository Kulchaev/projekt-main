from django.core.management.base import BaseCommand
from events.models import EventCategory

class Command(BaseCommand):
    help = 'Создает базовые категории событий'

    def handle(self, *args, **options):
        categories = [
            {'name': 'Музыка', 'slug': 'music', 'description': 'Концерты, фестивали, музыкальные мероприятия'},
            {'name': 'Спорт', 'slug': 'sport', 'description': 'Спортивные мероприятия, матчи, тренировки'},
            {'name': 'Технологии', 'slug': 'tech', 'description': 'IT-конференции, митапы, воркшопы'},
            {'name': 'Искусство', 'slug': 'art', 'description': 'Выставки, вернисажи, художественные мероприятия'},
            {'name': 'Образование', 'slug': 'education', 'description': 'Лекции, семинары, курсы'},
            {'name': 'Еда и напитки', 'slug': 'food', 'description': 'Фуд-фестивали, дегустации, кулинарные мастер-классы'},
            {'name': 'Бизнес', 'slug': 'business', 'description': 'Бизнес-конференции, нетворкинг, стартап-мероприятия'},
            {'name': 'Развлечения', 'slug': 'entertainment', 'description': 'Кино, театр, комедийные шоу'},
        ]

        for category_data in categories:
            category, created = EventCategory.objects.get_or_create(
                slug=category_data['slug'],
                defaults=category_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Создана категория: {category.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Категория уже существует: {category.name}')
                )