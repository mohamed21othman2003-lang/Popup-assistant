# Assistant Popup - Embeddable RAG Chatbot

Production-ready embeddable chatbot widget with FastAPI backend and RAG (Retrieval-Augmented Generation).

## Features

- 🤖 **Multi-Assistant Support**: Create and manage multiple chatbot assistants
- 📚 **RAG Knowledge Base**: Upload documents (PDF, images, text) with OCR support
- 🔌 **Multi-LLM**: OpenAI, Google Gemini, or Groq (configurable per assistant)
- 🎨 **Embeddable Widget**: Single `<script>` tag integration
- 🔒 **Secure**: API key authentication for admin endpoints
- 🐳 **Docker Ready**: One-command deployment

## Quick Start

### Prerequisites

- Python 3.11 or 3.12
- Tesseract OCR (for image/PDF text extraction)

### 1. Setup Server

```bash
cd server

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.template .env
nano .env  # Add your API keys
```

### 2. Run Server

```bash
uvicorn app.main:app --reload --port 8000
```

Server available at: http://localhost:8000  
API docs: http://localhost:8000/docs

### 3. Embed Widget

Add to any HTML page:

```html
<script src="./widget/assistant.js"></script>
<script>
  AssistantWidget.init({
    apiBase: 'http://localhost:8000',
    apiKey: 'dev-local-key',
    assistantId: 'your-assistant-id'
  });
</script>
```

See `example.html` for a complete demo.

## API Reference

### Authentication

Protected endpoints require header:
```
x-api-key: <ASSISTANT_API_KEY>
```

### Endpoints

#### Health Check

```http
GET /health
```

Response:
```json
{"status": "ok"}
```

---

#### Create Assistant

```http
POST /assistants
Headers: x-api-key: <key>
Content-Type: application/json
```

Request:
```json
{
  "name": "Support Bot",
  "system_prompt": "You are a helpful support assistant.",
  "provider": "google",
  "temperature": 0.7,
  "vector_db": "chroma",
  "ocr_on": true
}
```

Response:
```json
{
  "id": "abc-123",
  "name": "Support Bot",
  "system_prompt": "You are a helpful support assistant.",
  "provider": "google",
  "temperature": 0.7,
  "vector_db": "chroma",
  "ocr_on": true,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

---

#### Get Assistant

```http
GET /assistants/{assistant_id}
Headers: x-api-key: <key>
```

---

#### List Assistants

```http
GET /assistants
Headers: x-api-key: <key>
```

Returns array of assistants.

---

#### Update Assistant

```http
PATCH /assistants/{assistant_id}
Headers: x-api-key: <key>
Content-Type: application/json
```

Request (all fields optional):
```json
{
  "name": "Updated Name",
  "temperature": 0.8
}
```

---

#### Delete Assistant

```http
DELETE /assistants/{assistant_id}
Headers: x-api-key: <key>
```

Returns 204 No Content.

---

#### Ingest Documents

```http
POST /ingest
Headers: x-api-key: <key>
Content-Type: multipart/form-data
```

Form data:
- `assistant_id` (required)
- `files[]` (optional): PDF, PNG, JPG, TXT, MD files
- `text` (optional): Direct text content
- `url` (optional): URL to fetch content from

Example with curl:
```bash
curl -X POST http://localhost:8000/ingest \
  -H "x-api-key: dev-local-key" \
  -F "assistant_id=abc-123" \
  -F "files=@document.pdf" \
  -F "text=Additional context here"
```

Response:
```json
{
  "ok": true,
  "stats": {
    "files_processed": 1,
    "chunks_created": 5,
    "bytes_processed": 12345
  }
}
```

---

#### Chat

```http
POST /chat
Content-Type: application/json
```

Request:
```json
{
  "assistant_id": "abc-123",
  "messages": [
    {"role": "user", "content": "What is in the documents?"}
  ],
  "stream": false
}
```

Response:
```json
{
  "answer": "Based on the documents...",
  "sources": [
    {
      "doc_id": "document.pdf",
      "chunk_preview": "Relevant excerpt...",
      "score": 0.85
    }
  ]
}
```

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `PORT` | Server port | 8000 |
| `LOG_LEVEL` | Logging level | INFO |
| `CORS_ORIGINS` | Allowed origins | * |
| `VECTOR_DB` | Vector database (chroma/faiss) | chroma |
| `CHROMA_DIR` | ChromaDB storage path | .chroma |
| `LLM_PROVIDER` | Default LLM provider | openai |
| `OPENAI_API_KEY` | OpenAI API key | - |
| `GOOGLE_API_KEY` | Google/Gemini API key | - |
| `GROQ_API_KEY` | Groq API key | - |
| `OCR_ENABLE` | Enable OCR | true |
| `OCR_LANGS` | Tesseract languages | eng |
| `ASSISTANT_API_KEY` | API authentication key | dev-local-key |
| `DATA_DIR` | Data directory | ./data |
| `DB_PATH` | SQLite database path | ./data/assistant.db |

### LLM Providers

#### OpenAI
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
```

