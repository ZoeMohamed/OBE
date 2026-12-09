const express = require('express')
const router = express.Router()
const kurikulumMkController = require('./kurikulum_mk.controller')
const validate = require('../../validations/kurikulum_mk.cekInput.js')
// const { authenticateToken } = require('../middleware/user.cekLogin.middleware')

// router.use(authenticateToken) // Uncomment jika butuh autentikasi

router.get(
  '/list/kurikulum-mk',
  validate.validateQueryParams,
  validate.handleValidationErrors,
  kurikulumMkController.getAllKurikulumMk,
)

router.post(
  '/add/kurikulum-mk',
  validate.validateCreate,
  validate.handleValidationErrors,
  kurikulumMkController.createKurikulumMk,
)

router.put(
  '/update/kurikulum-mk/:id_kurikulum/:kode_mk',
  validate.validateIdsInParams,
  validate.validateUpdate,
  validate.handleValidationErrors,
  kurikulumMkController.updateKurikulumMk,
)

router.delete(
  '/delete/kurikulum-mk/:id_kurikulum/:kode_mk',
  validate.validateIdsInParams,
  validate.handleValidationErrors,
  kurikulumMkController.deleteKurikulumMk,
)

module.exports = router
