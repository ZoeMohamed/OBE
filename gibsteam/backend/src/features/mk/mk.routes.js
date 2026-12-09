const express = require('express')
const router = express.Router()
const mkController = require('./mk.controller')
const { authenticateToken } = require('../../middlewares/auth.middleware')
const validate = require('../../validations/mk.cekInput.middleware')

// router.use(authenticateToken)

router.get('/list/mata-kuliah',
  mkController.getAllMk,
)
router.post('/add/mata-kuliah',
  validate.validateCreateMk,
  validate.handleValidationErrors,
  mkController.createMk,
)
router.get('/view/mata-kuliah/:id',
  validate.validateMkIdInParams,
  validate.handleValidationErrors,
  mkController.getMkById,
)
router.put('/update/mata-kuliah/:id',
  validate.validateMkIdInParams,
  validate.validateUpdateMk,
  validate.handleValidationErrors,
  mkController.updateMk,
)
router.delete('/delete/mata-kuliah/:id',
  validate.validateMkIdInParams,
  validate.handleValidationErrors,
  mkController.deleteMk,
)

module.exports = router
