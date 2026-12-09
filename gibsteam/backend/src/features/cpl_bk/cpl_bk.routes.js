const express = require('express')
const router = express.Router()
const cplBkController = require('./cpl_bk.controller')
const validate = require('../../validations/cpl_bk.cekInput.middleware')

// const { authenticateToken } = require('../middleware/user.cekLogin.middleware')
// router.use(authenticateToken)

router.get('/list/cpl-bk', cplBkController.getAllCplBk)

router.post(
  '/add/cpl-bk',
  validate.validateCreateCplBk,
  validate.handleValidationErrors,
  cplBkController.createCplBk,
)

router.put(
  '/update/cpl-bk/:id_cpl_lama/:id_bk_lama',
  validate.validateUpdateCplBk,
  validate.handleValidationErrors,
  cplBkController.updateCplBk,
)

router.delete(
  '/delete/cpl-bk/:id_cpl/:id_bk',
  validate.validateDeleteCplBk,
  validate.handleValidationErrors,
  cplBkController.deleteCplBk,
)

module.exports = router
