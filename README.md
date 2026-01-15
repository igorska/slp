# NHTSA Vehicle Defect Analysis Agent

A LangChain-powered agent system that helps SLP attorneys quickly assess vehicle defect patterns by analyzing NHTSA complaints and recalls data.

## Features

- **VIN Lookup**: Enter a VIN to immediately see known defects and recalls
- **Symptom Search**: Search complaints by symptom description (e.g., "transmission slipping")
- **Geographic Analysis**: View complaint distribution maps to identify regional vs nationwide patterns
- **Trend Analysis**: Understand complaint volume trends over time for specific make/model/component combinations
- **Comprehensive Case Analysis**: Get complete case assessment answering all key questions in one query
- **Conversation Memory**: Maintains context across follow-up questions
- **Web Interface**: Modern React-based chat UI with streaming responses and conversation management

## Architecture

- **LangChain Agent**: Uses latest LangChain v1.2.0 with `create_agent` and LangGraph
- **PostgreSQL + pgvector**: Stores structured data with vector embeddings for semantic search
- **FastAPI**: REST API for agent interactions with streaming support
- **React Frontend**: Modern chat interface with real-time streaming responses
- **Docker Compose**: Containerized deployment for all services

## Quick Start

### Prerequisites

- Docker and Docker Compose
- OpenAI API key

### Setup

1. Clone the repository and navigate to the project directory:
```bash
cd slp
```

2. Create `.env` file from example:
```bash
cp .env.example .env
```

3. Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=your_actual_api_key_here
```

4. Start the services:
```bash
docker-compose up -d
```

5. Wait for PostgreSQL to be ready, then run data ingestion:
```bash
docker-compose run --rm ingestion
```

Or run ingestion manually:
```bash
docker-compose --profile ingestion up ingestion
```

6. (Optional) Start the frontend:
```bash
docker-compose --profile frontend up -d frontend
```

The frontend will be available at `http://localhost:3000`

### Data Ingestion

The ingestion process downloads and processes NHTSA data:

```bash
# Full ingestion
python -m ingestion.main

# Limit records (for testing)
python -m ingestion.main --limit 10000

# Force re-download
python -m ingestion.main --force
```

## Documentation

📖 **For lawyers and legal professionals, see [LAWYER_QUERY_GUIDE.md](./LAWYER_QUERY_GUIDE.md)**

The lawyer guide includes:
- Legal workflow patterns (intake, class action research, case assessment)
- Decision frameworks and case strength interpretation
- Real-world query examples for common legal scenarios
- Quick reference cards and decision matrices

📖 **For comprehensive technical documentation, see [USER_GUIDE.md](./USER_GUIDE.md)**

The user guide includes:
- All use case patterns organized by user role
- Query examples for every scenario
- Response interpretation guide
- Best practices and troubleshooting
- API reference

📖 **For testing information, see [TESTING.md](./TESTING.md)**

The testing guide includes:
- Comprehensive test coverage for all features
- Test structure and organization
- How to run tests
- Test status and results

📖 **Additional Documentation:**
- [ENGINEERING_ANALYSIS.md](./ENGINEERING_ANALYSIS.md) - Technical architecture and design decisions
- [VIN_ANALYSIS.md](./VIN_ANALYSIS.md) - VIN parsing and validation details

## API Usage

### Query the Agent

**POST** `/api/query`

Standard query endpoint (returns complete response):

```json
{
  "query": "My 2021 Honda Accord keeps having transmission problems",
  "conversation_id": null
}
```

Response:
```json
{
  "response": "Based on my analysis...",
  "conversation_id": "abc-123-def",
  "messages": [...]
}
```

### Stream Agent Responses

**POST** `/api/query/stream`

Streaming endpoint using Server-Sent Events (SSE) for real-time responses:

```json
{
  "query": "My 2021 Honda Accord keeps having transmission problems",
  "conversation_id": null
}
```

Returns SSE stream with chunks:
```
data: {"content": "Based", "done": false}

data: {"content": " on my", "done": false}

data: {"done": true, "conversation_id": "abc-123-def"}
```

### Follow-up Questions

Use the `conversation_id` from the first response:

```json
{
  "query": "What about 2020 models?",
  "conversation_id": "abc-123-def"
}
```

### Conversation Management

**GET** `/api/conversations`

List all conversations:
```json
{
  "conversations": [
    {
      "conversation_id": "abc-123-def",
      "title": "My 2021 Honda Accord keeps having...",
      "created_at": "2024-01-15T10:00:00",
      "updated_at": "2024-01-15T10:05:00",
      "preview": "Based on my analysis..."
    }
  ]
}
```

**GET** `/api/conversations/{conversation_id}`

Get a specific conversation with full message history.

**DELETE** `/api/conversations/{conversation_id}`

Delete a conversation.

### Health Check

**GET** `/api/health`

### Database Statistics

**GET** `/api/stats`

## User Stories

### Intake Coordinator
- **VIN Lookup**: Enter a client's VIN and immediately see if there are known defects
- **Natural Language Query**: "My 2021 Honda Accord has transmission problems" → comprehensive analysis

