const { body, param, validationResult } = require('express-validator')
const logger = require('../../utils/logger')

const validateCpmkIdInParams = [
  param('id_cpmk')
    .notEmpty().withMessage('CPMK ID is required in URL parameter.')
    .isString().withMessage('CPMK ID must be a string.'),
]

const validateCreateCPMK = [
  body('id_cpmk')
    .notEmpty().withMessage('id_cpmk is required.')
    .isString().withMessage('id_cpmk must be a string.'),
  body('deskripsi')
    .notEmpty().withMessage('deskripsi is required')
    .isString().withMessage('deskripsi must be a string'),
  body('id_cpl')
    .notEmpty().withMessage('id_cpl is required')
    .isString().withMessage('id_cpl must be a string'),
]

const validateUpdateCPMK = [
  body('deskripsi')
    .notEmpty().withMessage('deskripsi is required')
    .isString().withMessage('deskripsi must be a string'),
  body('id_cpl')
    .notEmpty().withMessage('id_cpl is required')
    .isString().withMessage('id_cpl must be a string'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    logger.warn('validation error in cpmk', {
      stack: 'middleware validation error',
    })

    return res.status(400).json({ errors: errors.array() })
  }

  next()
}

module.exports = {
  validateCpmkIdInParams,
  validateCreateCPMK,
  validateUpdateCPMK,
  handleValidationErrors,
}
