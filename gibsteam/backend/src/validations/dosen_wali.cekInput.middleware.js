const { body, param, validationResult } = require('express-validator')
const { ValidationError } = require('../../utils/AppError')

const validateCreateDosenWali = [
  body('nip')
    .notEmpty().withMessage('nip is required.')
    .isString().withMessage('nip must be a string.'),
  body('nim')
    .notEmpty().withMessage('nim is required.')
    .isString().withMessage('nim must be a string.'),
]

const validateDeleteDosenWali = [
  param('nip')
    .notEmpty().withMessage('nip is required in URL parameter.')
    .isString().withMessage('nip must be a string.'),
  param('nim')
    .notEmpty().withMessage('nim is required in URL parameter.')
    .isString().withMessage('nim must be a string.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    throw new ValidationError('Validation error in dosen_wali.', errors.array().map(error => error.msg))
  }

  next()
}

module.exports = {
  validateCreateDosenWali,
  validateDeleteDosenWali,
  handleValidationErrors,
}
