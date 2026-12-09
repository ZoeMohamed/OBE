const { body, param, validationResult } = require('express-validator')
const logger = require('../../utils/logger')

const validateMkIdInParams = [
  param('id')
    .notEmpty().withMessage('Mata Kuliah ID is required.')
    .isString().withMessage('Mata Kuliah ID must be an integer.'),
]

const validateCreateMk = [
  body('kode_mk')
    .notEmpty().withMessage('kode_mk is required.')
    .isString().withMessage('kode_mk must be a string.'),
  body('nama_mk')
    .notEmpty().withMessage('nama_mk is required.')
    .isString().withMessage('nama_mk must be a string.'),
  body('deskripsi')
    .notEmpty().withMessage('deskripsi is required.')
    .isString().withMessage('deskripsi must be a string.'),
]

const validateUpdateMk = [
  body('kode_mk')
    .notEmpty().withMessage('kode_mk is required.')
    .isString().withMessage('kode_mk must be a string.'),
  body('nama_mk')
    .notEmpty().withMessage('nama_mk is required.')
    .isString().withMessage('nama_mk must be a string.'),
  body('deskripsi')
    .notEmpty().withMessage('deskripsi is required.')
    .isString().withMessage('deskripsi must be a string.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    logger.warn('validation error in mk', {
      stack: 'middleware validation error',
    })

    return res.status(400).json({ errors: errors.array() })
  }

  next()
}

module.exports = {
  validateMkIdInParams,
  validateCreateMk,
  validateUpdateMk,
  handleValidationErrors,
}
