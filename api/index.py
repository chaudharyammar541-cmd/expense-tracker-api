from urllib.parse import parse_qs

from app.main import app as fastapi_app


async def app(scope, receive, send):
    # Vercel rewrites every request to this file, so restore the
    # original path that vercel.json passes in the query string.
    if scope["type"] == "http":
        query = parse_qs(scope.get("query_string", b"").decode())
        original = query.pop("__path", [None])[0]
        if original is not None:
            scope = dict(scope)
            scope["path"] = "/" + original.lstrip("/")
            scope["raw_path"] = scope["path"].encode()
            scope["query_string"] = "&".join(
                f"{key}={value}" for key, values in query.items() for value in values
            ).encode()
    await fastapi_app(scope, receive, send)
