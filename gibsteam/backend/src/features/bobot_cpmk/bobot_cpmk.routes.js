const express = require('express')
const router = express.Router()
const bobotCpmkController = require('./bobot_cpmk.controller')
const { authenticateToken } = require('../../middlewares/auth.middleware')
const validate = require('../../validations/bobot_cpmk.cekInput')

// router.use(authenticateToken)

router.get('/list/bobot-cpmk',
  bobotCpmkController.getAllBobotCpmk,
)

router.post('/add/bobot-cpmk',
  validate.validateCreateBobotCpmk,
  validate.handleValidationErrors,
  bobotCpmkController.createBobotCpmk,
)

router.get('/view/bobot-cpmk/:id_mk_periode/:id_cpmk',
  validate.validateBobotCpmkIdInParams,
  validate.handleValidationErrors,
  bobotCpmkController.getBobotCpmkById,
)

router.put('/update/bobot-cpmk/:id_mk_periode/:id_cpmk',
  validate.validateBobotCpmkIdInParams,
  validate.validateUpdateBobotCpmk,
  validate.handleValidationErrors,
  bobotCpmkController.updateBobotCpmk,
)

router.delete('/delete/bobot-cpmk/:id_mk_periode/:id_cpmk',
  validate.validateBobotCpmkIdInParams,
  validate.handleValidationErrors,
  bobotCpmkController.deleteBobotCpmk,
)

module.exports = router
