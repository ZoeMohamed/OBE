const jwt = require('jsonwebtoken')
const { JWT_SECRET } = require('../../utils/config/envConfig')
const logger = require('../../utils/logger')
const { UnauthorizedError, ForbiddenError, InternalServerError } = require('../../utils/AppError')

if (!JWT_SECRET) {
  throw new InternalServerError('JWT_SECRET environment variable is required')
}

const authenticateToken = (req, res, next) => {
  const authHeader = req.headers['authorization']

  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    throw new UnauthorizedError('Access token required.')
  }

  const token = authHeader.split(' ')[1]

  if (!token) {
    throw new UnauthorizedError('Access token required.')
  }

  try {
    const decoded = jwt.verify(token, JWT_SECRET)

    req.user = {
      id: decoded.nip || decoded.nim,
      nip: decoded.nip,
      nim: decoded.nim,
      nama: decoded.nama,
      role: decoded.role || 'Mahasiswa',
      userType: decoded.nip ? 'dosen' : 'mahasiswa',
      jti: decoded.jti,
    }

    logger.debug(`User authenticated: ${req.user.id} (${req.user.role})`)
    next()
  } catch (err) {
    logger.error('JWT verification error:', err)

    if (err.name === 'TokenExpiredError') {
      throw new UnauthorizedError('Token has expired.')
    }

    throw new UnauthorizedError('Invalid or malformed token.')
  }
}

const optionalAuth = (req, res, next) => {
  const authHeader = req.headers['authorization']

  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    req.user = null

    return next()
  }

  const token = authHeader.split(' ')[1]

  if (!token) {
    req.user = null

    return next()
  }

  try {
    const decoded = jwt.verify(token, JWT_SECRET)

    req.user = {
      id: decoded.nip || decoded.nim,
      nip: decoded.nip,
      nim: decoded.nim,
      nama: decoded.nama,
      role: decoded.role || 'Mahasiswa',
      userType: decoded.nip ? 'dosen' : 'mahasiswa',
      jti: decoded.jti,
    }

    logger.debug(`Optional auth - User: ${req.user.id} (${req.user.role})`)
  } catch (err) {
    logger.warn('Optional auth - Invalid token:', err.message)
    req.user = null
  }

  next()
}

const requireRole = (allowedRoles) => {
  if (!Array.isArray(allowedRoles) || allowedRoles.length === 0) {
    throw new Error('requireRole: allowedRoles must be a non-empty array')
  }

  return (req, res, next) => {
    if (!req.user) {
      throw new UnauthorizedError('Authentication required.')
    }

    if (!allowedRoles.includes(req.user.role)) {
      logger.warn(`Access denied for user ${req.user.id} (${req.user.role}) - Required: ${allowedRoles.join(', ')}`)
      throw new ForbiddenError(`Access denied. Required role: ${allowedRoles.join(' or ')}`)
    }

    logger.debug(`Role check passed: ${req.user.role} in [${allowedRoles.join(', ')}]`)
    next()
  }
}

const isAdmin = (req, res, next) => {
  if (!req.user) {
    throw new UnauthorizedError('Authentication required.')
  }

  if (req.user.role !== 'Admin') {
    logger.warn(`Admin access denied for user ${req.user.id} (${req.user.role})`)
    throw new ForbiddenError('Access denied. Admin only.')
  }

  logger.debug(`Admin check passed for user ${req.user.id}`)
  next()
}

const isDosen = (req, res, next) => {
  if (!req.user) {
    throw new UnauthorizedError('Authentication required.')
  }

  if (req.user.role !== 'Dosen') {
    logger.warn(`Dosen access denied for user ${req.user.id} (${req.user.role})`)
    throw new ForbiddenError('Access denied. Dosen only.')
  }

  logger.debug(`Dosen check passed for user ${req.user.id}`)
  next()
}

const isAdminOrDosen = (req, res, next) => {
  if (!req.user) {
    throw new UnauthorizedError('Authentication required.')
  }

  if (req.user.role !== 'Admin' && req.user.role !== 'Dosen') {
    logger.warn(`Admin/Dosen access denied for user ${req.user.id} (${req.user.role})`)
    throw new ForbiddenError('Access denied. Admin or Dosen only.')
  }

  logger.debug(`Admin/Dosen check passed for user ${req.user.id} (${req.user.role})`)
  next()
}

const requireOwnership = (paramKey) => {
  if (!paramKey || typeof paramKey !== 'string') {
    throw new Error('requireOwnership: paramKey must be a non-empty string')
  }

  return (req, res, next) => {
    if (!req.user) {
      throw new UnauthorizedError('Authentication required.')
    }

    if (req.user.role === 'Admin' || req.user.role === 'Dosen') {
      logger.debug(`Ownership check bypassed for ${req.user.role}: ${req.user.id}`)

      return next()
    }

    const resourceId = req.params[paramKey] || req.body[paramKey] || req.query[paramKey]

    if (!resourceId) {
      logger.warn(`Ownership check failed: ${paramKey} not found in request`)
      throw new ForbiddenError('Access denied. Cannot verify ownership.')
    }

    if (req.user.id !== resourceId) {
      logger.warn(`Ownership check failed: ${req.user.id} tried to access ${resourceId}`)
      throw new ForbiddenError('Access denied. You can only access your own data.')
    }

    logger.debug(`Ownership check passed: ${req.user.id} accessing own data`)
    next()
  }
}

const canAccessNilaiMk = (req, res, next) => {
  if (!req.user) {
    throw new UnauthorizedError('Authentication required.')
  }

  if (req.user.role === 'Admin' || req.user.role === 'Dosen') {
    return next()
  }

  if (req.user.role === 'Mahasiswa') {
    const nim = req.params.nim || req.body.nim || req.query.nim

    if (!nim) {
      return next()
    }

    if (req.user.nim !== nim) {
      logger.warn(`Nilai access denied: ${req.user.nim} tried to access grades of ${nim}`)
      throw new ForbiddenError('Access denied. You can only view your own grades.')
    }
  }

  next()
}

const attachRoleContext = (req, res, next) => {
  if (req.user) {
    req.roleContext = {
      isAdmin: req.user.role === 'Admin',
      isDosen: req.user.role === 'Dosen',
      isMahasiswa: req.user.role === 'Mahasiswa',
      userId: req.user.id,
    }
  } else {
    req.roleContext = {
      isAdmin: false,
      isDosen: false,
      isMahasiswa: false,
      userId: null,
    }
  }

  next()
}

module.exports = {
  authenticateToken,
  optionalAuth,
  requireRole,
  isAdmin,
  isDosen,
  isAdminOrDosen,
  requireOwnership,
  canAccessNilaiMk,
  attachRoleContext,
}
