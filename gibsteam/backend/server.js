const express = require('express')

const userRoutes = require('./src/features/user/user.routes')
const plRoutes = require('./src/features/pl/pl.routes')
const mahasiswaRoutes = require('./src/features/mahasiswa/mahasiswa.routes')
const mkRoutes = require('./src/features/mk/mk.routes')
const cplRoutes = require('./src/features/cpl/cpl.routes')
const cpmkRoutes = require('./src/features/cpmk/cpmk.routes')
const bkRoutes = require('./src/features/bk/bk.routes')
const kurikulumRoutes = require('./src/features/kurikulum/kurikulum.routes')
const cplSndiktiRoutes = require('./src/features/cpl_sndikti/cpl_sndikti.routes')
const bkMkRoutes = require('./src/features/bk_mk/bk_mk.routes')
const cpmkMkRoutes = require('./src/features/cpmk_mk/cpmk_mk.routes')
const cplBkRoutes = require('./src/features/cpl_bk/cpl_bk.routes')
const nilaiMkRoutes = require('./src/features/nilai_mk/nilai_mk.routes')
const periodeRoutes = require('./src/features/periode/periode.routes')
const kurikulumMkRoutes = require('./src/features/kurikulum_mk/kurikulum_mk.routes')
const mkPeriode = require('./src/features/mk_periode/mk_periode.routes')
const bobotCpmk = require('./src/features/bobot_cpmk/bobot_cpmk.routes')
const nilaiCpmk = require('./src/features/nilai_cpmk/nilai_cpmk.routes')
const dosenRoutes = require('./src/features/dosen/dosen.routes')
const dosenWaliRoutes = require('./src/features/dosen_wali/dosen_wali.routes')

const { morganMiddleware } = require('./src/middlewares/morgan.middleware')
const logger = require('./utils/logger')
const errorHandler = require('./src/middlewares/error.middleware')
const { PORT } = require('./config/envConfig')
const pool = require('./utils/config/database')
const testConnection = require('./utils/testConnection')
const helmet = require('helmet')
const cors = require('cors')
// const prisma = require('./prisma/prisma')
// const rateLimit = require('express-rate-limit')

// const authLimiter = rateLimit({
//   windowMs: 15 * 60 * 1000,
//   max: 5,
//   message: 'Too many authentication attempts, please try again later.',
//   skipSuccessfulRequests: true,
// })
//
// const generalLimiter = rateLimit({
//   windowMs: 15 * 60 * 1000,
//   max: 100,
//   message: 'Too many requests, please try again later.',
// })

const corsOption = {
  origin: ['https://obelisk.ifundip.org', 'http://localhost:5173', 'https://741fd824abea.ngrok-free.app'],
  credentials: true,
}

const app = express()

app.use(helmet())
app.use(express.json())
app.use(morganMiddleware(logger))
app.use(cors(corsOption))

app.get('/health', async (req, res) => {
  try {
    const client = await pool.connect()

    client.release()
    res.status(200).json({ status: 'ok' })
  } catch (error) {
    logger.error('Health check failed:', error)
    res.status(500).json({ status: 'error', message: 'Database connection failed' })
  }
})

// app.use('/api', generalLimiter)
app.use('/api', userRoutes)
app.use('/api', plRoutes)
app.use('/api', mahasiswaRoutes)
app.use('/api', mkRoutes)
app.use('/api', cplRoutes)
app.use('/api', cpmkRoutes)
app.use('/api', bkRoutes)
app.use('/api', kurikulumRoutes)
app.use('/api', cplSndiktiRoutes)
app.use('/api', bkMkRoutes)
app.use('/api', cpmkMkRoutes)
app.use('/api', cplBkRoutes)
app.use('/api', nilaiMkRoutes)
app.use('/api', periodeRoutes)
app.use('/api', kurikulumMkRoutes)
app.use('/api', mkPeriode)
app.use('/api', bobotCpmk)
app.use('/api', nilaiCpmk)
app.use('/api', dosenRoutes)
app.use('/api', dosenWaliRoutes)

app.use((req, res) => {
  res.status(404).json({
    success: false,
    message: 'Route not found',
    path: req.originalUrl,
  })
})

app.use(errorHandler)

let runningServer

const shutdown = async (signal) => {
  logger.info(`Received ${signal}. Starting graceful shutdown...`)

  if (runningServer) {
    runningServer.close(async () => {
      logger.info('Express server closed.')

      try {
        await pool.end()
        logger.info('Database connection pool closed successfully.')
        // await prisma.$disconnect()
        // logger.info('Prisma client disconnect successfully.')
        process.exit(0)
      } catch (err) {
        logger.error('Error during database pool shutdown:', err)
        process.exit(1)
      }

    })
  } else {
    logger.warn('Server instance not available, attempting to close pool and exit.')

    try {
      await pool.end()
      logger.info('Database connection pool closed successfully.')
      // await prisma.$disconnect()
      // logger.info('Prisma client disconnect successfully.')
      process.exit(0)
    } catch (err) {
      logger.error('Error during database pool shutdown:', err)
      process.exit(1)
    }

  }
}

if (require.main === module) {
  testConnection().then(success => {
    if (!success) {
      logger.error('Failed to connect to database. Exiting...', { stack: 'error in testConnection server.js' })
      process.exit(1)
    }

    runningServer = app.listen(PORT, () => {
      logger.info(`Server running on PORT=${PORT}`)
    })
  })

  process.on('SIGINT', () => shutdown('SIGINT'))
  process.on('SIGTERM', () => shutdown('SIGTERM'))

}

module.exports = app
