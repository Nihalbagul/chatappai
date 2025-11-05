from django.urls import path
from . import views

urlpatterns = [
    path('conversations/', views.list_conversations, name='list-conversations'),
    path('conversations/<int:conversation_id>/', views.get_conversation, name='get-conversation'),
    path('conversations/end/', views.end_conversation, name='end-conversation'),
    path('messages/', views.send_message, name='send-message'),
    path('query/', views.query_conversations, name='query-conversations'),
]

