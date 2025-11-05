from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q
from .models import Conversation, Message
from .serializers import (
    ConversationListSerializer,
    ConversationDetailSerializer,
    MessageSerializer,
    MessageCreateSerializer,
    ConversationEndSerializer,
    QuerySerializer
)
from .ai_integration import AIIntegration


@api_view(['GET'])
def list_conversations(request):
    conversations = Conversation.objects.all()
    search = request.query_params.get('search', None)
    status_filter = request.query_params.get('status', None)
    
    if search:
        conversations = conversations.filter(
            Q(title__icontains=search) | Q(summary__icontains=search)
        )
    
    if status_filter:
        conversations = conversations.filter(status=status_filter)
    
    serializer = ConversationListSerializer(conversations, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def get_conversation(request, conversation_id):
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        serializer = ConversationDetailSerializer(conversation)
        return Response(serializer.data)
    except Conversation.DoesNotExist:
        return Response(
            {'error': 'Conversation not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
def send_message(request):
    serializer = MessageCreateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    conversation_id = serializer.validated_data.get('conversation_id')
    content = serializer.validated_data['content']
    stream = serializer.validated_data.get('stream', False)
    if conversation_id:
        try:
            conversation = Conversation.objects.get(id=conversation_id)
        except Conversation.DoesNotExist:
            return Response(
                {'error': 'Conversation not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    else:
        conversation = Conversation.objects.create(
            title=content[:50] if len(content) > 50 else content,
            status='active'
        )
    
    user_message = Message.objects.create(
        conversation=conversation,
        content=content,
        sender='user'
    )
    
    previous_messages = conversation.messages.all()[:50]
    history = [
        {
            'sender': msg.sender,
            'content': msg.content
        }
        for msg in previous_messages
    ]
    
    try:
        ai_integration = AIIntegration()
        ai_response = ai_integration.chat(history, content)
        
        ai_message = Message.objects.create(
            conversation=conversation,
            content=ai_response['content'],
            sender='ai',
            tokens_used=ai_response.get('tokens_used', 0)
        )
        
        conversation.message_count = conversation.messages.count()
        conversation.save()
        
        return Response({
            'conversation_id': conversation.id,
            'user_message': MessageSerializer(user_message).data,
            'ai_message': MessageSerializer(ai_message).data,
            'conversation_title': conversation.title
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response(
            {'error': f'AI service error: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
def end_conversation(request):
    serializer = ConversationEndSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    conversation_id = serializer.validated_data['conversation_id']
    
    try:
        conversation = Conversation.objects.get(id=conversation_id)
    except Conversation.DoesNotExist:
        return Response(
            {'error': 'Conversation not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if conversation.status == 'ended':
        return Response(
            {'error': 'Conversation already ended'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    messages = conversation.messages.all()
    message_data = [
        {
            'sender': msg.sender,
            'content': msg.content
        }
        for msg in messages
    ]
    
    try:
        ai_integration = AIIntegration()
        analysis = ai_integration.summarize_conversation(message_data)
        
        conversation.summary = analysis.get('summary', '')
        conversation.key_topics = analysis.get('key_topics', [])
        conversation.sentiment = analysis.get('sentiment', 'neutral')
        conversation.end_conversation()
        
        serializer = ConversationDetailSerializer(conversation)
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    except Exception as e:
        conversation.end_conversation()
        return Response(
            {'error': f'Summary generation failed: {str(e)}', 'conversation': ConversationDetailSerializer(conversation).data},
            status=status.HTTP_200_OK
        )


@api_view(['POST'])
def query_conversations(request):
    serializer = QuerySerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    query = serializer.validated_data['query']
    conversation_ids = serializer.validated_data.get('conversation_ids', [])
    date_from = serializer.validated_data.get('date_from')
    date_to = serializer.validated_data.get('date_to')
    
    conversations_query = Conversation.objects.filter(status='ended')
    
    if conversation_ids:
        conversations_query = conversations_query.filter(id__in=conversation_ids)
    
    if date_from:
        conversations_query = conversations_query.filter(created_at__gte=date_from)
    
    if date_to:
        conversations_query = conversations_query.filter(created_at__lte=date_to)
    
    conversations = conversations_query[:20]
    
    conversations_data = []
    for conv in conversations:
        messages = conv.messages.all()
        conversations_data.append({
            'id': conv.id,
            'title': conv.title,
            'summary': conv.summary,
            'key_topics': conv.key_topics,
            'created_at': conv.created_at.isoformat(),
            'messages': [
                {
                    'sender': msg.sender,
                    'content': msg.content,
                    'timestamp': msg.timestamp.isoformat()
                }
                for msg in messages
            ]
        })
    
    if not conversations_data:
        return Response({
            'answer': 'No conversations found matching your criteria.',
            'relevant_excerpts': [],
            'confidence': 'low',
            'conversation_ids': []
        })
    
    try:
        ai_integration = AIIntegration()
        result = ai_integration.query_past_conversations(
            query,
            conversations_data,
            filters={'date_from': date_from, 'date_to': date_to}
        )
        
        return Response(result, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': f'Query processing failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

