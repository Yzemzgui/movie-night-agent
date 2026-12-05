# 🍿 Movie Night Agent

Ask a question about movies. An AI agent (Claude) explores a MongoDB database of 21k movies
through the official MongoDB MCP server, shows you the steps it took, then answers.

- `steps/`: the live demo, from a plain chatbot (step 1) to an MCP agent (step 4).
- `app/`: the deployed app. `agent.py` is the agent, `main.py` the web server, `index.html` the page.

## 1. Fork

Click **Fork** at the top right of this page.

## 2. Deploy on Railway

1. Go to [railway.com](https://railway.com) and log in with GitHub.
2. **New Project** → **Deploy from GitHub repo** → pick your fork `movie-night-agent`.
   First time: click **Configure GitHub App** and give Railway access to the repo.
3. Click the service → **Variables** → add:
   - `ANTHROPIC_API_KEY`
   - `MDB_MCP_CONNECTION_STRING`
4. **Settings** → **Networking** → **Generate Domain** (keep the suggested port).
5. Wait for the deploy to turn green in **Deployments** (2 to 3 minutes).

## 3. Open your URL on your phone

Try: "We are 4 friends, 2 hours max, one loves horror, one hates old movies. Suggest 3 movies."

## Try these questions

- We are 4 friends, 2 hours max, one loves horror, one hates old movies. Suggest 3 movies.
- Which director has the most movies rated above 8 on IMDb?
- What is the best rated movie released in 2004?
- Suggest 3 movies with their trailers. (It can't yet. That's your exercise.)

After adding the trailer tool:
- Suggest 3 horror movies from the 90s with their trailers.

## 4. Add your own tool

On GitHub, open `app/agent.py` and click the pencil. Paste this right below the line
`MY_TOOLS = {}`, with no indentation:

```python
import json, urllib.parse, urllib.request

def get_trailer(title: str, year: int) -> str:
    key = os.environ["TMDB_API_KEY"]
    search = urllib.parse.urlencode({"api_key": key, "query": title, "year": year})
    movies = json.load(urllib.request.urlopen(f"https://api.themoviedb.org/3/search/movie?{search}"))["results"]
    if not movies:
        return "No trailer found"
    videos = f"https://api.themoviedb.org/3/movie/{movies[0]['id']}/videos?api_key={key}"
    for video in json.load(urllib.request.urlopen(videos))["results"]:
        if video["site"] == "YouTube" and video["type"] == "Trailer":
            return f"https://www.youtube.com/watch?v={video['key']}"
    return "No trailer found"

MY_TOOLS["get_trailer"] = (get_trailer, {
    "name": "get_trailer",
    "description": "Get the YouTube URL of a movie's official trailer.",
    "input_schema": {"type": "object",
        "properties": {"title": {"type": "string"}, "year": {"type": "integer"}},
        "required": ["title", "year"]},
})
```

Add a `TMDB_API_KEY` variable in Railway (your service → **Variables**).

Click **Commit changes**. Railway redeploys by itself. Then ask:
"Suggest 3 horror movies from the 90s with their trailers."

Deploy failed? Railway → your service → **Deployments** → click the failed deploy → **View logs**.

## 5. Make it yours

- Change `SYSTEM_PROMPT` in `app/agent.py` to give the agent another personality.
- Point `MDB_MCP_CONNECTION_STRING` (Railway → Variables) at your own Atlas cluster.
  Use a read-only database user.

## 6. Go further

- Conversation memory: send the previous messages with each question.
- Stream the steps live instead of waiting for the final answer.
- More tools in `MY_TOOLS`.

## Run it locally

Needs uv and Node 22+.

```
cp .env.example .env    # then fill in your keys
npm install -g mongodb-mcp-server@3.4.0
uv run uvicorn app.main:app --reload
```
