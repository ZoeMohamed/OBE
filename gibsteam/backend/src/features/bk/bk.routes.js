const express = require('express')
const router = express.Router()
const bkController = require('./bk.controller')
const { authenticateToken } = require('../../middlewares/auth.middleware')
const validate = require('../../validations/bk.cekInput')

// router.use(authenticateToken)

router.get('/list/bk', bkController.getAllBk)
router.post('/add/bk', validate.validateCreateBk, validate.handleValidationErrors, bkController.createBk)
router.get('/view/bk/:id_bk', validate.validateBkIdInParams, validate.handleValidationErrors, bkController.getBkById)
router.put('/update/bk/:id_bk', validate.validateBkIdInParams, validate.validateUpdateBk, validate.handleValidationErrors, bkController.updateBk)
router.delete('/delete/bk/:id_bk', validate.validateBkIdInParams, validate.handleValidationErrors, bkController.deleteBk)

module.exports = router
