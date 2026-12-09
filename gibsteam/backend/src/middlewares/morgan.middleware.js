const morgan = require('morgan')
const env = require('../../utils/config/envConfig')

const morganMiddleware = (logger) => {
  morgan.token('body', (req) => {
    if (req.body && Object.keys(req.body).length > 0) {
      return JSON.stringify(req.body)
    }

    return '-'
  })

  const morganStream = {
    write: (message) => {
      logger.http(message.trim())
    },
  }

  const format =
    env.NODE_ENV === 'production'
      ? 'tiny'
      : ':method :url :status :res[content-length] - :response-time ms'
  // : ':method :url :status :res[content-length] - :response-time ms :body'

  return morgan(format, { stream: morganStream })
}

module.exports = { morganMiddleware }
