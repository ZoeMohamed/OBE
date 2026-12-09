const express = require('express')
const router = express.Router()
const nilaiCpmkController = require('./nilai_cpmk.controller')
const { authenticateToken } = require('../../middlewares/auth.middleware')
const validate = require('../../validations/nilai_cpmk.cekInput.middleware')

// router.use(authenticateToken)

router.get('/list/nilai-cpmk',
  nilaiCpmkController.getAllNilaiCpmk,
)

router.post('/add/nilai-cpmk',
  validate.validateCreateNilaiCpmk,
  validate.handleValidationErrors,
  nilaiCpmkController.createNilaiCpmk,
)

router.get('/view/nilai-cpmk/:nim/:id_mk_periode/:id_cpmk',
  validate.validateNilaiCpmkIdInParams,
  validate.handleValidationErrors,
  nilaiCpmkController.getNilaiCpmkById,
)

router.put('/update/nilai-cpmk/:nim/:id_mk_periode/:id_cpmk',
  validate.validateNilaiCpmkIdInParams,
  validate.validateUpdateNilaiCpmk,
  validate.handleValidationErrors,
  nilaiCpmkController.updateNilaiCpmk,
)

router.delete('/delete/nilai-cpmk/:nim/:id_mk_periode/:id_cpmk',
  validate.validateNilaiCpmkIdInParams,
  validate.handleValidationErrors,
  nilaiCpmkController.deleteNilaiCpmk,
)

module.exports = router
