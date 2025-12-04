from django.urls import path
from . import views

app_name = 'friends'

urlpatterns = [
    path('search/', views.search_friends_view, name='search'),
    path('send-request/<int:user_id>/', views.send_friend_request_view, name='send_request'),
    path('accept-request/<int:request_id>/', views.accept_friend_request_view, name='accept_request'),
    path('decline-request/<int:request_id>/', views.decline_friend_request_view, name='decline_request'),
    path('remove-friend/<int:user_id>/', views.remove_friend_view, name='remove_friend'),
    path('list/', views.friends_list_view, name='list'),
    path('requests/', views.friend_requests_view, name='requests'),
]