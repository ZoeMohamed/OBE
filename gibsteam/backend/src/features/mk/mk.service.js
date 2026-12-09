const mkModel = require('./mk.model')
const { NotFoundError, ConflictError } = require('../../../utils/AppError')

const getAllMk = async () => {
  return mkModel.findAll()
}

const getMkById = async (paramData) => {
  const mk = await mkModel.findById(paramData)

  if (!mk) {
    throw new NotFoundError('Mata Kuliah not found.')
  }

  return mk
}

const createMk = async (mkData) => {
  const existingMk = await mkModel.findByKodeMk(mkData)

  if (existingMk) {
    throw new ConflictError('Mata Kuliah with this ID already exists.')
  }

  return mkModel.create(mkData)
}

const updateMk = async (paramData, mkData) => {
  const updatedMk = await mkModel.update(paramData, mkData)

  if (!updatedMk) {
    throw new NotFoundError('Mata Kuliah not found.')
  }

  return updatedMk
}

const deleteMk = async (paramData) => {
  const wasDeleted = await mkModel.deleteById(paramData)

  if (!wasDeleted) {
    throw new NotFoundError('Mata Kuliah not found.')
  }

  return true
}

module.exports = {
  getAllMk,
  getMkById,
  createMk,
  updateMk,
  deleteMk,
}
