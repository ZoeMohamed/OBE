const { body, param, validationResult } = require('express-validator')
const logger = require('../../utils/logger')

const validateCreateBkMk = [
  body('id_bk')
    .notEmpty().withMessage('id_bk is required.')
    .isString().withMessage('id_bk must be a string.'),
  body('id_mk')
    .notEmpty().withMessage('id_mk is required.')
    .isString().withMessage('id_mk must be an string.'),
]

const validateUpdateBkMk = [
  param('id_bk_lama')
    .notEmpty().withMessage('id_bk_lama is required in URL parameter.')
    .isString().withMessage('id_bk_lama must be a string.'),
  param('id_mk_lama')
    .notEmpty().withMessage('id_mk_lama is required in URL parameter.')
    .isString().withMessage('id_mk_lama must be a string.'),
  body('id_bk_baru')
    .notEmpty().withMessage('id_bk_baru is required.')
    .isString().withMessage('id_bk_baru must be a string.'),
  body('id_mk_baru')
    .notEmpty().withMessage('id_mk_baru is required.')
    .isString().withMessage('id_mk_baru must be a string.'),
]

const validateDeleteBkMk = [
  param('id_bk')
    .notEmpty().withMessage('id_bk is required in URL parameter.')
    .isString().withMessage('id_bk must be a string.'),
  param('id_mk')
    .notEmpty().withMessage('id_mk is required in URL parameter.')
    .isString().withMessage('id_mk must be an string.'),
]

const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req)

  if (!errors.isEmpty()) {
    logger.warn('Validation error in bk_mk', {
      stack: 'middleware validation error',
    })

    return res.status(400).json({ errors: errors.array() })
  }

  next()
}

module.exports = {
  validateCreateBkMk,
  validateUpdateBkMk,
  validateDeleteBkMk,
  handleValidationErrors,
}
