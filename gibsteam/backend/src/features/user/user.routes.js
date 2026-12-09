const express = require('express')
const router = express.Router()
const userController = require('./user.controller')
const { validateRegistration, validateLogin } = require('../../middlewares/user.cekRegister.middleware')

router.post('/register/dosen',
  validateRegistration,
  userController.registerUserDosen)

router.post('/register/mahasiswa',
  userController.registerUserMahasiswa)

router.post('/login/dosen',
  validateLogin,
  userController.loginUserDosen)

router.post('/login/mahasiswa',
  userController.loginUserMahasiswa)

module.exports = router
