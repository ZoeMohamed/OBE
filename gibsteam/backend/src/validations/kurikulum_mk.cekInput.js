const { body, param, query, validationResult } = require('express-validator')
const { ValidationError } = require('../../utils/AppError')

const validateIdsInParams = [
  param('id_kurikulum')
    .notEmpty().withMessage('id_kurikulum in URL params is required.')
    .isString().withMessage('id_kurikulum must be a string.')
    .isLength({ max: 10 }).withMessage('id_kurikulum max length is 10 chars.'),
  param('kode_mk')
    .notEmpty().withMessage('kode_mk in URL params is required.')
    .isString().withMessage('kode_mk must be a string.')
    .isLength({ max: 10 }).withMessage('kode_mk max length is 10 chars.'),
]

const validateCreate = [
  body('id_kurikulum')
    .notEmpty().withMessage('id_kurikulum is required.')
    .isString().withMessage('id_kurikulum must be a string.')
    .isLength({ max: 10 }).withMessage('id_kurikulum max length is 10 chars.'),
  body('kode_mk')
    .notEmpty().withMessage('kode_mk is required.')
    .isString().withMessage('kode_mk must be a string.')
    .isLength({ max: 10 }).withMessage('kode_mk max length is 10 chars.'),
  body('sks')
    .notEmpty().withMessage('sks is required.')
    .isInt({ min: 1 }).withMessage('sks must be an integer greater than 0.'),
  body('semester')
    .notEmpty().withMessage('semester is required.')
    .isInt({ min: 1 }).withMessage('semester must be an integer greater than 0.'),
]

const validateUpdate = [
  body('sks')
    .notEmpty().withMessage('sks is required.')
    .isInt({ min: 1 }).withMessage('sks must be an integer greater than 0.'),
  body('semester')
    .notEmpty().withMessage('semester is required.')
    .isInt({ min: 1 }).withMessage('semester must be an integer greater than 0.'),
]

const validateQueryParams = [
  query('id_kurikulum')
    .optional()
    .isString().withMessage('id_kurikulum query must be a string.'),
  query('kode_mk')
    .optional()
    .isString().withMessage('kode_mk query must be a string.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    throw new ValidationError('Validation error in Kurikulum-MK.', errors.array().map(error => error.msg))
  }

  next()
}

module.exports = {
  validateIdsInParams,
  validateCreate,
  validateUpdate,
  validateQueryParams,
  handleValidationErrors,
}
