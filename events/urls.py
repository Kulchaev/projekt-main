from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
    path('', views.event_list_view, name='list'),
    path('create/', views.EventCreateView.as_view(), name='create'),
    path('<int:pk>/edit/', views.EventUpdateView.as_view(), name='edit'),
    path('<int:pk>/delete/', views.EventDeleteView.as_view(), name='delete'),
    path('groups/', views.my_groups_view, name='my_groups'),
    path('groups/<int:group_id>/events/', views.group_events_view, name='group_events'),
    path('notifications/', views.notifications_view, name='notifications'),
]