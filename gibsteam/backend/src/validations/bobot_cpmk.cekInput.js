const { body, param, validationResult } = require('express-validator')

const validateBobotCpmkIdInParams = [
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

const validateCreateBobotCpmk = [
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

  body('bobot_persen')
    .notEmpty()
    .withMessage('Bobot Persen is required')
    .isNumeric()
    .withMessage('Bobot Persen must be a number')
    .custom((value) => {
      const numValue = parseFloat(value)

      if (numValue < 0 || numValue > 100) {
        throw new Error('Bobot Persen must be between 0 and 100')
      }

      return true
    }),
]

const validateUpdateBobotCpmk = [
  body('bobot_persen')
    .notEmpty()
    .withMessage('Bobot Persen is required')
    .isNumeric()
    .withMessage('Bobot Persen must be a number')
    .custom((value) => {
      const numValue = parseFloat(value)

      if (numValue < 0 || numValue > 100) {
        throw new Error('Bobot Persen must be between 0 and 100')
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
  validateBobotCpmkIdInParams,
  validateCreateBobotCpmk,
  validateUpdateBobotCpmk,
  handleValidationErrors,
}
