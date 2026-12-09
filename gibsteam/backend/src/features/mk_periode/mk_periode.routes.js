const express = require('express')
const router = express.Router()
const mkPeriodeController = require('./mk_periode.controller')
const { authenticateToken } = require('../../middlewares/auth.middleware')
const validate = require('../../validations/mk_periode.cekInput')

// router.use(authenticateToken)

router.get('/list/mk-periode',
  mkPeriodeController.getAllMkPeriode,
)

router.post('/add/mk-periode',
  validate.validateCreateMkPeriode,
  validate.handleValidationErrors,
  mkPeriodeController.createMkPeriode,
)

router.get('/view/mk-periode/:id_mk_periode',
  validate.validateMkPeriodeIdInParams,
  validate.handleValidationErrors,
  mkPeriodeController.getMkPeriodeById,
)

router.put('/update/mk-periode/:id_mk_periode',
  validate.validateMkPeriodeIdInParams,
  validate.validateUpdateMkPeriode,
  validate.handleValidationErrors,
  mkPeriodeController.updateMkPeriode,
)

router.delete('/delete/mk-periode/:id_mk_periode',
  validate.validateMkPeriodeIdInParams,
  validate.handleValidationErrors,
  mkPeriodeController.deleteMkPeriode,
)

module.exports = router
