const express = require('express')
const router = express.Router()
const cpmkController = require('./cpmk.controller')
// const { authenticateToken } = require('../middleware/user.cekLogin.middleware')
const validate = require('../../validations/cpmk.cekInput.middleware')

// router.use(authenticateToken)

router.get('/list/cpmk', cpmkController.getAllCpmk)

router.post(
  '/add/cpmk',
  validate.validateCreateCPMK,
  validate.handleValidationErrors,
  cpmkController.createCpmk,
)

router.get(
  '/view/cpmk/:id_cpmk',
  validate.validateCpmkIdInParams,
  validate.handleValidationErrors,
  cpmkController.getCpmkById,
)

router.put(
  '/update/cpmk/:id_cpmk',
  validate.validateCpmkIdInParams,
  validate.validateUpdateCPMK,
  validate.handleValidationErrors,
  cpmkController.updateCpmk,
)

router.delete(
  '/delete/cpmk/:id_cpmk',
  validate.validateCpmkIdInParams,
  validate.handleValidationErrors,
  cpmkController.deleteCpmk,
)

module.exports = router
