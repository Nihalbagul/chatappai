# AI Chat Portal with Conversation Intelligence

A full-stack web application built with Django REST Framework and ReactJS that enables intelligent chat management and conversation analysis. Users can have conversations with an LLM, store those conversations, and query the AI about past chat histories.

## Features

### Core Features
- ✅ **Real-time Chat**: Interactive conversation with LLM (OpenAI, Claude, Gemini, or LM Studio)
- ✅ **Conversation Management**: Store, organize, and archive chats
- ✅ **Conversation Intelligence**: Ask questions about past conversations
- ✅ **Semantic Search**: Find conversations by meaning, not just keywords
- ✅ **AI Analysis**: Automatic summaries, key points, and insights extraction
- ✅ **Clean UI**: Modern, responsive chat interface styled with Tailwind CSS

### Technical Features
- RESTful API architecture
- Efficient database queries and indexing
- AI-powered natural language processing
- Responsive and intuitive user interface
- Proper error handling and validation
- Conversation summarization on end
- Intelligent query responses with relevant excerpts

## Tech Stack

### Backend
- **Framework**: Django 4.2.7
- **API**: Django REST Framework 3.14.0
- **Database**: PostgreSQL
- **AI Integration**: OpenAI, Anthropic Claude, Google Gemini, or LM Studio

### Frontend
- **Framework**: React 18.2.0
- **Routing**: React Router DOM 6.20.0
- **Styling**: Tailwind CSS 3.3.6
- **HTTP Client**: Axios 1.6.2

## Project Structure

```
chatappai/
├── backend/
│   ├── config/              # Django project settings
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── chatapp/             # Main Django app
│   │   ├── models.py        # Database models
│   │   ├── views.py         # API views
│   │   ├── serializers.py   # DRF serializers
│   │   ├── urls.py          # App URLs
│   │   ├── ai_integration.py # AI module
│   │   └── admin.py
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   │   ├── ChatInterface.js
│   │   │   ├── ConversationsDashboard.js
│   │   │   └── ConversationIntelligence.js
│   │   ├── services/        # API services
│   │   │   └── api.js
│   │   ├── App.js
│   │   └── index.js
│   ├── public/
│   ├── package.json
│   └── tailwind.config.js
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL 12+
- (Optional) LM Studio for local LLM hosting

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL database**:
   ```sql
   CREATE DATABASE chatapp_db;
   CREATE USER postgres WITH PASSWORD 'postgres';
   GRANT ALL PRIVILEGES ON DATABASE chatapp_db TO postgres;
   ```

5. **Configure environment variables**:
   Create a `.env` file in the `backend` directory:
   ```env
   DB_NAME=chatapp_db
   DB_USER=postgres
   DB_PASSWORD=postgres
   DB_HOST=localhost
   DB_PORT=5432
   
   # Choose one AI provider
   AI_PROVIDER=openai  # or claude, gemini, lmstudio
   
   # OpenAI Configuration
   OPENAI_API_KEY=your_openai_api_key
   OPENAI_MODEL=gpt-3.5-turbo
   
   # Claude Configuration (if using Claude)
   CLAUDE_API_KEY=your_claude_api_key
   CLAUDE_MODEL=claude-3-sonnet-20240229
   
   # Gemini Configuration (if using Gemini)
   GEMINI_API_KEY=your_gemini_api_key
   GEMINI_MODEL=gemini-pro
   
   # LM Studio Configuration (if using LM Studio)
   LMSTUDIO_BASE_URL=http://localhost:1234/v1
   LMSTUDIO_API_KEY=not-needed
   ```

6. **Run migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

7. **Create superuser (optional)**:
   ```bash
   python manage.py createsuperuser
   ```

8. **Run development server**:
   ```bash
   python manage.py runserver
   ```

The backend API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Configure API URL** (optional):
   Create a `.env` file in the `frontend` directory:
   ```env
   REACT_APP_API_URL=http://localhost:8000/api
   ```

4. **Start development server**:
   ```bash
   npm start
   ```

The frontend will be available at `http://localhost:3000`

## API Documentation

### Base URL
```
http://localhost:8000/api
```

### Endpoints

#### 1. List Conversations
- **GET** `/conversations/`
- **Query Parameters**:
  - `search` (optional): Search conversations by title or summary
  - `status` (optional): Filter by status (`active` or `ended`)
- **Response**: List of conversations with basic info

#### 2. Get Conversation
- **GET** `/conversations/<id>/`
- **Response**: Conversation details with full message history

#### 3. Send Message
- **POST** `/messages/`
- **Request Body**:
  ```json
  {
    "conversation_id": 1,  // optional, creates new if omitted
    "content": "Hello, how are you?",
    "stream": false  // optional
  }
  ```
