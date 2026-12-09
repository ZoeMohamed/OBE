const { body, param, validationResult } = require('express-validator')
const logger = require('../../utils/logger')

const validateCreateCplBk = [
  body('id_cpl')
    .notEmpty().withMessage('id_cpl is required.')
    .isString().withMessage('id_cpl must be a string.'),
  body('id_bk')
    .notEmpty().withMessage('id_bk is required.')
    .isString().withMessage('id_bk must be a string.'),
]

const validateUpdateCplBk = [
  param('id_cpl_lama')
    .notEmpty().withMessage('id_cpl_lama is required in URL parameter.')
    .isString().withMessage('id_cpl_lama must be a string.'),
  param('id_bk_lama')
    .notEmpty().withMessage('id_bk_lama is required in URL parameter.')
    .isString().withMessage('id_bk_lama must be a string.'),
  body('id_cpl_baru')
    .notEmpty().withMessage('id_cpl_baru is required.')
    .isString().withMessage('id_cpl_baru must be a string.'),
  body('id_bk_baru')
    .notEmpty().withMessage('id_bk_baru is required.')
    .isString().withMessage('id_bk_baru must be a string.'),
]

const validateDeleteCplBk = [
  param('id_cpl')
    .notEmpty().withMessage('id_cpl is required in URL parameter.')
    .isString().withMessage('id_cpl must be a string.'),
  param('id_bk')
    .notEmpty().withMessage('id_bk is required in URL parameter.')
    .isString().withMessage('id_bk must be a string.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    logger.warn('validation error in cpl_bk', {
      stack: 'middleware validation error',
    })

    return res.status(400).json({ errors: errors.array() })
  }

  next()
}

module.exports = {
  validateCreateCplBk,
  validateUpdateCplBk,
  validateDeleteCplBk,
  handleValidationErrors,
}
