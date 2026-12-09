const express = require('express')
const router = express.Router()
const cplController = require('./cpl.controller')
const { authenticateToken } = require('../../middlewares/auth.middleware')
const validate = require('../../validations/cpl.cekInput')

// router.use(authenticateToken)

router.get('/list/cpl',
  cplController.getAllCpl,
)
router.post('/add/cpl',
  validate.validateCreateCPL,
  validate.handleValidationErrors,
  cplController.createCpl,
)
router.get('/view/cpl/:id_cpl',
  validate.validateCplIdInParams,
  validate.handleValidationErrors,
  cplController.getCplById,
)
router.put('/update/cpl/:id_cpl',
  validate.validateCplIdInParams,
  validate.validateUpdateCPL,
  validate.handleValidationErrors,
  cplController.updateCpl,
)
router.delete('/delete/cpl/:id_cpl',
  validate.validateCplIdInParams,
  validate.handleValidationErrors,
  cplController.deleteCpl,
)

module.exports = router
