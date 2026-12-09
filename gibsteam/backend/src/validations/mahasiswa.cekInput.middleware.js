const { body, param, validationResult } = require('express-validator')
const { ValidationError } = require('../../utils/AppError')

const valMhsIdInParams = [
  param('nim')
    .notEmpty().withMessage('Mhs nim is required.')
    .isString().withMessage('Mhs nim must be a string.'),
]

const valCreateMhs = [
  body('nim')
    .notEmpty().withMessage('nim is required.')
    .isString().withMessage('nim must be a string.'),
  body('nama')
    .notEmpty().withMessage('nama is required.')
    .isString().withMessage('nama must be a string.'),
]

const valUpdateMhs = [
  body('nama')
    .notEmpty().withMessage('nama is required')
    .isString().withMessage('nama must be a string.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    throw new ValidationError('Validation error in PL.', errors.array().map(error => error.msg))

  }

  next()
}

module.exports = {
  valMhsIdInParams,
  valCreateMhs,
  valUpdateMhs,
  handleValidationErrors,
}
