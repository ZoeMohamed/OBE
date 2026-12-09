const { body, param, validationResult } = require('express-validator')

const validateNilaiCpmkIdInParams = [
  param('nim')
    .notEmpty()
    .withMessage('NIM is required')
    .isNumeric()
    .withMessage('NIM must be numeric')
    .isLength({ min: 14, max: 14 })
    .withMessage('NIM must be exactly 14 digits'),

  param('id_mk_periode')
    .notEmpty()
    .withMessage('ID MK Periode is required')
    .isInt({ min: 1 })
    .withMessage('ID MK Periode must be a positive integer'),

  param('id_cpmk')
    .notEmpty()
    .withMessage('ID CPMK is required')
    .isString()
    .withMessage('ID CPMK must be a string')
    .isLength({ max: 10 })
    .withMessage('ID CPMK must not exceed 10 characters'),
]

const validateCreateNilaiCpmk = [
  body('nim')
    .notEmpty()
    .withMessage('NIM is required')
    .isNumeric()
    .withMessage('NIM must be numeric')
    .isLength({ min: 14, max: 14 })
    .withMessage('NIM must be exactly 14 digits'),

  body('id_mk_periode')
    .notEmpty()
    .withMessage('ID MK Periode is required')
    .isInt({ min: 1 })
    .withMessage('ID MK Periode must be a positive integer'),

  body('id_cpmk')
    .notEmpty()
    .withMessage('ID CPMK is required')
    .isString()
    .withMessage('ID CPMK must be a string')
    .isLength({ max: 10 })
    .withMessage('ID CPMK must not exceed 10 characters'),

  body('nilai')
    .notEmpty()
    .withMessage('Nilai is required')
    .isNumeric()
    .withMessage('Nilai must be a number')
    .custom((value) => {
      const numValue = parseFloat(value)

      if (numValue < 0 || numValue > 100) {
        throw new Error('Nilai must be between 0 and 100')
      }

      return true
    }),
]

const validateUpdateNilaiCpmk = [
  body('nilai')
    .notEmpty()
    .withMessage('Nilai is required')
    .isNumeric()
    .withMessage('Nilai must be a number')
    .custom((value) => {
      const numValue = parseFloat(value)

      if (numValue < 0 || numValue > 100) {
        throw new Error('Nilai must be between 0 and 100')
      }

      return true
    }),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    return res.status(400).json({
      success: false,
      errors: errors.array().map((error) => ({
        field: error.path,
        message: error.msg,
      })),
    })
  }

  next()
}

module.exports = {
  validateNilaiCpmkIdInParams,
  validateCreateNilaiCpmk,
  validateUpdateNilaiCpmk,
  handleValidationErrors,
}
