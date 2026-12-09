const jwt = require('jsonwebtoken')
const crypto = require('crypto')
const { JWT_SECRET, JWT_EXPIRES_IN } = require('../config/envConfig.js')

const generateToken = (user) => {
  const jti = crypto.randomBytes(16).toString('hex')

  const payload = {
    jti,
    nama: user.nama,
    role: user.role,
  }

  if (user.nip) {
    payload.nip = user.nip
  } else if (user.nim) {
    payload.nim = user.nim
  }

  return jwt.sign(
    payload,
    JWT_SECRET,
    { expiresIn: JWT_EXPIRES_IN || '24h' },
  )
}

const verifyToken = (token) => {
  return jwt.verify(token, JWT_SECRET)
}

module.exports = { generateToken, verifyToken }
