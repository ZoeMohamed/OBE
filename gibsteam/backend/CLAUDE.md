# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
npm run start:dev          # Development server with hot reload (nodemon)
npm start                  # Production server
npm test                   # Run all tests
npm run test:serial        # Run tests serially (use when debugging parallel test issues)
npx jest __tests__/cpl.test.js              # Single test file
npx jest --testNamePattern="should create"  # Filter by test name
npx eslint .               # Lint
npx eslint . --fix         # Lint with auto-fix
npm run db:test            # Test DB connection
npm run db:migrate         # Run migrations
npm run db:backup          # Backup database
```

## Architecture

Express.js v5 REST API backed by PostgreSQL. All DB access uses **raw SQL via `pg` Pool** — Prisma is present (schema in `prisma/schema.prisma`) but its client is commented out everywhere; do not use it.

Feature modules live in `src/features/<name>/` and always have four files:
- `<name>.routes.js` — Express router, applies auth/validation middleware
- `<name>.controller.js` — parses request, delegates to service, sends response
- `<name>.service.js` — business logic, throws typed errors
- `<name>.model.js` — raw SQL queries against `pg` Pool

Supporting directories:
- `src/middlewares/` — auth, error handler, morgan, user-register guard
- `src/validations/` — `express-validator` chains per feature
- `utils/` — `AppError.js` (error classes), `logger.js` (Winston), `jwtHelper.js`, `hashHelper.js`, `config/` (database pool, env vars)
- `__tests__/` — Jest + Supertest integration tests (hit real DB)

## Key Conventions

**Route pattern**: `/api/<action>/<resource>` (e.g., `/api/list/cpl`, `/api/add/cpl`, `/api/update/cpl/:id`)

**Auth middleware**:
```javascript
const { authenticateToken, requireRole, isAdmin } = require('../../middlewares/auth.middleware')
router.get('/protected', authenticateToken, controller.method)
router.post('/admin-only', authenticateToken, isAdmin, controller.method)
router.post('/multi-role', authenticateToken, requireRole(['Admin', 'Dosen']), controller.method)
```
Roles: `Admin`, `Dosen`, `Mahasiswa`.

**Error handling** — always use classes from `utils/AppError.js`, never throw plain errors:
```javascript
const { NotFoundError, ConflictError, ValidationError } = require('../../../utils/AppError')
if (!item) throw new NotFoundError('Resource not found.')
```

**Response format**:
```javascript
res.status(200).json({ success: true, data })
res.status(201).json({ success: true, message: 'Created.', data })
// errors handled centrally by error.middleware → { success: false, message, errors }
```

**Imports**: CommonJS (`require`). Order: external → internal → error utils. Use `utils/config/envConfig.js` for env vars (not `config/envConfig.js`). Use `utils/logger.js` instead of `console.log`.

## Code Style (ESLint enforced)

- No semicolons
- Single quotes
- Trailing commas in multiline arrays/objects
- Prefix intentionally unused parameters with `_` (e.g., `_next`)

## Testing

Tests use Supertest against the real database — no mocking. Each test file ends with `afterAll(() => pool.end())`. Run `npm run test:serial` when tests fail due to connection pool exhaustion.
