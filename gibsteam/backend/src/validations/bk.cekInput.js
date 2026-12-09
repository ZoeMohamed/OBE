const { body, param, validationResult } = require('express-validator')
const logger = require('../../utils/logger')

const validateBkIdInParams = [
  param('id_bk')
    .notEmpty().withMessage('BK ID is required.')
    .isString().withMessage('BK ID must be a string.')
    .isLength({ min: 1, max: 5 }).withMessage('BK ID must be less or equal than 5 char.'),
]

const validateCreateBk = [
  body('id_bk')
    .notEmpty().withMessage('id_bk is required.')
    .isString().withMessage('id_bk must be a string.')
    .isLength({ min: 1, max: 5 }).withMessage('BK ID must be less or equal than 5 char.'),
  body('nama')
    .notEmpty().withMessage('nama is required.')
    .isString().withMessage('nama must be a string.')
    .isLength({ min: 1, max: 50 }).withMessage('nama in BK must be less or equal than 50 char.'),
  body('deskripsi')
    .optional()
    .isString().withMessage('deskripsi must be a string.'),
]

const validateUpdateBk = [
  body('nama')
    .notEmpty().withMessage('nama is required.')
    .isString().withMessage('nama must be a string.')
    .isLength({ min: 1, max: 50 }).withMessage('nama in BK must be less or equal than 50 char.'),
  body('deskripsi')
    .optional()
    .isString().withMessage('deskripsi must be a string.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {

    logger.warn('validation error in bk', {
      stack: 'middleware validation error',
    })

    return res.status(400).json({ errors: errors.array() })
  }

  next()
}

module.exports = {
  validateBkIdInParams,
  validateCreateBk,
  validateUpdateBk,
  handleValidationErrors,
}