- **Response**: User message and AI response

#### 4. End Conversation
- **POST** `/conversations/end/`
- **Request Body**:
  ```json
  {
    "conversation_id": 1
  }
  ```
- **Response**: Conversation with AI-generated summary

#### 5. Query Conversations
- **POST** `/query/`
- **Request Body**:
  ```json
  {
    "query": "What did I discuss about travel?",
    "conversation_ids": [1, 2, 3],  // optional
    "date_from": "2024-01-01T00:00:00Z",  // optional
    "date_to": "2024-12-31T23:59:59Z"    // optional
  }
  ```
- **Response**: AI-generated answer with relevant excerpts

## Database Schema

### Conversations Table
- `id`: Primary key
- `title`: Conversation title (auto-generated from first message)
- `status`: `active` or `ended`
- `created_at`: Timestamp
- `ended_at`: Timestamp (null if active)
- `summary`: AI-generated summary
- `key_topics`: JSON array of topics
- `sentiment`: Overall sentiment
- `message_count`: Number of messages

### Messages Table
- `id`: Primary key
- `conversation_id`: Foreign key to Conversations
- `content`: Message text
- `sender`: `user` or `ai`
- `timestamp`: Message timestamp
- `tokens_used`: Tokens consumed (for AI messages)

## AI Integration

The application supports multiple AI providers:

1. **OpenAI**: Requires API key, supports GPT-3.5 and GPT-4
2. **Anthropic Claude**: Requires API key, supports Claude 3 models
3. **Google Gemini**: Requires API key, supports Gemini Pro
4. **LM Studio**: Local LLM hosting, no API key needed

The AI module (`ai_integration.py`) handles:
- Real-time chat responses
- Conversation summarization
- Semantic search and ranking
- Intelligent query processing

## Usage Examples

### Starting a New Conversation
1. Navigate to the Chat page
2. Type your message and press Send
3. Continue the conversation
4. Click "End Conversation" to generate summary

### Viewing Past Conversations
1. Navigate to Conversations Dashboard
2. Browse all conversations
3. Use search and filters to find specific conversations
4. Click on a conversation to view details

### Querying Past Conversations
1. Navigate to Conversation Intelligence page
2. Enter a question about your past conversations
3. View AI-generated answer with relevant excerpts

## Sample Conversations

The application includes test data capabilities. After setup, you can:
1. Start conversations via the UI
2. Test the query functionality
3. View summaries and analysis

## Architecture Diagram

```
┌─────────────┐
│   React     │
│  Frontend   │
└──────┬──────┘
       │ HTTP/REST
       │
┌──────▼──────────┐
│ Django REST API │
└──────┬──────────┘
       │
   ┌───┴────┐
   │        │
┌──▼──┐  ┌──▼──────────┐
│PostgreSQL│  │ AI Integration │
│ Database │  │    Module      │
└─────────┘  └────┬────────────┘
                  │
          ┌───────┴────────┐
          │                │
    ┌─────▼─────┐   ┌─────▼─────┐
    │  OpenAI   │   │   Claude  │
    │  Gemini   │   │  LM Studio│
    └───────────┘   └───────────┘
```

## Screenshots

### Chat Interface
The modern chat interface provides a clean, ChatGPT-like experience with real-time messaging.

### Conversations Dashboard
View all past conversations with search and filter capabilities.

### Conversation Intelligence
Query your past conversations and get intelligent insights with relevant excerpts.

## Troubleshooting

### Backend Issues
- **Database connection error**: Check PostgreSQL is running and credentials are correct
- **AI API errors**: Verify API keys are set correctly in `.env`
- **Migration errors**: Run `python manage.py migrate` again

### Frontend Issues
- **API connection error**: Ensure backend is running on port 8000
- **CORS errors**: Check `CORS_ALLOWED_ORIGINS` in `settings.py`
- **Build errors**: Delete `node_modules` and run `npm install` again

### LM Studio Setup
1. Download and install LM Studio
2. Download a model (e.g., Llama 2, Mistral)
3. Start the local server
4. Configure `LMSTUDIO_BASE_URL` in `.env`

## Future Enhancements

Potential improvements:
- Real-time conversation suggestions
- Voice input/output integration
- Conversation export (PDF, JSON, Markdown)
- Conversation sharing with unique links
- Dark mode toggle
- Analytics dashboard
- Message reactions and bookmarking
- Conversation threading or branching

## License

This project is created for assignment purposes.

## Contact

For questions or issues, please contact: devgods99@gmail.com

## Contributing

This is an assignment project. Code quality, structure, and documentation are prioritized.

---

**Note**: Make sure to configure your AI provider credentials before running the application. The system defaults to OpenAI but can be switched to any supported provider via environment variables.

