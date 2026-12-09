const express = require('express')
const router = express.Router()
const bkMkController = require('./bk_mk.controller')
const validate = require('../../validations/bk_mk.cekInput.middleware')

// const { authenticateToken } = require('../middleware/user.cekLogin.middleware')
// router.use(authenticateToken)

router.get('/list/bk-mk', bkMkController.getAllBkMk)

router.post(
  '/add/bk-mk',
  validate.validateCreateBkMk,
  validate.handleValidationErrors,
  bkMkController.createBkMk,
)

router.put(
  '/update/bk-mk/:id_bk_lama/:id_mk_lama',
  validate.validateUpdateBkMk,
  validate.handleValidationErrors,
  bkMkController.updateBkMk,
)

router.delete(
  '/delete/bk-mk/:id_bk/:id_mk',
  validate.validateDeleteBkMk,
  validate.handleValidationErrors,
  bkMkController.deleteBkMk,
)

module.exports = router