#### Google Gemini
```env
LLM_PROVIDER=google
GOOGLE_API_KEY=AIza...
```

#### Groq
```env
LLM_PROVIDER=groq
GROQ_API_KEY=gsk_...
```

## Usage Examples

### 1. Create an Assistant

```bash
curl -X POST http://localhost:8000/assistants \
  -H "x-api-key: dev-local-key" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Documentation Bot",
    "system_prompt": "You are a helpful documentation assistant.",
    "provider": "google"
  }'
```

Response includes `assistant_id`.

### 2. Upload Knowledge Base

```bash
curl -X POST http://localhost:8000/ingest \
  -H "x-api-key: dev-local-key" \
  -F "assistant_id=<id-from-step-1>" \
  -F "files=@docs.pdf" \
  -F "text=Additional context about our product"
```

### 3. Chat

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "<id-from-step-1>",
    "messages": [
      {"role": "user", "content": "What does the documentation say about X?"}
    ]
  }'
```

### 4. Embed on Website

```html
<!DOCTYPE html>
<html>
<head>
  <title>My Site</title>
</head>
<body>
  <!-- Your content -->
  
  <!-- Assistant Widget -->
  <script src="http://localhost:8000/static/widget/assistant.js"></script>
  <script>
    AssistantWidget.init({
      apiBase: 'http://localhost:8000',
      apiKey: 'dev-local-key',
      assistantId: '<your-assistant-id>'
    });
  </script>
</body>
</html>
```

## Testing

Run tests:
```bash
cd server
pytest -v
```

Run specific test:
```bash
pytest tests/test_chat.py -v
```

With coverage:
```bash
pytest --cov=app --cov-report=html
```

## Docker Deployment

```bash
# Set environment variables in .env
cp server/.env.template server/.env
nano server/.env

# Start services
docker-compose up --build
```

Access at: http://localhost:8000

## Project Structure

```
assistant-popup/
├── server/
│   ├── app/
│   │   ├── main.py           # FastAPI app
│   │   ├── config.py          # Settings
│   │   ├── models.py          # Pydantic models
│   │   ├── db.py              # SQLAlchemy models
│   │   ├── llm.py             # LLM providers
│   │   ├── ocr.py             # OCR processing
│   │   ├── embeddings.py      # Embeddings & chunking
│   │   ├── vectorstore.py     # Vector DB
│   │   ├── retriever.py       # RAG retrieval
│   │   └── routes/
│   │       ├── health.py      # Health check
│   │       ├── assistants.py  # CRUD
│   │       ├── ingest.py      # Upload docs
│   │       └── chat.py        # Chat endpoint
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.template
├── widget/
│   └── assistant.js           # Embeddable widget
├── example.html               # Integration example
└── docker-compose.yml
```

## OCR Setup

### Ubuntu/Debian
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-eng
```

### macOS
```bash
brew install tesseract
```

### Windows
Download from: https://github.com/UB-Mannheim/tesseract/wiki

## Troubleshooting

### Server won't start
- Check Python version (3.11 or 3.12)
- Verify all environment variables in `.env`
- Check if port 8000 is available

### Chat returns errors
- Verify assistant exists (GET /assistants)
- Check LLM provider API key is valid
- Review server logs for details

### Widget not appearing
- Check browser console for errors
- Verify server is running (GET /health)
- Check CORS settings if on different domain

### OCR not working
- Verify Tesseract is installed: `tesseract --version`
- Set `OCR_ENABLE=true` in `.env`
- Check image/PDF file is readable

## Production Considerations

1. **Security**:
   - Change `ASSISTANT_API_KEY` to a strong secret
   - Use HTTPS
   - Restrict `CORS_ORIGINS` to specific domains

2. **Performance**:
   - Use production ASGI server (uvicorn with workers)
   - Consider Redis for caching
   - Scale horizontally with load balancer

3. **Monitoring**:
   - Collect structured JSON logs
   - Set up health check monitoring
   - Track API usage and costs

## License

MIT
