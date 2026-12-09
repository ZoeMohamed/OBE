const express = require('express')
const router = express.Router()
const cpmkMkController = require('./cpmk_mk.controller')
const validate = require('../../validations/cpmk_mk.cekInput.middleware')

// const { authenticateToken } = require('../middleware/user.cekLogin.middleware')
// router.use(authenticateToken)

router.get('/list/cpmk-mk', cpmkMkController.getAllCpmkMk)

router.post(
  '/add/cpmk-mk',
  validate.validateCreateCpmkMk,
  validate.handleValidationErrors,
  cpmkMkController.createCpmkMk,
)

router.delete(
  '/delete/cpmk-mk/:id_cpmk/:id_mk',
  validate.validateDeleteCpmkMk,
  validate.handleValidationErrors,
  cpmkMkController.deleteCpmkMk,
)

module.exports = router
