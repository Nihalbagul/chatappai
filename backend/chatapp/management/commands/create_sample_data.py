"""
Management command to create sample conversation data for testing.
"""
from django.core.management.base import BaseCommand
from chatapp.models import Conversation, Message
from django.utils import timezone
from datetime import timedelta


class Command(BaseCommand):
    help = 'Creates sample conversation data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Sample conversations data
        conversations_data = [
            {
                'title': 'Planning a Trip to Japan',
                'messages': [
                    ('user', 'I want to plan a trip to Japan. What are the best cities to visit?'),
                    ('ai', 'Japan is a wonderful destination! Here are some top cities to consider:\n\n1. Tokyo - The bustling capital with modern attractions\n2. Kyoto - Rich in traditional culture and temples\n3. Osaka - Known for delicious food and vibrant nightlife\n4. Hiroshima - Historical significance and peace memorial\n5. Nara - Ancient capital with friendly deer\n\nWould you like more details about any of these cities?'),
                    ('user', 'Tell me more about Tokyo and Kyoto.'),
                    ('ai', 'Certainly! Here\'s what makes these cities special:\n\n**Tokyo**:\n- Senso-ji Temple in Asakusa\n- Shibuya Crossing (world\'s busiest)\n- Tsukiji Fish Market\n- Tokyo Skytree\n- Excellent shopping in Ginza\n- Amazing food scene with sushi, ramen, and more\n\n**Kyoto**:\n- Fushimi Inari Shrine with thousands of torii gates\n- Kinkaku-ji (Golden Pavilion)\n- Arashiyama Bamboo Grove\n- Traditional tea ceremonies\n- Geisha districts in Gion\n- Cherry blossoms in spring\n\nBoth cities offer a perfect blend of tradition and modernity. How many days are you planning to spend?'),
                    ('user', 'About 7 days. What\'s the best way to travel between cities?'),
                    ('ai', 'For traveling between cities in Japan, the Japan Rail Pass (JR Pass) is highly recommended:\n\n- Unlimited travel on JR trains including Shinkansen (bullet trains)\n- Valid for 7, 14, or 21 days\n- Purchase before arriving in Japan\n- Very cost-effective for multiple city visits\n\nFrom Tokyo to Kyoto, the Shinkansen takes about 2.5 hours. It\'s fast, comfortable, and punctual.\n\nWould you like recommendations on hotels or budget accommodations?'),
                ]
            },
            {
                'title': 'Learning Python Programming',
                'messages': [
                    ('user', 'I\'m new to Python. Where should I start?'),
                    ('ai', 'Great choice! Python is an excellent first programming language. Here\'s a recommended learning path:\n\n1. **Basics**: Variables, data types, operators\n2. **Control Flow**: if/else, loops, functions\n3. **Data Structures**: Lists, dictionaries, tuples\n4. **Object-Oriented Programming**: Classes and objects\n5. **Libraries**: Start with built-in libraries, then popular ones like requests, pandas\n\nI recommend starting with Python\'s official tutorial or interactive tutorials like Codecademy or freeCodeCamp. Would you like specific resource recommendations?'),
                    ('user', 'Yes, please recommend some free resources.'),
                    ('ai', 'Here are excellent free Python learning resources:\n\n1. **Python.org Official Tutorial** - Comprehensive and official\n2. **freeCodeCamp** - Full YouTube course, completely free\n3. **Automate the Boring Stuff** - Practical Python book (free online)\n4. **Python Crash Course** - Available through many libraries\n5. **Real Python** - In-depth articles and tutorials\n6. **Kaggle Learn** - Interactive micro-courses\n7. **HackerRank** - Practice problems with solutions\n\nStart with the basics, practice daily, and build small projects as you learn. What kind of projects interest you?'),
                    ('user', 'I\'m interested in web development with Python.'),
                    ('ai', 'Perfect! Python is great for web development. Here\'s the path:\n\n**Frameworks**:\n1. **Django** - Full-featured, great for complex apps\n2. **Flask** - Lightweight, more flexible, good for beginners\n3. **FastAPI** - Modern, fast, great for APIs\n\n**Learning Path**:\n- Start with Flask (simpler to begin)\n- Learn HTML/CSS basics\n- Understand REST APIs\n- Move to Django for larger projects\n- Learn about databases (SQL, PostgreSQL)\n\n**Recommended Resources**:\n- Flask official documentation\n- "Flask Web Development" by Miguel Grinberg\n- Django official tutorial\n- Real Python web development guides\n\nWould you like a simple Flask project to start with?'),
                ]
            },
            {
                'title': 'Healthy Meal Planning',
                'messages': [
                    ('user', 'I want to start eating healthier. Can you help me plan meals?'),
                    ('ai', 'Absolutely! Healthy meal planning starts with understanding your goals. Here are some key principles:\n\n**Balance**: Include proteins, carbs, healthy fats, and plenty of vegetables\n**Variety**: Different foods provide different nutrients\n**Preparation**: Planning ahead prevents unhealthy choices\n**Portions**: Mindful portion control is important\n\nWhat are your dietary preferences or restrictions? (vegetarian, vegan, gluten-free, etc.)'),
                    ('user', 'I\'m vegetarian and want to focus on plant-based proteins.'),
                    ('ai', 'Excellent! Plant-based proteins are great. Here are top sources:\n\n**High Protein Plant Foods**:\n- Legumes: Lentils (18g/cup), chickpeas (15g/cup), black beans (15g/cup)\n- Soy: Tofu (20g/cup), tempeh (31g/cup), edamame (17g/cup)\n- Nuts & Seeds: Almonds, chia seeds, hemp seeds\n- Whole Grains: Quinoa (8g/cup), amaranth (9g/cup)\n- Vegetables: Broccoli, spinach, Brussels sprouts\n\n**Sample Meal Plan**:\n- Breakfast: Greek yogurt with nuts and berries\n- Lunch: Quinoa salad with chickpeas and vegetables\n- Snack: Hummus with vegetables\n- Dinner: Tofu stir-fry with brown rice\n\nWould you like weekly meal plan suggestions?'),
                    ('user', 'Yes, a weekly meal plan would be helpful.'),
                    ('ai', 'Here\'s a balanced weekly vegetarian meal plan:\n\n**Monday**:\n- B: Oatmeal with nuts and fruit\n- L: Lentil soup with whole grain bread\n- D: Chickpea curry with brown rice\n\n**Tuesday**:\n- B: Smoothie bowl with protein powder\n- L: Quinoa salad with roasted vegetables\n- D: Tofu and vegetable stir-fry\n\n**Wednesday**:\n- B: Scrambled tofu with whole grain toast\n- L: Black bean and sweet potato bowl\n- D: Pasta with marinara and vegetable "meatballs"\n\n**Thursday-Friday**: Similar rotation with different variations\n\nRemember to drink plenty of water and include healthy snacks like nuts or fruit between meals. Need recipe suggestions for any of these?'),
                ]
            },
        ]

        for conv_data in conversations_data:
            # Create conversation
            conversation = Conversation.objects.create(
                title=conv_data['title'],
                status='ended',
                created_at=timezone.now() - timedelta(days=len(conversations_data) - conversations_data.index(conv_data)),
                ended_at=timezone.now() - timedelta(days=len(conversations_data) - conversations_data.index(conv_data), hours=-1),
                summary=f"Conversation about {conv_data['title'].lower()} with {len(conv_data['messages'])} messages.",
                key_topics=['General Discussion'],
                sentiment='positive',
                message_count=len(conv_data['messages'])
            )

            # Create messages
            for idx, (sender, content) in enumerate(conv_data['messages']):
                Message.objects.create(
                    conversation=conversation,
                    content=content,
                    sender=sender,
                    timestamp=conversation.created_at + timedelta(minutes=idx * 5)
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {len(conversations_data)} sample conversations!'
            )
        )

