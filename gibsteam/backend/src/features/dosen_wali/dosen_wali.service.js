const dosenWaliModel = require('./dosen_wali.model')
const userModel = require('../user/user.model')
const { NotFoundError, ConflictError } = require('../../../utils/AppError')

const getAllDosenWali = async () => {
  return dosenWaliModel.findAll()
}

const getDosenWaliByNip = async (dosenWaliData) => {
  const dosen_wali = await dosenWaliModel.findAllNimByNip(dosenWaliData)

  if (!dosen_wali) {
    throw new NotFoundError('Dosen Wali not found.')
  }

  return dosen_wali
}

const createDosenWali = async (dosenWaliData) => {
  const { nip, nim } = dosenWaliData

  const dosen = await userModel.findUserByNipDosen({ nip })

  if (!dosen) {
    throw new NotFoundError(`Dosen with nip ${nip} not found.`)
  }

  const mahasiswa = await userModel.findUserByNimMahasiswa({ nim })

  if (!mahasiswa) {
    throw new NotFoundError(`Mahasiswa with nim ${nim} not found.`)
  }

  const existingAssociation = await dosenWaliModel.findByNipAndNim({ nip, nim })

  if (existingAssociation) {
    throw new ConflictError('Dosen wali association already exists.')
  }

  return dosenWaliModel.create(dosenWaliData)
}

const deleteDosenWali = async (dosenWaliData) => {
  const wasDeleted = await dosenWaliModel.deleteAssociation(dosenWaliData)

  if (!wasDeleted) {
    throw new NotFoundError('Dosen wali association not found.')
  }

  return true
}

module.exports = {
  getAllDosenWali,
  getDosenWaliByNip,
  createDosenWali,
  deleteDosenWali,
}
