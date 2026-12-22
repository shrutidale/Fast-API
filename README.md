# Fast API

The API uses an async SQLite database stored as `posts.db` in the project root.
The database and `posts` table are created automatically when the FastAPI
application starts. Posts are not loaded from a hard-coded seed; create and read
operations use the rows in `posts.db`.

Run the API from the project root with:

```powershell
uv run uvicorn fast_api.main:app --reload
```