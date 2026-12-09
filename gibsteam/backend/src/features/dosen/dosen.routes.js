const express = require('express')
const router = express.Router()
const dosenController = require('./dosen.controller')

// router.use(authenticateToken)

router.get('/list/dosen', dosenController.getAllDosen)

module.exports = router
