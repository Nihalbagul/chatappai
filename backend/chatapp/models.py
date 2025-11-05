from django.db import models
from django.utils import timezone


class Conversation(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('ended', 'Ended'),
    ]

    title = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    summary = models.TextField(blank=True)
    key_topics = models.JSONField(default=list, blank=True)
    sentiment = models.CharField(max_length=50, blank=True)
    message_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['-created_at']
        db_table = 'conversations'

    def __str__(self):
        return self.title or f"Conversation {self.id}"

    def end_conversation(self):
        self.status = 'ended'
        self.ended_at = timezone.now()
        self.save()


class Message(models.Model):
    SENDER_CHOICES = [
        ('user', 'User'),
        ('ai', 'AI'),
    ]

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    content = models.TextField()
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    tokens_used = models.IntegerField(default=0, null=True, blank=True)

    class Meta:
        ordering = ['timestamp']
        db_table = 'messages'

    def __str__(self):
        return f"{self.sender}: {self.content[:50]}..."

