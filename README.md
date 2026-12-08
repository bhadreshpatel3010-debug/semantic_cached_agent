# Semantic Cached Agent

A Python example that uses Google Gemini and Redis to answer questions with a semantic cache. When a new question is close in meaning to a previously cached question, the agent returns the cached response without calling the Gemini chat model or executing tools again.

## Project Files

- `main.py` - runs the sample queries and prints cache hit/miss information.
- `agent.py` - connects Gemini, tools, and the semantic cache.
- `cache_manager.py` - creates embeddings and searches Redis for similar prompts.
- `config.py` - loads environment settings.
- `tools.py` - defines the Python tools available to the agent.
- `requirements.txt` - lists the Python dependencies.

## 1. Prerequisites

Install the following before running the project:

- Python 3.10 or later
- Redis server
- A Google Gemini API key

## 2. Clone the Repository

```powershell
git clone https://github.com/bhadreshpatel3010-debug/semantic_cached_agent.git
cd semantic_cached_agent
```

If the repository is already cloned, open it in a terminal and continue from the project directory.

## 3. Create a Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, allow script execution for the current process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## 4. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 5. Configure the Gemini API Key

Create a `.env` file in the project root:

```text
GEMINI_API_KEY=your_gemini_api_key
REDIS_URL=redis://localhost:6379/0
```

Replace `your_gemini_api_key` with your actual key. Do not commit the `.env` file or share your API key.

## 6. Start Redis

Start a local Redis server using your Redis installation or Redis service. The default configuration assumes Redis is available at:

```text
redis://localhost:6379/0
```

You can verify the connection with:

```powershell
redis-cli ping
```

The expected response is:

```text
PONG
```

## 7. Run the Demo

```powershell
python main.py
```

The demo sends four queries:

1. A Python list-versus-tuple question, causing a cache miss.
2. A rephrased version of the same question, causing a semantic cache hit.
3. A compound-interest calculation, causing a cache miss and tool execution.
4. A rephrased compound-interest calculation, causing a semantic cache hit.

## 8. Adjust Cache Settings

Cache behavior is configured in `config.py`:

```python
SIMILARITY_THRESHOLD = 0.90
CACHE_TTL_SECONDS = 3600
```

- `SIMILARITY_THRESHOLD`: minimum cosine similarity required for a cache hit.
- `CACHE_TTL_SECONDS`: cache entry lifetime in seconds.
- `CHAT_MODEL`: Gemini chat model used for cache misses.
- `EMBEDDING_MODEL`: Gemini model used to create prompt embeddings.

## 9. Clear the Cache

To remove all entries created by this project:

```powershell
redis-cli --scan --pattern "sem_cache:*" | ForEach-Object { redis-cli del $_ }
```

Or clear the entire local Redis database:

```powershell
redis-cli flushdb
```

Use `flushdb` carefully because it deletes every key in the selected Redis database.

## Troubleshooting

### Gemini API key is not set

Confirm that `.env` contains `GEMINI_API_KEY` and that `config.py` can load it with `python-dotenv`.

### Redis connection error

Check that Redis is running and verify the value of `REDIS_URL`. The local default is `redis://localhost:6379/0`.

### Cache never hits

Try lowering `SIMILARITY_THRESHOLD`, but remember that a lower threshold can accept less closely related prompts.
