const { body, param, validationResult } = require('express-validator')
const logger = require('../../utils/logger')

const validateKurikulumIdInParams = [
  param('id_kurikulum')
    .notEmpty().withMessage('Kurikulum ID is required.')
    .isString().withMessage('Kurikulum ID must be a string.'),
]

const validateCreateKurikulum = [
  body('id_kurikulum')
    .notEmpty().withMessage('id_kurikulum is required.')
    .isString().withMessage('id_kurikulum must be a string.'),
  body('nama_kurikulum')
    .notEmpty().withMessage('nama_kurikulum is required.')
    .isString().withMessage('nama_kurikulum must be a string.'),
  body('tahun_mulai')
    .optional()
    .isInt().withMessage('tahun_mulai must be an integer.'),
  body('jumlah_sks_minimal')
    .optional()
    .isInt().withMessage('jumlah_sks_minimal must be an integer.'),
]

const validateUpdateKurikulum = [
  body('nama_kurikulum')
    .notEmpty().withMessage('nama_kurikulum is required.')
    .isString().withMessage('nama_kurikulum must be a string.'),
  body('tahun_mulai')
    .optional()
    .isInt().withMessage('tahun_mulai must be an integer.'),
  body('jumlah_sks_minimal')
    .optional()
    .isInt().withMessage('jumlah_sks_minimal must be an integer.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    logger.warn('validation error in kurikulum', {
      stack: 'middleware validation error',
    })

    return res.status(400).json({ errors: errors.array() })
  }

  next()
}

module.exports = {
  validateKurikulumIdInParams,
  validateCreateKurikulum,
  validateUpdateKurikulum,
  handleValidationErrors,
}
