const { body, param, validationResult } = require('express-validator')
const logger = require('../../utils/logger')

const validateCplSndiktiIdInParams = [
  param('id_sn')
    .notEmpty().withMessage('CPL SNDIKTI ID is required.')
    .isString().withMessage('CPL SNDIKTI ID must be a string.'),
]

const validateCreateCplSndikti = [
  body('id_sn')
    .notEmpty().withMessage('id_sn is required.')
    .isString().withMessage('id_sn must be a string.'),
  body('aspek')
    .notEmpty().withMessage('aspek is required.')
    .isString().withMessage('aspek must be a string.'),
  body('deskripsi')
    .optional()
    .isString().withMessage('deskripsi must be a string.'),
  body('id_cpl')
    .optional()
    .isString().withMessage('id_cpl must be a string.'),
]

const validateUpdateCplSndikti = [
  body('aspek')
    .notEmpty().withMessage('aspek is required.')
    .isString().withMessage('aspek must be a string.'),
  body('deskripsi')
    .optional()
    .isString().withMessage('deskripsi must be a string.'),
  body('id_cpl')
    .optional()
    .isString().withMessage('id_cpl must be a string.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    logger.warn('validation error in cpl_sndikti', {
      stack: 'middleware validation error',
    })

    return res.status(400).json({ errors: errors.array() })
  }

  next()
}

module.exports = {
  validateCplSndiktiIdInParams,
  validateCreateCplSndikti,
  validateUpdateCplSndikti,
  handleValidationErrors,
}
