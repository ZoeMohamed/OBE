const express = require('express')
const router = express.Router()
const plController = require('./pl.controller')
const { authenticateToken } = require('../../middlewares/auth.middleware')
const validate = require('../../validations/pl.cekInput')

// router.use(authenticateToken)

router.get('/list/pl',
  plController.getAllPl,
)

router.post('/add/pl',
  validate.validateCreatePl,
  validate.handleValidationErrors,
  plController.createPl,
)

router.get('/view/pl/:id_pl',
  validate.validatePlIdInParams,
  validate.handleValidationErrors,
  plController.getPlById,
)

router.put('/update/pl/:id_pl',
  validate.validatePlIdInParams,
  validate.validateUpdatePl,
  validate.handleValidationErrors,
  plController.updatePl,
)

router.delete('/delete/pl/:id_pl',
  validate.validatePlIdInParams,
  validate.handleValidationErrors,
  plController.deletePl,
)

module.exports = router
