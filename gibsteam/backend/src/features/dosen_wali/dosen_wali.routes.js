const express = require('express')
const router = express.Router()
const dosenWaliController = require('./dosen_wali.controller')
const validate = require('../../validations/dosen_wali.cekInput.middleware')

// const { authenticateToken } = require('../../middlewares/auth.middleware.js')
// router.use(authenticateToken)

router.get('/list/dosen-wali',
  dosenWaliController.getAllDosenWali)

router.get('/view/dosen-wali/:nip',
  dosenWaliController.getDosenWaliByNip)

router.post(
  '/add/dosen-wali',
  validate.validateCreateDosenWali,
  validate.handleValidationErrors,
  dosenWaliController.createDosenWali,
)

router.delete(
  '/delete/dosen-wali/:nip/:nim',
  validate.validateDeleteDosenWali,
  validate.handleValidationErrors,
  dosenWaliController.deleteDosenWali,
)

module.exports = router
