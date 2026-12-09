const { body, param, validationResult } = require('express-validator')

const validateNilaiMkIdInParams = [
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
]

const validateCreateNilaiMk = [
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

  body('nilai_akhir')
    .notEmpty()
    .withMessage('Nilai Akhir is required')
    .isNumeric()
    .withMessage('Nilai Akhir must be a number')
    .custom((value) => {
      const numValue = parseFloat(value)

      if (numValue < 0 || numValue > 100) {
        throw new Error('Nilai Akhir must be between 0 and 100')
      }

      return true
    }),
]

const validateUpdateNilaiMk = [
  body('nilai_akhir')
    .notEmpty()
    .withMessage('Nilai Akhir is required')
    .isNumeric()
    .withMessage('Nilai Akhir must be a number')
    .custom((value) => {
      const numValue = parseFloat(value)

      if (numValue < 0 || numValue > 100) {
        throw new Error('Nilai Akhir must be between 0 and 100')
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
  validateNilaiMkIdInParams,
  validateCreateNilaiMk,
  validateUpdateNilaiMk,
  handleValidationErrors,
}
