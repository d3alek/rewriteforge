# RewriteForge

A production-ready text rewriting service that transforms plain text into different styles (pirate, haiku, formal) using LLM technology.

## Features

- **Multiple Styles**: Pirate speak, haiku poetry, and formal business language
- **Smart Caching**: In-memory LRU cache reduces API calls and improves response time
- **Observability**: Built-in metrics tracking for cache performance and request monitoring
- **Flexible LLM Backend**: Adapter pattern supports OpenAI or local stub for development
- **Production Ready**: Docker containerized with health checks and structured logging

## Quick Start

### Using Docker Compose (Recommended)

```bash
# Start the service (uses stub adapter by default)
docker compose up

# Access the service
curl http://localhost:8000/health
```

The service will be available at `http://localhost:8000`

### Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the service
uvicorn app.main:app --reload

# The service will start on http://localhost:8000
```

## Configuration

All configuration is done via environment variables. Create a `.env` file or export variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `8000` | Server port |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `OPENAI_API_KEY` | `` | OpenAI API key. If empty, uses stub adapter |
| `CACHE_MAX_SIZE` | `1000` | Maximum number of cached entries |

### Using OpenAI

To use real OpenAI GPT models:

```bash
export OPENAI_API_KEY=sk-your-api-key-here
docker compose up
```

## API Reference

### POST /v1/rewrite

Rewrite text in a specified style.

**Request:**
```json
{
  "text": "Hello world",
  "style": "pirate"
}
```

**Parameters:**
- `text` (required): Text to rewrite (max 5000 characters)
- `style` (optional): One of `pirate`, `haiku`, `formal` (default: `formal`)

**Response (200):**
```json
{
  "original": "Hello world",
  "rewritten": "Ahoy there, world!",
  "style": "pirate",
  "cached": false
}
```

**Error Responses:**
- `400`: Invalid style or text exceeds 5000 characters
- `422`: Validation error (missing fields, empty text)
- `500`: Server error

**Examples:**

```bash
# Pirate style
curl -X POST http://localhost:8000/v1/rewrite \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, how are you?", "style": "pirate"}'

# Haiku style
curl -X POST http://localhost:8000/v1/rewrite \
  -H "Content-Type: application/json" \
  -d '{"text": "The sun rises in the morning", "style": "haiku"}'

# Formal style (default)
curl -X POST http://localhost:8000/v1/rewrite \
  -H "Content-Type: application/json" \
  -d '{"text": "hey whats up"}'
```

### GET /health

Health check endpoint for container orchestration.

**Response (200):**
```json
{
  "status": "ok"
}
```

### GET /metrics

Observability metrics for monitoring.

**Response (200):**
```json
{
  "rewrite_requests_total": 42,
  "cache_hits_total": 15,
  "cache_misses_total": 27,
  "llm_calls_total": 27
}
```

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/unit/test_cache.py

# Run with verbose output
pytest -v
```

Test coverage includes:
- **Unit tests**: Cache, adapters, validation, service logic
- **Integration tests**: Full API endpoints with request/response validation

## Code Quality

### Linting and Formatting

```bash
# Check code with Ruff
ruff check .

# Auto-fix issues
ruff check --fix .

# Format code
ruff format .
```

## Architecture

### Project Structure

```
rewriteforge/
├── app/
│   ├── main.py                 # FastAPI application and routes
│   ├── config.py               # Configuration management
│   ├── models.py               # Pydantic request/response models
│   ├── adapters/
│   │   ├── llm_adapter.py      # Abstract LLM interface
│   │   ├── openai_adapter.py   # OpenAI implementation
│   │   ├── stub_adapter.py     # Local stub for testing
│   │   └── factory.py          # Adapter factory
│   ├── services/
│   │   ├── cache.py            # LRU cache implementation
│   │   └── rewrite_service.py  # Business logic
│   └── observability/
│       └── metrics.py          # Metrics tracking
├── tests/
│   ├── unit/                   # Unit tests
│   └── integration/            # Integration tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

### Design Decisions

**1. Adapter Pattern for LLM Providers**
- Clean abstraction allows switching between OpenAI, Anthropic, or local models
- Stub adapter enables development without API keys
- Future-proof: easy to add new providers

**2. Prompt Engineering in Business Logic**
- Centralized prompt management in `RewriteService`
- Consistent behavior across all LLM providers
- Easier to test and maintain
- Adapters remain thin and truly swappable

**3. In-Memory LRU Cache**
- Simple and fast for MVP
- Thread-safe implementation
- No external dependencies
- Easy migration path to Redis for horizontal scaling

**4. FastAPI Framework**
- Async support for better performance
- Automatic OpenAPI documentation (visit `/docs`)
- Built-in request validation with Pydantic
- Modern Python with type hints

**5. Structured Logging**
- JSON format for easy parsing by log aggregation tools
- Request timing and context included
- Ready for production observability platforms

**6. Multi-stage Docker Build**
- Smaller final image size
- Faster builds with caching
- Security: runs as non-root user

## API Documentation

The service includes interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Performance Considerations

**Caching Strategy:**
- Cache key: SHA256 hash of (text, style)
- LRU eviction when cache is full
- Thread-safe for concurrent requests
- Default 1000 entry limit (configurable)

**Cache Hit Rate:**
Monitor via `/metrics` endpoint. High hit rates indicate effective caching.

## Next Steps (Future Enhancements)

Given more time, the following features would be prioritized:

### High Priority
1. **Redis Caching**: Distributed cache for horizontal scaling
2. **Rate Limiting**: Protect against abuse (per IP or API key)
3. **API Authentication**: API key-based auth for access control
4. **Request ID Tracing**: End-to-end request tracking for debugging

### Medium Priority
5. **Async Queue Mode**: Job-based processing for long-running requests
   - POST `/v1/rewrite/submit` → returns job ID
   - GET `/v1/rewrite/result/:id` → polls for completion
6. **Streaming Responses**: SSE for real-time token streaming
7. **Additional LLM Providers**: Anthropic Claude, local models (Ollama)
8. **Prometheus Metrics**: Export metrics in Prometheus format

### Nice to Have
9. **Custom Styles**: User-defined style prompts
10. **Batch Processing**: Rewrite multiple texts in one request
11. **Response Caching Headers**: HTTP cache control for CDN support
12. **WebSocket API**: Bidirectional communication for interactive use

## Production Deployment

### Environment Setup

```bash
# Set production environment variables
export OPENAI_API_KEY=sk-prod-key
export LOG_LEVEL=WARNING
export CACHE_MAX_SIZE=10000
```

### Docker Deployment

```bash
# Build and run
docker compose up -d

# View logs
docker compose logs -f

# Scale horizontally (requires Redis cache)
docker compose up -d --scale rewriteforge=3
```

### Health Checks

The service includes health check endpoints for orchestration platforms:

```bash
# Docker health check (automatic)
# Kubernetes readiness/liveness probe
curl http://localhost:8000/health
```

## License

MIT License - feel free to use this in your projects.

## Contributing

This is a demonstration project. For production use, consider the enhancements listed above.

