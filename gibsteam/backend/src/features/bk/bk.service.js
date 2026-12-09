const bkModel = require('./bk.model')
const ApiError = require('../../../utils/ApiError')

const getAllBk = async () => {
  return bkModel.findAll()
}

const getBkById = async (paramData) => {
  const bk = await bkModel.findById(paramData)

  if (!bk) {
    throw new ApiError(404, 'BK not found.')
  }

  return bk
}

const createBk = async (bkData) => {
  const existingBk = await bkModel.findById(bkData)

  if (existingBk) {
    throw new ApiError(409, 'BK with this ID already exists.')
  }

  return bkModel.create(bkData)
}

const updateBk = async (paramData, bkData) => {
  const updatedBk = await bkModel.update(paramData, bkData)

  if (!updatedBk) {
    throw new ApiError(404, 'BK not found.')
  }

  return updatedBk
}

const deleteBk = async (paramData) => {
  const wasDeleted = await bkModel.deleteById(paramData)

  if (!wasDeleted) {
    throw new ApiError(404, 'BK not found.')
  }

  return true
}

module.exports = {
  getAllBk,
  getBkById,
  createBk,
  updateBk,
  deleteBk,
}
