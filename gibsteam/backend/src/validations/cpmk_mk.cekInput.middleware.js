const { body, param, validationResult } = require('express-validator')
const logger = require('../../utils/logger')

const validateCreateCpmkMk = [
  body('id_cpmk')
    .notEmpty().withMessage('id_cpmk is required.')
    .isString().withMessage('id_cpmk must be a string.'),
  body('id_mk') // use the kode_mk
    .notEmpty().withMessage('id_mk is required.')
    .isString().withMessage('id_mk must be a string.'),
]

const validateDeleteCpmkMk = [
  param('id_cpmk')
    .notEmpty().withMessage('id_cpmk is required in URL parameter.')
    .isString().withMessage('id_cpmk must be a string.'),
  param('id_mk')
    .notEmpty().withMessage('id_mk is required in URL parameter.')
    .isString().withMessage('id_mk must be a string.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    logger.warn('validation error in cpmk_mk', {
      stack: 'middleware validation error',
    })

    return res.status(400).json({ errors: errors.array() })
  }

  next()
}

module.exports = {
  validateCreateCpmkMk,
  validateDeleteCpmkMk,
  handleValidationErrors,
}
