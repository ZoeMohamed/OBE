const plModel = require('./pl.model')
const { NotFoundError, ConflictError } = require('../../../utils/AppError')

const getAllPl = async () => {
  return plModel.findAll()
}

const getPlById = async (paramData) => {
  const pl = await plModel.findById(paramData)

  if (!pl) {
    throw new NotFoundError('PL not found.')
  }

  return pl
}

const createPl = async (plData) => {
  const existingPl = await plModel.findById(plData)

  if (existingPl) {
    throw new ConflictError('PL with this ID already exists.')
  }

  return plModel.create(plData)
}

const updatePl = async (paramData, plData) => {
  const updatedPl = await plModel.update(paramData, plData)

  if (!updatedPl) {
    throw new NotFoundError('PL not found.')
  }

  return updatedPl
}

const deletePl = async (paramData) => {
  const wasDeleted = await plModel.deleteById(paramData)

  if (!wasDeleted) {
    throw new NotFoundError('PL not found.')
  }

  return true
}

module.exports = {
  getAllPl,
  getPlById,
  createPl,
  updatePl,
  deletePl,
}
