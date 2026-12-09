const pool = require('../config/database')
const logger = require('./logger')
const env = require('../config/envConfig')

const testConnection = async () => {

  try {
    const client = await pool.connect()

    // const result = await client.query('SELECT current_database(), current_user, inet_server_addr()')
    // const dbName = result.rows[0].current_database
    // const dbUser = result.rows[0].current_user
    // const dbLocation = result.rows[0].inet_server_addr

    const dbName = env.DB_NAME
    const dbUser = env.DB_USER
    const dbLocation = env.DB_LOCATION
    const nodeEnv = env.NODE_ENV
    const dbPort = env.DB_PORT

    logger.info(' ')
    logger.info('----------------testConnection result--------------------')
    logger.info('Database connection successful.')
    logger.info(` -> Location:     ${dbLocation}`)
    logger.info(` -> Database:     ${dbName}`)
    logger.info(` -> DB PORT :     ${dbPort}`)
    logger.info(` -> User    :     ${dbUser}`)
    logger.info(` -> Node Env:     ${nodeEnv}`)
    logger.info('----------------testConnection result--------------------')

    client.release()

    return true

  } catch (error) {
    logger.error('Database connection failed:', error)

    return false
  }
}

if (require.main === module) {
  testConnection().then(success => {
    pool.end()
    process.exit(success ? 0 : 1)
  })

}

module.exports = testConnection
