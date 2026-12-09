const mahasiswaModel = require('./mahasiswa.model')
const { NotFoundError, ConflictError } = require('../../../utils/AppError')

const getAllMahasiswa = async () => {
  return mahasiswaModel.findAll()
}

const getMahasiswaByNim = async (paramData) => {
  const mahasiswa = await mahasiswaModel.findByNim(paramData)

  if (!mahasiswa) {
    throw new NotFoundError('Mahasiswa not found.')
  }

  return mahasiswa
}

const getMahasiswaCplGradesInPeriode = async (paramData) => {
  const mahasiswaData = mahasiswaModel.getMahasiswaCplGradesInPeriode(paramData)

  if (!mahasiswaData) {
    throw new NotFoundError('Mahasiswa not found.')
  }

  return mahasiswaData
}

const getMahasiswaPetaNilai = async (paramData) => {
  const mahasiswaData = mahasiswaModel.getMahasiswaPetaNilai(paramData)

  if (!mahasiswaData) {
    throw new NotFoundError('Mahasiswa not found.')
  }

  return mahasiswaData
}

const getMahasiswaAllCplGrades = async (paramData) => {
  const mahasiswaData = mahasiswaModel.getMahasiswaAllCplGrades(paramData)

  if (!mahasiswaData) {
    throw new NotFoundError('Mahasiswa not found.')
  }

  return mahasiswaData
}

const createMahasiswa = async (mahasiswaData) => {
  const existingMahasiswa = await mahasiswaModel.findByNim(mahasiswaData)

  if (existingMahasiswa) {
    throw new ConflictError('Mahasiswa with this NIM already exists.')
  }

  return mahasiswaModel.create(mahasiswaData)
}

const updateMahasiswa = async (paramsData, mahasiswaData) => {
  const updatedMahasiswa = await mahasiswaModel.update(paramsData, mahasiswaData)

  if (!updatedMahasiswa) {
    throw new NotFoundError('Mahasiswa not found.')
  }

  return updatedMahasiswa
}

const deleteMahasiswa = async (paramData) => {
  const wasDeleted = await mahasiswaModel.deleteByNim(paramData)

  if (!wasDeleted) {
    throw new NotFoundError('Mahasiswa not found.')
  }

  return true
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