### Case Attorney
- **Symptom Search**: Search complaints by symptom to find similar cases
- **Geographic Analysis**: See map of where complaints are coming from

### Senior Partner
- **Trend Analysis**: Understand complaint volume trends over time for specific make/model/component combinations

## Project Structure

```
slp/
├── docker-compose.yml       # Docker Compose configuration (production)
├── docker-compose.dev.yml   # Docker Compose configuration (development)
├── Dockerfile               # Application Docker image
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
├── ingestion/              # Data ingestion pipeline
│   ├── downloader.py       # Downloads NHTSA data
│   ├── processor.py        # Processes CSV files
│   ├── loader.py           # Loads data into PostgreSQL
│   └── main.py             # Ingestion entry point
├── agent/                   # LangChain agent
│   ├── tools/               # Agent tools
│   │   ├── case_analysis.py    # Comprehensive case analysis
│   │   ├── vin_lookup.py        # VIN lookup
│   │   ├── symptom_search.py    # Symptom-based search
│   │   ├── geography.py         # Geographic analysis
│   │   ├── trends.py            # Trend analysis
│   │   ├── case_strength.py     # Case strength indicators
│   │   └── component_utils.py   # Component utilities
│   ├── agent.py            # Agent setup
│   ├── memory.py           # Conversation memory
│   └── prompts.py          # System prompts
├── api/                     # FastAPI application
│   ├── routes/
│   │   ├── agent.py        # Agent query endpoints
│   │   ├── conversations.py # Conversation management
│   │   └── data.py         # Data management endpoints
│   ├── models.py           # Pydantic models
│   └── main.py             # FastAPI app
├── database/               # Database models and schema
│   ├── models.py           # SQLAlchemy models
│   ├── schema.sql          # Database schema
│   └── connection.py       # DB connection
├── frontend/               # React frontend application
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── hooks/          # Custom React hooks
│   │   ├── services/       # API client
│   │   └── types/          # TypeScript types
│   ├── Dockerfile          # Frontend Docker image
│   └── package.json        # Node.js dependencies
├── tests/                  # Test suite
│   ├── test_vin_lookup.py
│   ├── test_symptom_search.py
│   ├── test_geographic_analysis.py
│   ├── test_trend_analysis.py
│   └── test_integration.py
└── config/                 # Configuration
    └── settings.py         # Application settings
```

## Development

### Development Mode (Recommended)

For development, both PostgreSQL and API run in Docker, but your code is mounted from your file system. This allows code changes to be reflected immediately with auto-reload, without rebuilding containers.

**Quick Start:**
```bash
./start-dev.sh
```

This script will:
- Start PostgreSQL and API in Docker
- Mount your code directories for live reloading
- Enable auto-reload (changes reflect immediately)

**Manual Setup:**

1. Start development services:
```bash
docker-compose -f docker-compose.dev.yml up -d
```

2. View logs:
```bash
docker-compose -f docker-compose.dev.yml logs -f api
```

3. Stop services:
```bash
docker-compose -f docker-compose.dev.yml down
```

**How it works:**
- Dependencies are installed in the Docker container (from Dockerfile)
- Your code directories (`agent/`, `api/`, `config/`, `database/`, `ingestion/`) are mounted from your file system
- When you edit code files, uvicorn's `--reload` flag automatically restarts the API
- No need to rebuild containers or restart services

**Benefits:**
- ✅ Code changes reflect immediately
- ✅ No need to rebuild Docker images
- ✅ Consistent environment (same as production)
- ✅ Easy to switch between dev and production

### Production Mode (Full Docker)

For production or testing the full Docker setup:

```bash
docker-compose up -d --build
```

To include the frontend:

```bash
docker-compose --profile frontend up -d --build
```

### Frontend Development

The frontend is a React + TypeScript application. For local development:

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000` and will connect to the API at `http://localhost:8000`.

See [frontend/README.md](./frontend/README.md) for more details.

### Local Development (without Docker)

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up PostgreSQL with pgvector extension

3. Create database and run schema:
```bash
psql -U postgres -d nhtsa_defects -f database/schema.sql
```

4. Set environment variables in `.env`

5. Run ingestion:
```bash
python -m ingestion.main
```

6. Start API:
```bash
python -m api.main
```

### Testing

Run the test suite:

```bash
# Using the test runner script
./tests/run_tests.sh

# Or using pytest directly
pytest tests/
```

See [TESTING.md](./TESTING.md) for comprehensive testing documentation.

### API Documentation

Once the API is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Technologies

### Backend
- **LangChain v1.2.0**: Latest agent framework with `create_agent`
- **LangGraph**: Graph-based agent runtime with memory
- **PostgreSQL + pgvector**: Vector similarity for semantic search
- **FastAPI**: Modern Python web framework with streaming support
- **SQLAlchemy**: ORM for database access
- **OpenAI**: LLM and embeddings

### Frontend
- **React 18**: UI framework
- **TypeScript**: Type safety
- **Vite**: Build tool and dev server
- **Tailwind CSS**: Styling
- **Server-Sent Events (SSE)**: Real-time streaming responses

## License

MIT
