const ApiError = require('../../utils/ApiError')
const { AppError, ValidationError } = require('../../utils/AppError')
const logger = require('../../utils/logger')
const { NODE_ENV } = require('../../utils/config/envConfig')

const errorHandler = (error, req, res, next) => {
  let statusCode = 500
  let message = 'Internal Server Error'
  let responseData = {
    success: false,
    message: message,
  }

  if (error instanceof ValidationError) {
    statusCode = error.statusCode
    message = error.message
    responseData = {
      success: false,
      message: message,
      errors: error.errors,
    }
  }

  else if (error instanceof AppError) {
    statusCode = error.statusCode
    message = error.message
    responseData.message = message
  }

  else if (error instanceof ApiError) {
    statusCode = error.statusCode
    message = error.message
    responseData.message = message
  }

  else if (error.code && error.code.startsWith('P')) {
    switch (error.code) {

      case 'P2025':
        statusCode = 404
        message = 'Record not found.'
        break

      case 'P2002':
        statusCode = 409
        message = 'A record with this value already exists.'

        if (error.meta?.target) {
          message = `A record with this ${error.meta.target.join(', ')} already exists.`
        }

        break

      case 'P2003':
        statusCode = 400
        message = 'Invalid reference. The related record does not exist.'

        if (error.meta?.field_name) {
          message = `Invalid ${error.meta.field_name}. The related record does not exist.`
        }

        break

      case 'P2016':
        statusCode = 400
        message = 'Invalid query parameters.'
        break

      case 'P2001':
        statusCode = 404
        message = 'Related record not found.'
        break

      case 'P2014':
        statusCode = 400
        message = 'Cannot delete record because it has related records.'
        break

      case 'P2000':
        statusCode = 400
        message = 'The provided value is too long.'

        if (error.meta?.column_name) {
          message = `The value for ${error.meta.column_name} is too long.`
        }

        break

      default:
        statusCode = 400
        message = 'Database operation failed.'
        break
    }

    responseData.message = message
  }

  else if (error.code === '23505') {
    statusCode = 409
    message = 'Duplicate key violation.'
    responseData.message = message
  }

  else if (error.code && error.code.startsWith('23')) {
    statusCode = 400
    message = 'Database constraint violation.'
    responseData.message = message
  }

  let logLevel = 'error'

  if (statusCode >= 400 && statusCode < 500) {
    logLevel = 'warn'
  }

  const shouldLog = statusCode >= 500 || NODE_ENV === 'development'

  if (shouldLog) {
    const logMessage = 'caught in error.middleware: '

    const errorMeta = {
      timestamp: new Date().toISOString(),
      url: req.originalUrl,
      method: req.method,
      errorName: error.name,
      errorMessage: error.message,
      statusCode: statusCode,
      ...(error.code && { errorCode: error.code }),
      ...(error.detail && { detail: error.detail }),
      ...(error.errors && { validationErrors: error.errors }),
      ...(error.meta && { prismaMetadata: error.meta }),
    }

    const errorMetaProd = {
      timestamp: new Date().toISOString(),
      url: req.originalUrl,
      errorName: error.name,
      errorMessage: error.message,
      statusCode: statusCode,
    }

    if (NODE_ENV === 'development') {
      logger[logLevel](logMessage, { ...errorMeta, stack: error.stack })
      // logger[logLevel](logMessage, errorMeta)
    } else {
      logger[logLevel](logMessage, errorMetaProd)
    }
  }

  if (NODE_ENV === 'development') {
    responseData.stack = error.stack
    responseData.errorType = error.constructor.name

    if (error.meta) {
      responseData.prismaMetadata = error.meta
    }
  }

  return res.status(statusCode).json(responseData)
}

module.exports = errorHandler
