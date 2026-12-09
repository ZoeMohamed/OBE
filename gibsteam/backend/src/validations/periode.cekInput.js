const { body, param, validationResult } = require('express-validator')
const { ValidationError } = require('../../utils/AppError')

const validatePeriodeIdInParams = [
  param('id_periode')
    .notEmpty().withMessage('Periode ID is required.')
    .isString().withMessage('Periode ID must be a string.')
    .isLength({ min: 5, max: 5 }).withMessage('Periode ID cannot exceed 5 characters.'),
]

const validateCreatePeriode = [
  body('id_periode')
    .notEmpty().withMessage('Periode ID is required.')
    .isString().withMessage('Periode ID must be a string.')
    .isLength({ min: 5, max: 5 }).withMessage('Periode ID cannot exceed 5 characters.'),
]

const validateUpdatePeriode = [
  body('id_periode')
    .notEmpty().withMessage('Periode ID is required.')
    .isString().withMessage('Periode ID must be a string.')
    .isLength({ min: 5, max: 5 }).withMessage('Periode ID cannot exceed 5 characters.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    throw new ValidationError('Validation error in Periode,', errors.array().map(error => error.msg))
  }

  next()
}

module.exports = {
  validatePeriodeIdInParams,
  validateCreatePeriode,
  validateUpdatePeriode,
  handleValidationErrors,
}
