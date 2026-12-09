# Gibsteam local development

This directory contains local copies extracted from the supplied Gibsteam frontend and backend archives. The local setup does not connect to the production API or production database.

## Services

- Frontend: http://localhost:5173
- Backend API: http://localhost:3001/api
- Backend health check: http://localhost:3001/health
- PostgreSQL: localhost:55432

PostgreSQL data is persisted under `.local/postgres-data`.

## Start

Run each command in a separate terminal:

```bash
cd /Users/zoemohamed/project/research-system/gibsteam
docker compose up -d postgres
```

```bash
cd /Users/zoemohamed/project/research-system/gibsteam/backend
npm start
```

```bash
cd /Users/zoemohamed/project/research-system/gibsteam/frontend
npm run dev
```

## Stop

Stop the frontend and backend with `Ctrl+C` in their terminals, then stop PostgreSQL:

```bash
cd /Users/zoemohamed/project/research-system/gibsteam
docker compose stop postgres
```

Use `docker compose down` if the container and Compose network should also be removed. The bind-mounted database files remain in `.local/postgres-data`.

## Reset the local database

Database initialization scripts only run when the data directory is empty. If an intentional clean reset is needed, stop the services, move `.local/postgres-data` to a backup location, and start PostgreSQL again. Do not point these commands at a production database.

## Verification

```bash
cd /Users/zoemohamed/project/research-system/gibsteam/backend
npm run db:test
```

```bash
cd /Users/zoemohamed/project/research-system/gibsteam/frontend
npm run build
```

