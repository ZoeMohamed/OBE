const mahasiswaService = require('./mahasiswa.service')

const getAllMahasiswa = async (req, res, next) => {
  try {
    const data = await mahasiswaService.getAllMahasiswa()

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getMahasiswaByNim = async (req, res, next) => {
  try {
    const data = await mahasiswaService.getMahasiswaByNim(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getMahasiswaCplGradesInPeriode = async (req, res, next) => {
  try {
    const data = await mahasiswaService.getMahasiswaCplGradesInPeriode(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getMahasiswaAllCplGrades = async (req, res, next) => {
  try {
    const data = await mahasiswaService.getMahasiswaAllCplGrades(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getMahasiswaPetaNilai = async (req, res, next) => {
  try {
    const data = await mahasiswaService.getMahasiswaPetaNilai(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createMahasiswa = async (req, res, next) => {
  try {
    const data = await mahasiswaService.createMahasiswa(req.body)

    res.status(201).json({ success: true, message: 'Mahasiswa created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updateMahasiswa = async (req, res, next) => {
  try {
    const data = await mahasiswaService.updateMahasiswa(req.params, req.body)

    res.status(200).json({ success: true, message: 'Mahasiswa updated successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteMahasiswa = async (req, res, next) => {
  try {
    await mahasiswaService.deleteMahasiswa(req.params)
    res.status(200).json({ success: true, message: 'Mahasiswa deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllMahasiswa,
  getMahasiswaByNim,
  getMahasiswaCplGradesInPeriode,
  getMahasiswaAllCplGrades,
  getMahasiswaPetaNilai,
  createMahasiswa,
  updateMahasiswa,
  deleteMahasiswa,
}
