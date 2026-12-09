const cpmkModel = require('./cpmk.model')
const cplModel = require('../cpl/cpl.model')
const ApiError = require('../../../utils/ApiError')

const getAllCpmk = async (queryData) => {
  if (queryData.id_cpl) {
    return cpmkModel.findByCplId(queryData)
  }

  return cpmkModel.findAll()
}

const getCpmkById = async (paramData) => {
  const cpmk = await cpmkModel.findById(paramData)

  if (!cpmk) {
    throw new ApiError(404, 'CPMK not found.')
  }

  return cpmk
}

const createCpmk = async (cpmkData) => {
  const parentCpl = await cplModel.findById(cpmkData)

  if (!parentCpl) {
    throw new ApiError(404, `CPL with id ${cpmkData.id_cpl} not found.`)
  }

  const existingCpmk = await cpmkModel.findById(cpmkData)

  if (existingCpmk) {
    throw new ApiError(409, 'CPMK with this ID already exists.')
  }

  return cpmkModel.create(cpmkData)
}

const updateCpmk = async (paramData, cpmkData) => {
  const parentCpl = await cplModel.findById(cpmkData)

  if (!parentCpl) {
    throw new ApiError(404, `CPL with id ${cpmkData.id_cpl} not found.`)
  }

  const updatedCpmk = await cpmkModel.update(paramData, cpmkData)

  if (!updatedCpmk) {
    throw new ApiError(404, 'CPMK not found.')
  }

  return updatedCpmk
}

const deleteCpmk = async (paramData) => {
  const wasDeleted = await cpmkModel.deleteById(paramData)

  if (!wasDeleted) {
    throw new ApiError(404, 'CPMK not found.')
  }

  return true
}

module.exports = {
  getAllCpmk,
  getCpmkById,
  createCpmk,
  updateCpmk,
  deleteCpmk,
}
