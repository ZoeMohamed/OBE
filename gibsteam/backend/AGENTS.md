# AGENTS.md - AI Coding Agent Guidelines

This document provides guidelines for AI coding agents working on the SPMI Backend V2 codebase.

## Project Overview

- **Framework**: Express.js v5.1.0 (Node.js backend API)
- **Language**: JavaScript (ES latest with CommonJS modules)
- **Database**: PostgreSQL via `pg` driver (raw SQL queries)
- **ORM**: Prisma (schema defined but currently using raw SQL)
- **Auth**: JWT-based with role-based access control (Admin, Dosen, Mahasiswa)

## Build/Lint/Test Commands

```bash
npm run start:dev          # Development server (hot reload)
npm start                  # Production server
npm test                   # Run all tests
npm run test:serial        # Run tests serially (for debugging)
npx jest __tests__/cpl.test.js                    # Single test file
npx jest --testNamePattern="should create"        # Test by name
npx jest --testPathPattern="user"                 # Tests matching pattern
npx eslint .               # Lint code
npx eslint . --fix         # Lint with auto-fix
npm run db:test            # Test database connection
npm run db:migrate         # Run migrations
npm run db:backup          # Backup database
```

## Project Structure

```
├── server.js              # Main entry point
├── src/features/          # Feature modules (routes, controller, service, model)
├── src/middlewares/       # Express middlewares
├── src/validations/       # Input validation
├── utils/                 # Utilities (logger, errors, helpers)
├── __tests__/             # Jest test files
```

## Code Style (ESLint enforced)

- **No semicolons** at end of statements
- **Single quotes** for strings
- **Trailing commas** in multiline arrays/objects
- **No trailing whitespace**
- **Blank lines** before/after control structures and return statements

## Imports (CommonJS)

```javascript
const express = require('express')                              // External
const pool = require('../../../config/database')                // Internal
const { NotFoundError } = require('../../../utils/AppError')    // Errors
```

## Naming Conventions

- **Files**: `<name>.type.js` (e.g., `cpl.controller.js`, `auth.middleware.js`)
- **Variables/Functions**: `camelCase`
- **Routes**: `/api/<action>/<resource>` (e.g., `/api/list/cpl`, `/api/add/cpl`)
- **Database columns**: `snake_case` (e.g., `id_cpl`, `id_pl`)

## Feature Module Pattern

Each feature in `src/features/<name>/` has: `<name>.routes.js`, `<name>.controller.js`, `<name>.service.js`, `<name>.model.js`

**Controller** - handles requests, delegates to service:
```javascript
const getAll = async (req, res, next) => {
  try {
    const data = await service.getAll(req.query)
    res.status(200).json({ success: true, data })
  } catch (error) { next(error) }
}
```

**Service** - business logic, throws errors:
```javascript
const getById = async (paramData) => {
  const item = await model.findById(paramData)
  if (!item) throw new ApiError(404, 'Not found.')
  return item
}
```

**Model** - raw SQL with pg Pool:
```javascript
const findById = async ({ id }) => {
  const result = await pool.query('SELECT * FROM table WHERE id = $1', [id])
  return result.rows[0] || null
}
```

## Error Handling

Use classes from `utils/AppError.js`:
- `ValidationError` / `BadRequestError` (400)
- `UnauthorizedError` (401)
- `ForbiddenError` (403)
- `NotFoundError` (404)
- `ConflictError` (409)
- `TooManyRequestsError` (429)
- `InternalServerError` (500)

```javascript
const { NotFoundError, ConflictError } = require('../../../utils/AppError')
if (!resource) throw new NotFoundError('Resource not found')
```

## Response Format

```javascript
res.status(200).json({ success: true, data })
res.status(201).json({ success: true, message: 'Created.', data })
// Errors: { success: false, message: 'Error', errors: [...] }
```

## Auth & Authorization

```javascript
const { authenticateToken, requireRole, isAdmin } = require('../../middlewares/auth.middleware')
router.get('/protected', authenticateToken, controller.method)
router.post('/admin', authenticateToken, isAdmin, controller.method)
router.post('/multi', authenticateToken, requireRole(['Admin', 'Dosen']), controller.method)
```

## Validation

Use `express-validator`:
```javascript
const { body } = require('express-validator')
const validateCreate = [
  body('field').notEmpty().withMessage('Required'),
]
```

## Testing

```javascript
const request = require('supertest')
const app = require('../server')
const pool = require('../config/database')

describe('API', () => {
  afterAll(() => pool.end())
  it('should return 200', async () => {
    const res = await request(app).get('/api/list/feature')
    expect(res.statusCode).toBe(200)
  })
})
```

## Important Notes

1. Uses raw SQL with `pg` Pool (Prisma code is commented out)
2. Prefix unused args with underscore (e.g., `_next`) for ESLint
3. Use `logger` from `utils/logger.js`, not `console.log`
4. Environment variables via `utils/config/envConfig.js`
5. API docs in `openapi.yaml`
