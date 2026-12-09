const { body, param, validationResult } = require('express-validator')
const { ValidationError } = require('../../utils/AppError')

const validatePlIdInParams = [
  param('id_pl')
    .notEmpty().withMessage('PL ID is required.')
    .isString().withMessage('PL ID must be a string.')
    .isLength({ min: 1, max: 10 }).withMessage('PL ID cannot exceed 10 characters.'),
]

const validateCreatePl = [
  body('id_pl')
    .notEmpty().withMessage('id_pl is required.')
    .isString().withMessage('id_pl must be a string.')
    .isLength({ min: 1, max: 10 }).withMessage('PL ID cannot exceed 10 characters.'),
  body('deskripsi')
    .notEmpty().withMessage('deskripsi is required.')
    .isString().withMessage('deskripsi must be a string.'),
]

const validateUpdatePl = [
  body('deskripsi')
    .notEmpty().withMessage('deskripsi is required.')
    .isString().withMessage('deskripsi must be a string.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    throw new ValidationError('Validation error in PL.', errors.array().map(error => error.msg))

  }

  next()
}

module.exports = {
  validatePlIdInParams,
  validateCreatePl,
  validateUpdatePl,
  handleValidationErrors,
}
