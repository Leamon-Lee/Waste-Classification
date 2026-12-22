"""Compatibility entry point for uvicorn server:app."""

from backend.src.greeneye.main import app, create_app

__all__ = ["app", "create_app"]

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8765)
