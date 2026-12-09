const { body, param, validationResult } = require('express-validator')
const { ValidationError } = require('../../utils/AppError')

const validateCplIdInParams = [
  param('id_cpl')
    .notEmpty().withMessage('CPL ID is required.')
    .isString().withMessage('CPL ID must be a string.')
    .isLength({ min: 1, max: 10 }).withMessage('CPL ID must be less than or equal to 10 characters.'),
]

const validateCreateCPL = [
  body('id_cpl')
    .notEmpty().withMessage('id_cpl is required.')
    .isString().withMessage('id_cpl must be a string.')
    .isLength({ min: 1, max: 10 }).withMessage('CPL ID must be less than or equal to 10 characters.'),
  body('deskripsi')
    .notEmpty().withMessage('deskripsi is required')
    .isString().withMessage('deskripsi must be a string'),
  body('id_pl')
    .optional({ values: 'falsy' })
    .isString().withMessage('id_pl must be a string')
    .isLength({ min: 1, max: 10 }).withMessage('PL ID must be less than or equal to 10 characters.'),
]

const validateUpdateCPL = [
  body('deskripsi')
    .notEmpty().withMessage('deskripsi is required')
    .isString().withMessage('deskripsi must be a string'),
  body('id_pl')
    .optional({ values: 'falsy' })
    .isString().withMessage('id_pl must be a string')
    .isLength({ min: 1, max: 10 }).withMessage('PL ID must be less than or equal to 10 characters.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    throw new ValidationError('Validation error in CPL.', errors.array().map(error => error.msg))
  }

  next()
}

module.exports = {
  validateCplIdInParams,
  validateCreateCPL,
  validateUpdateCPL,
  handleValidationErrors,
}
