const express = require('express')
const router = express.Router()
const mahasiswaController = require('./mahasiswa.controller')
// const { authenticateToken } = require('../../middlewares/auth.middleware.js')
const validate = require('../../validations/mahasiswa.cekInput.middleware.js')

// router.use(authenticateToken)

router.get('/list/mahasiswa', mahasiswaController.getAllMahasiswa)
router.get('/view/mahasiswa/cpl-per-grades/:nim/:periode/', mahasiswaController.getMahasiswaCplGradesInPeriode)
router.get('/view/mahasiswa/cpl-per-grades/:nim', mahasiswaController.getMahasiswaAllCplGrades)
router.get('/view/mahasiswa/peta-nilai/:nim', mahasiswaController.getMahasiswaPetaNilai)
router.post('/add/mahasiswa', validate.valCreateMhs, validate.handleValidationErrors, mahasiswaController.createMahasiswa)
router.get('/view/mahasiswa/:nim', validate.valMhsIdInParams, validate.handleValidationErrors, mahasiswaController.getMahasiswaByNim)
router.put('/update/mahasiswa/:nim', validate.valMhsIdInParams, validate.valUpdateMhs, validate.handleValidationErrors, mahasiswaController.updateMahasiswa)
router.delete('/delete/mahasiswa/:nim', validate.valMhsIdInParams, mahasiswaController.deleteMahasiswa)

module.exports = router
