# Fast API

The API uses an async SQLite database stored as `posts.db` in the project root.
The database and `posts` table are created automatically when the FastAPI
application starts. The existing example posts are inserted only when the table
is empty.

Run the API from the project root with:

```powershell
uv run uvicorn fast_api.main:app --reload
```