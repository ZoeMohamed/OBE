const bycrpt = require('bcryptjs')

const SALT_ROUNDS = 10

const hashPassword = async (password) => {
  return await bycrpt.hash(password, SALT_ROUNDS)
}

const comparePassword = async (password, hash) => {
  return await bycrpt.compare(password, hash)
}

module.exports = { hashPassword, comparePassword }
