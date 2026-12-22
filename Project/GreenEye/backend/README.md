# GreenEye API

Start from the repository root with Python 3.12 and the dependencies in the root requirements file.

```sh
python -m uvicorn server:app --host 127.0.0.1 --port 8765
```

The web client uses the same origin as the API. The native WeChat client uses the address in `frontend/miniprogram/config.js`. The optional [Nginx example](../deploy/nginx/greeneye.conf) assumes a host proxy and a loopback backend. Configure HTTPS and access restrictions before exposing it. Statistics and exports cover every device. There is no per-user access control.

## Modules

The FastAPI entry point lives in `src/greeneye/main.py`. The composition root in `bootstrap.py` wires three modules into a single process.

| Module | Responsibility |
| --- | --- |
| Recognition | Validate confidence, classify images and persist accepted records through a repository |
| Knowledge | Look up item names, categories and disposal instructions in the bilingual catalog |
| Statistics | Aggregate counts through a read-only SQL adapter and localize existing records |

Each module separates domain rules, application use cases, infrastructure adapters and HTTP routes. SQLAlchemy sessions commit or roll back one recognition at a time. A failed log write is logged without discarding a successful prediction. Model access is serialized within each worker. Use one worker to avoid duplicating model memory.

## Compatibility and language

Both `/api` and `/api/v1` serve the same routes. Open [Swagger UI](http://127.0.0.1:8765/docs) for the versioned API. Send Base64 JSON to `POST /api/v1/predict` or a multipart field named `file` to `POST /api/v1/predict/upload`. Each input is limited to 10 MiB, measured after Base64 encoding for JSON. The decoded image limit is 25 megapixels.

English is the default. Send `?lang=zh` for Chinese content. Application errors remain in English. The original Chinese model keys in `label` and `/labels` are stable identifiers. Show `display_name` to users. For example, use `GET /api/v1/guides/search?q=bottle` to find a guide by its English name. After changing `data/guides.json` and `data/translations.json`, run `node frontend/miniprogram/tests/sync-guide.js` to regenerate both client catalogs.

Run `python scripts/build_guides.py` to regenerate `data/guides.json` from `data/model_labels.json` and the rules in the script. This replaces the current guide file. Then sync the client catalogs as described above.

The default database is `greeneye_stats.db`. Set `GREENEYE_DB` to an alternative SQLite path. Back up existing databases before deployment. Startup applies Alembic migrations and adopts the original recognition_log table without rewriting its data. Server statistics include predictions with at least 5% confidence. Device history uses a 50% threshold.

## Verification

```sh
uv run --isolated --no-project --with-requirements backend/requirements-test.txt python -m pytest backend/tests
node frontend/miniprogram/tests/frontend.js
```

For a real inference test, install pytest and httpx alongside the full root requirements, set `GREENEYE_TEST_IMAGE` to a local image path and run `python -m pytest backend/tests`. All database tests use temporary files.
