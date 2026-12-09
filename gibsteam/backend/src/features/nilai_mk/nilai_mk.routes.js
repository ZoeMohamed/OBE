const express = require('express')
const router = express.Router()
const nilaiMkController = require('./nilai_mk.controller')
const validate = require('../../validations/nilai_mk.cekInput.middleware')

// router.use(authenticateToken)

router.get('/list/nilai-mk',
  nilaiMkController.getAllNilaiMk,
)

router.post('/add/nilai-mk',
  validate.validateCreateNilaiMk,
  validate.handleValidationErrors,
  nilaiMkController.createNilaiMk,
)

router.get('/view/nilai-mk/:nim/:id_mk_periode',
  validate.validateNilaiMkIdInParams,
  validate.handleValidationErrors,
  nilaiMkController.getNilaiMkById,
)

router.put('/update/nilai-mk/:nim/:id_mk_periode',
  validate.validateNilaiMkIdInParams,
  validate.validateUpdateNilaiMk,
  validate.handleValidationErrors,
  nilaiMkController.updateNilaiMk,
)

router.delete('/delete/nilai-mk/:nim/:id_mk_periode',
  validate.validateNilaiMkIdInParams,
  validate.handleValidationErrors,
  nilaiMkController.deleteNilaiMk,
)

module.exports = router
