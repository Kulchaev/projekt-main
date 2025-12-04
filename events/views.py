from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q
from .models import Event, EventCategory, EventParticipation, Group, GroupMember
from .serializers import EventSerializer, EventCategorySerializer, EventParticipationSerializer

# API-представления
class EventCategoryListView(generics.ListAPIView):
    queryset = EventCategory.objects.all()
    serializer_class = EventCategorySerializer
    permission_classes = [permissions.AllowAny]


class EventListView(generics.ListCreateAPIView):
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = Event.objects.filter(status='published')

        # Фильтрация по категории
        category = self.request.query_params.get('category', None)
        if category:
            queryset = queryset.filter(category__slug=category)

        # Фильтрация по дате
        date_filter = self.request.query_params.get('date', None)
        if date_filter == 'upcoming':
            queryset = queryset.filter(start_date__gte=timezone.now())
        elif date_filter == 'past':
            queryset = queryset.filter(start_date__lt=timezone.now())

        # Поиск
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(description__icontains=search) |
                Q(location__icontains=search)
            )

        return queryset.order_by('start_date')

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    def perform_update(self, serializer):
        # Проверяем, что пользователь является организатором события
        if serializer.instance.organizer != self.request.user:
            raise permissions.PermissionDenied("Вы не можете редактировать это событие")
        serializer.save()

    def perform_destroy(self, instance):
        # Проверяем, что пользователь является организатором события
        if instance.organizer != self.request.user:
            raise permissions.PermissionDenied("Вы не можете удалить это событие")
        instance.delete()


class UserEventsView(generics.ListAPIView):
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Event.objects.filter(organizer=self.request.user)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def participate_event(request, event_id):
    try:
        event = Event.objects.get(id=event_id, status='published')

        # Проверяем, не участвует ли пользователь уже
        if EventParticipation.objects.filter(event=event, user=request.user).exists():
            return Response({"error": "Вы уже участвуете в этом событии"}, status=status.HTTP_400_BAD_REQUEST)

        # Проверяем максимальное количество участников
        if event.max_participants and event.participants.count() >= event.max_participants:
            return Response({"error": "Достигнуто максимальное количество участников"},
                            status=status.HTTP_400_BAD_REQUEST)

        participation = EventParticipation.objects.create(event=event, user=request.user)
        serializer = EventParticipationSerializer(participation)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    except Event.DoesNotExist:
        return Response({"error": "Событие не найдено"}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def cancel_participation(request, event_id):
    try:
        event = Event.objects.get(id=event_id)
        participation = EventParticipation.objects.get(event=event, user=request.user)
        participation.delete()

        return Response({"message": "Участие отменено"}, status=status.HTTP_200_OK)

    except (Event.DoesNotExist, EventParticipation.DoesNotExist):
        return Response({"error": "Участие не найдено"}, status=status.HTTP_404_NOT_FOUND)


# Веб-представления
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .forms import EventForm  # Убедись, что форма существует

def register_view(request):
    """Страница регистрации"""
    return render(request, 'users/register.html')

def login_view(request):
    """Страница входа"""
    return render(request, 'users/login.html')

@login_required
def profile_view(request):
    """Страница профиля"""
    return render(request, 'users/profile.html')

def event_list_view(request):
    """Страница со списком всех событий"""
    events = Event.objects.all()  # Получаем все события
    return render(request, 'events/event_list.html', {'events': events})

@login_required
def create_event_view(request):
    if request.method == 'POST':
        form = EventForm(request.POST, user=request.user)  # Передаём пользователя
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user  # Привязываем организатора
            event.save()
            return redirect('events:list')
    else:
        form = EventForm(user=request.user)  # Передаём пользователя

    return render(request, 'events/create_event.html', {'form': form})

@login_required
def my_events_view(request):
    """Страница моих событий"""
    return render(request, 'events/my_events.html')

def event_detail_view(request, pk):
    """Страница деталей события"""
    return render(request, 'events/event_detail.html', {'event_id': pk})

@login_required
def group_events_view(request, group_id):
    """Страница событий группы"""
    group = get_object_or_404(Group, id=group_id)

    # Проверяем, что пользователь является участником группы
    if request.user not in group.members.all():
        raise PermissionDenied("Вы не состоите в этой группе.")

    events = group.events.all()
    return render(request, 'events/group_events.html', {'group': group, 'events': events})

@login_required
def my_groups_view(request):
    """Страница моих групп"""
    groups = request.user.member_of_groups.all()
    return render(request, 'events/my_groups.html', {'groups': groups})
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Event
from .forms import EventForm

class EventCreateView(LoginRequiredMixin, CreateView):
    model = Event
    form_class = EventForm
    template_name = 'events/event_form.html'
    success_url = reverse_lazy('events:list')

    def form_valid(self, form):
        form.instance.organizer = self.request.user
        return super().form_valid(form)

class EventUpdateView(LoginRequiredMixin, UpdateView):
    model = Event
    form_class = EventForm
    template_name = 'events/event_form.html'
    success_url = reverse_lazy('events:list')

    def get_queryset(self):
        return Event.objects.filter(organizer=self.request.user)

class EventDeleteView(LoginRequiredMixin, DeleteView):
    model = Event
    template_name = 'events/event_confirm_delete.html'
    success_url = reverse_lazy('events:list')

    def get_queryset(self):
        return Event.objects.filter(organizer=self.request.user)
@login_required
def notifications_view(request):
    """Страница уведомлений"""
    notifications = request.user.notifications.all().order_by('-created_at')
    return render(request, 'events/notifications.html', {'notifications': notifications})