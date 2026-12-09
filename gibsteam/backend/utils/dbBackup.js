const { spawn } = require('child_process')
const path = require('path')
const { DB_HOST, DB_USER, DB_NAME } = require('../config/envConfig')
const logger = require('./logger')

const BACKUP_DIR = path.join(process.cwd(), 'database/backup')

try {
  if (!require('fs').existsSync(BACKUP_DIR)) {
    require('fs').mkdirSync(BACKUP_DIR)
    logger.info(`Created directory: ${BACKUP_DIR}`)
  }
} catch (error) {
  logger.error('Failed to create backup directory:', error)
  process.exit(1)
}

const timestamp = new Date().toISOString().replace(/[:.]/g, '-')
// const backupFileName = path.join(BACKUP_DIR, `${DB_NAME}_${timestamp}.sql`)
const backupFileName = path.join(BACKUP_DIR, `${DB_NAME}.sql`)

const pgDumpArgs = [
  '-h',
  DB_HOST,
  '-U',
  DB_USER,
  '-d',
  DB_NAME,
  '-F',
  'p',
  '-f',
  backupFileName,
]

logger.info(`Starting backup of database '${DB_NAME}'...`)
logger.info(`Output file: ${backupFileName}`)

const pgDump = spawn('pg_dump', pgDumpArgs, { stdio: 'inherit' })

pgDump.on('error', (err) => {
  logger.error('Failed to start pg_dump process. Is pg_dump installed and accessible in your PATH?', err)
  process.exit(1)
})

pgDump.on('close', (code) => {
  if (code !== 0) {
    logger.error(`pg_dump process exited with code ${code} `, { stack: 'error in dbBackup.js' })
  } else {
    logger.info('Database backup completed successfully.')
  }

  process.exit(code)
})
