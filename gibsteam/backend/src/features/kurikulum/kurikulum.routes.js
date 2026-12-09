const express = require('express')
const router = express.Router()
const kurikulumController = require('./kurikulum.controller')
// const { authenticateToken } = require('../middleware/user.cekLogin.middleware')
const validate = require('../../validations/kurikulum.cekInput.middleware')

// router.use(authenticateToken)

router.get('/list/kurikulum', kurikulumController.getAllKurikulum)
router.post('/add/kurikulum', validate.validateCreateKurikulum, validate.handleValidationErrors, kurikulumController.createKurikulum)
router.get('/view/kurikulum/:id_kurikulum', validate.validateKurikulumIdInParams, validate.handleValidationErrors, kurikulumController.getKurikulumById)
router.put('/update/kurikulum/:id_kurikulum', validate.validateKurikulumIdInParams, validate.validateUpdateKurikulum, validate.handleValidationErrors, kurikulumController.updateKurikulum)
router.delete('/delete/kurikulum/:id_kurikulum', validate.validateKurikulumIdInParams, validate.handleValidationErrors, kurikulumController.deleteKurikulum)

module.exports = router
