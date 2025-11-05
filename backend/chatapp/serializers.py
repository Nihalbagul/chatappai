from rest_framework import serializers
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'content', 'sender', 'timestamp', 'tokens_used']
        read_only_fields = ['id', 'timestamp', 'tokens_used']


class ConversationListSerializer(serializers.ModelSerializer):
    message_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Conversation
        fields = ['id', 'title', 'status', 'created_at', 'ended_at', 'message_count']


class ConversationDetailSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'title', 'status', 'created_at', 'ended_at',
            'summary', 'key_topics', 'sentiment', 'message_count', 'messages'
        ]
        read_only_fields = ['id', 'created_at', 'ended_at', 'summary', 
                           'key_topics', 'sentiment', 'message_count']


class MessageCreateSerializer(serializers.Serializer):
    conversation_id = serializers.IntegerField(required=False, allow_null=True)
    content = serializers.CharField(required=True)
    stream = serializers.BooleanField(default=False)


class ConversationEndSerializer(serializers.Serializer):
    conversation_id = serializers.IntegerField(required=True)


class QuerySerializer(serializers.Serializer):
    query = serializers.CharField(required=True)
    conversation_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        allow_empty=True
    )
    date_from = serializers.DateTimeField(required=False, allow_null=True)
    date_to = serializers.DateTimeField(required=False, allow_null=True)

