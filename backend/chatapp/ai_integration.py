import os
import json
from typing import List, Dict, Any, Optional
from django.conf import settings
import requests

try:
    import openai
except ImportError:
    openai = None

try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None

try:
    import google.generativeai as genai
except ImportError:
    genai = None


class AIIntegration:
    def __init__(self):
        self.config = settings.AI_CONFIG
        self.provider = self.config['provider']
        self.client = None
        
        if self.provider == 'openai':
            if openai is None:
                raise ImportError("OpenAI package not installed. Install with: pip install openai")
            if self.config['openai_api_key']:
                self.client = openai.OpenAI(api_key=self.config['openai_api_key'])
            else:
                raise ValueError("OpenAI API key not configured")
                
        elif self.provider == 'claude':
            if Anthropic is None:
                raise ImportError("Anthropic package not installed. Install with: pip install anthropic")
            if self.config['claude_api_key']:
                self.client = Anthropic(api_key=self.config['claude_api_key'])
            else:
                raise ValueError("Claude API key not configured")
                
        elif self.provider == 'gemini':
            if genai is None:
                raise ImportError("Google Generative AI package not installed. Install with: pip install google-generativeai")
            if self.config['gemini_api_key']:
                genai.configure(api_key=self.config['gemini_api_key'])
                self.client = genai.GenerativeModel(self.config['gemini_model'])
            else:
                raise ValueError("Gemini API key not configured")
                
        elif self.provider == 'lmstudio':
            if openai is None:
                raise ImportError("OpenAI package not installed. Install with: pip install openai")
            self.client = openai.OpenAI(
                base_url=self.config['lmstudio_base_url'],
                api_key=self.config['lmstudio_api_key'] or 'not-needed'
            )
        else:
            raise ValueError(f"Unknown AI provider: {self.provider}")
    
    def _format_messages_for_llm(self, messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        formatted = []
        for msg in messages:
            role = 'user' if msg['sender'] == 'user' else 'assistant'
            formatted.append({
                'role': role,
                'content': msg['content']
            })
        return formatted
    
    def chat(self, conversation_history: List[Dict[str, str]], user_message: str) -> Dict[str, Any]:
        messages = self._format_messages_for_llm(conversation_history)
        messages.append({'role': 'user', 'content': user_message})
        
        try:
            if self.provider == 'openai' or self.provider == 'lmstudio':
                response = self.client.chat.completions.create(
                    model=self.config.get(f'{self.provider}_model', 'gpt-3.5-turbo') if self.provider != 'lmstudio' else 'local-model',
                    messages=messages,
                    temperature=0.7,
                )
                return {
                    'content': response.choices[0].message.content,
                    'tokens_used': response.usage.total_tokens if hasattr(response, 'usage') else 0
                }
                
            elif self.provider == 'claude':
                claude_messages = []
                for msg in messages:
                    if msg['role'] == 'assistant':
                        claude_messages.append({
                            'role': 'assistant',
                            'content': msg['content']
                        })
                    else:
                        claude_messages.append({
                            'role': 'user',
                            'content': msg['content']
                        })
                
                response = self.client.messages.create(
                    model=self.config['claude_model'],
                    max_tokens=1024,
                    messages=claude_messages
                )
                return {
                    'content': response.content[0].text,
                    'tokens_used': response.usage.input_tokens + response.usage.output_tokens
                }
                
            elif self.provider == 'gemini':
                prompt = "\n".join([
                    f"{'User' if m['role'] == 'user' else 'Assistant'}: {m['content']}"
                    for m in messages
                ])
                
                response = self.client.generate_content(prompt)
                return {
                    'content': response.text,
                    'tokens_used': 0
                }
                
        except Exception as e:
            raise Exception(f"AI API error: {str(e)}")
    
    def summarize_conversation(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        conversation_text = "\n".join([
            f"{msg['sender'].upper()}: {msg['content']}"
            for msg in messages
        ])
        
        prompt = f"""Analyze the following conversation and provide:

1. A concise summary (2-3 sentences)
2. Key topics discussed (list of 3-5 topics)
3. Overall sentiment (positive, neutral, negative, or mixed)
4. Important insights or decisions made

Conversation:
{conversation_text}

Please respond in JSON format:
{{
    "summary": "Brief summary here",
    "key_topics": ["topic1", "topic2", "topic3"],
    "sentiment": "positive/neutral/negative/mixed",
    "insights": ["insight1", "insight2"]
}}"""
        
        try:
            if self.provider == 'openai' or self.provider == 'lmstudio':
                response = self.client.chat.completions.create(
                    model=self.config.get(f'{self.provider}_model', 'gpt-3.5-turbo') if self.provider != 'lmstudio' else 'local-model',
                    messages=[{'role': 'user', 'content': prompt}],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                result = json.loads(response.choices[0].message.content)
                return result
                
            elif self.provider == 'claude':
                response = self.client.messages.create(
                    model=self.config['claude_model'],
                    max_tokens=1024,
                    messages=[{'role': 'user', 'content': prompt}]
                )
                result = json.loads(response.content[0].text)
                return result
                
            elif self.provider == 'gemini':
                response = self.client.generate_content(prompt)
                result = json.loads(response.text)
                return result
                
        except Exception as e:
            return {
                'summary': f"Conversation with {len(messages)} messages discussing various topics.",
                'key_topics': [],
                'sentiment': 'neutral',
                'insights': []
            }
    
    def query_past_conversations(
        self,
        query: str,
        conversations_data: List[Dict[str, Any]],
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        context_parts = []
        conversation_ids = []
        
        for conv in conversations_data:
            conv_id = conv.get('id')
            messages = conv.get('messages', [])
            if messages:
                conv_text = f"\n[Conversation {conv_id} - {conv.get('title', 'Untitled')}]\n"
                conv_text += "\n".join([
                    f"{msg['sender']}: {msg['content']}"
                    for msg in messages
                ])
                context_parts.append(conv_text)
                conversation_ids.append(conv_id)
        
        context = "\n\n".join(context_parts)
        
        prompt = f"""You are a conversation intelligence assistant. Based on the following past conversations, answer the user's question.

Past Conversations:
{context}

User Question: {query}

Please provide:
1. A clear, helpful answer to the question
2. Relevant excerpts from conversations that support your answer
3. Reference which conversations you're quoting from

Respond in JSON format:
{{
    "answer": "Your comprehensive answer here",
    "relevant_excerpts": [
        {{
            "conversation_id": 1,
            "excerpt": "quote from conversation",
            "context": "brief context about the excerpt"
        }}
    ],
    "confidence": "high/medium/low"
}}"""
        
        try:
            if self.provider == 'openai' or self.provider == 'lmstudio':
                response = self.client.chat.completions.create(
                    model=self.config.get(f'{self.provider}_model', 'gpt-3.5-turbo') if self.provider != 'lmstudio' else 'local-model',
                    messages=[{'role': 'user', 'content': prompt}],
                    temperature=0.5,
                    response_format={"type": "json_object"}
                )
                result = json.loads(response.choices[0].message.content)
                result['conversation_ids'] = conversation_ids
                return result
                
            elif self.provider == 'claude':
                response = self.client.messages.create(
                    model=self.config['claude_model'],
                    max_tokens=2048,
                    messages=[{'role': 'user', 'content': prompt}]
                )
                result = json.loads(response.content[0].text)
                result['conversation_ids'] = conversation_ids
                return result
                
            elif self.provider == 'gemini':
                response = self.client.generate_content(prompt)
                result = json.loads(response.text)
                result['conversation_ids'] = conversation_ids
                return result
                
        except Exception as e:
            return {
                'answer': f"I found {len(conversations_data)} relevant conversations, but encountered an error processing your query: {str(e)}",
                'relevant_excerpts': [],
                'confidence': 'low',
                'conversation_ids': conversation_ids
            }
    
    def semantic_search(
        self,
        query: str,
        conversations_data: List[Dict[str, Any]],
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        conv_summaries = []
        for conv in conversations_data:
            summary = f"Title: {conv.get('title', 'Untitled')}\n"
            summary += f"Summary: {conv.get('summary', 'No summary')}\n"
            summary += f"Topics: {', '.join(conv.get('key_topics', []))}\n"
            summary += f"Messages: {len(conv.get('messages', []))} messages"
            conv_summaries.append({
                'id': conv.get('id'),
                'summary': summary,
                'conversation': conv
            })
        
        summaries_text = "\n".join([
            f"{idx+1}. Conversation {c['id']}:\n{c['summary']}"
            for idx, c in enumerate(conv_summaries)
        ])
        
        prompt = f"""Rank the following conversations by relevance to this query: "{query}"

Conversations:
{summaries_text}

Respond with a JSON array of conversation IDs ranked by relevance (most relevant first):
{{"ranked_ids": [1, 3, 5, ...]}}"""
        
        try:
            if self.provider == 'openai' or self.provider == 'lmstudio':
                response = self.client.chat.completions.create(
                    model=self.config.get(f'{self.provider}_model', 'gpt-3.5-turbo') if self.provider != 'lmstudio' else 'local-model',
                    messages=[{'role': 'user', 'content': prompt}],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                result = json.loads(response.choices[0].message.content)
                ranked_ids = result.get('ranked_ids', [])
                
                ranked_convs = []
                id_to_conv = {c['conversation']['id']: c['conversation'] for c in conv_summaries}
                
                for conv_id in ranked_ids[:limit]:
                    if conv_id in id_to_conv:
                        ranked_convs.append(id_to_conv[conv_id])
                
                return ranked_convs
                
        except Exception as e:
            return [c['conversation'] for c in conv_summaries[:limit]]

