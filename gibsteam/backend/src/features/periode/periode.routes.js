const express = require('express')
const router = express.Router()
const periodeController = require('./periode.controller')
// const { authenticateToken } = require('../middleware/user.cekLogin.middleware')
const validate = require('../../validations/periode.cekInput')

// routter.use(authenticateToken)

router.get('/list/periode',
  periodeController.getAllPeriode,
)

router.get('/view/periode/:id_periode',
  validate.validatePeriodeIdInParams,
  validate.handleValidationErrors,
  periodeController.getPeriodeById,
)

router.post('/add/periode',
  validate.validateCreatePeriode,
  validate.handleValidationErrors,
  periodeController.createPeriode,
)

router.put('/update/periode/:id_periode',
  validate.validatePeriodeIdInParams,
  validate.validateUpdatePeriode,
  validate.handleValidationErrors,
  periodeController.updatePeriode,
)

router.delete('/delete/periode/:id_periode',
  validate.validatePeriodeIdInParams,
  validate.handleValidationErrors,
  periodeController.deletePeriode,
)

module.exports = router
