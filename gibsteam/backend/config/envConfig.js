require('dotenv').config()
// const fs = require('fs')

let DB_NAME = process.env.DB_NAME
const DB_HOST = process.env.DB_HOST
const DB_PORT = process.env.DB_PORT
const DB_USER = process.env.DB_USER
const DB_PASSWORD = process.env.DB_PASSWORD
const DB_LOCATION = process.env.DB_LOCATION
const JWT_SECRET = process.env.JWT_SECRET
const JWT_EXPIRES_IN = process.env.JWT_EXPIRES_IN
const PORT = process.env.PORT || 3000
const NODE_ENV = process.env.NODE_ENV || 'development'
const LOG_LEVEL = process.env.LOG_LEVEL || 'debug'

const requiredEnvVars = ['DB_HOST', 'DB_NAME', 'DB_USER', 'DB_PASSWORD', 'JWT_SECRET']
const missing = requiredEnvVars.filter(v => !process.env[v])

if (missing.length > 0) {
  throw new Error(`Missing required environment variables: ${missing.join(', ')}`)
}

if ((NODE_ENV === 'development' || NODE_ENV === 'test') && process.env.DB_NAME_TEST) {
  DB_NAME = process.env.DB_NAME_TEST
}

const DATABASE_URL = `postgresql://${DB_USER}:${DB_PASSWORD}@${DB_HOST}:${DB_PORT}/${DB_NAME}?schema=public`

// let envContent = ''

// if (fs.existsSync('.env')) {
//   envContent = fs.readFileSync('.env', 'utf8')
// }
//
// const dbUrl = /^DATABASE_URL=.*$/m
//
// if (dbUrl.test(envContent)) {
//   envContent = envContent.replace(dbUrl, `DATABASE_URL="${DATABASE_URL}"`)
// } else {
//   envContent += `\nDATABASE_URL="${DATABASE_URL}"\n`
// }
//
// fs.writeFileSync('.env', envContent)

module.exports = {
  DB_HOST,
  DB_NAME,
  DB_PORT,
  DB_USER,
  DB_PASSWORD,
  JWT_EXPIRES_IN,
  JWT_SECRET,
  PORT,
  NODE_ENV,
  LOG_LEVEL,
  DB_LOCATION,
  DATABASE_URL,
}
