const express = require('express')
const router = express.Router()
const cplSndiktiController = require('./cpl_sndikti.controller')
const validate = require('../../validations/cpl_sndikti.cekInput.middleware')
// const { authenticateToken } = require('../middleware/user.cekLogin.middleware')

// router.use(authenticateToken)

router.get('/list/cpl-sndikti', cplSndiktiController.getAllCplSndikti)

router.post(
  '/add/cpl-sndikti',
  validate.validateCreateCplSndikti,
  validate.handleValidationErrors,
  cplSndiktiController.createCplSndikti,
)

router.get(
  '/view/cpl-sndikti/:id_sn',
  validate.validateCplSndiktiIdInParams,
  validate.handleValidationErrors,
  cplSndiktiController.getCplSndiktiById,
)

router.put(
  '/update/cpl-sndikti/:id_sn',
  validate.validateCplSndiktiIdInParams,
  validate.validateUpdateCplSndikti,
  validate.handleValidationErrors,
  cplSndiktiController.updateCplSndikti,
)

router.delete(
  '/delete/cpl-sndikti/:id_sn',
  validate.validateCplSndiktiIdInParams,
  validate.handleValidationErrors,
  cplSndiktiController.deleteCplSndikti,
)

module.exports = router
