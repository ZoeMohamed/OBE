const dosenWaliService = require('./dosen_wali.service')

const getAllDosenWali = async (req, res, next) => {
  try {
    const data = await dosenWaliService.getAllDosenWali()

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getDosenWaliByNip = async (req, res, next) => {
  try {
    const data = await dosenWaliService.getDosenWaliByNip({ nip: req.params.nip })

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createDosenWali = async (req, res, next) => {
  try {
    const data = await dosenWaliService.createDosenWali(req.body)

    res.status(201).json({ success: true, message: 'Dosen wali association created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteDosenWali = async (req, res, next) => {
  try {
    await dosenWaliService.deleteDosenWali(req.params)

    res.status(200).json({ success: true, message: 'Dosen wali association deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllDosenWali,
  getDosenWaliByNip,
  createDosenWali,
  deleteDosenWali,
}
