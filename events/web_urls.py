from django.urls import path
from . import views

urlpatterns = [
    path('', views.event_list_view, name='event_list'),
    path('create/', views.create_event_view, name='create_event'),
    path('my-events/', views.my_events_view, name='my_events'),
    path('<int:pk>/', views.event_detail_view, name='event_detail'),
]