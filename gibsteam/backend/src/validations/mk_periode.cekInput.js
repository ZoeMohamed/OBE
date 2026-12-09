const { body, param, validationResult } = require('express-validator')

const validateMkPeriodeIdInParams = [
  param('id_mk_periode')
    .notEmpty()
    .withMessage('ID MK Periode is required')
    .isInt({ min: 1 })
    .withMessage('ID MK Periode must be a positive integer'),
]

const validateCreateMkPeriode = [
  body('id_kurikulum')
    .notEmpty()
    .withMessage('ID Kurikulum is required')
    .isString()
    .withMessage('ID Kurikulum must be a string')
    .isLength({ max: 10 })
    .withMessage('ID Kurikulum must not exceed 10 characters'),

  body('kode_mk')
    .notEmpty()
    .withMessage('Kode MK is required')
    .isString()
    .withMessage('Kode MK must be a string')
    .isLength({ max: 10 })
    .withMessage('Kode MK must not exceed 10 characters'),

  body('id_periode')
    .notEmpty()
    .withMessage('ID Periode is required')
    .isString()
    .withMessage('ID Periode must be a string')
    .isLength({ max: 5 })
    .withMessage('ID Periode must not exceed 5 characters'),

  body('sks')
    .notEmpty()
    .withMessage('SKS is required')
    .isInt({ min: 1, max: 10 })
    .withMessage('SKS must be an integer between 1 and 10'),

  body('jenis_mk')
    .optional()
    .isString()
    .withMessage('Jenis MK must be a string')
    .isLength({ max: 10 })
    .withMessage('Jenis MK must not exceed 10 characters'),
]

const validateUpdateMkPeriode = [
  body('sks')
    .notEmpty()
    .withMessage('SKS is required')
    .isInt({ min: 1, max: 10 })
    .withMessage('SKS must be an integer between 1 and 10'),

  body('jenis_mk')
    .optional()
    .isString()
    .withMessage('Jenis MK must be a string')
    .isLength({ max: 10 })
    .withMessage('Jenis MK must not exceed 10 characters'),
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
  validateMkPeriodeIdInParams,
  validateCreateMkPeriode,
  validateUpdateMkPeriode,
  handleValidationErrors,
}
