const cplModel = require('./cpl.model')
const plModel = require('../pl/pl.model')
const ApiError = require('../../../utils/ApiError')

const getAllCpl = async (queryData) => {
  if (queryData.id_pl) {
    return cplModel.findByPlId(queryData)
  }

  return cplModel.findAll()
}

const getCplById = async (paramData) => {
  const cpl = await cplModel.findById(paramData)

  if (!cpl) {
    throw new ApiError(404, 'CPL not found.')
  }

  return cpl
}

const createCpl = async (cplData) => {
  if (cplData.id_pl) {
    const parentPl = await plModel.findById({ id_pl: cplData.id_pl })

    if (!parentPl) {
      throw new ApiError(404, `Profil Lulusan with id ${cplData.id_pl} not found`)
    }
  }

  const existingCpl = await cplModel.findById(cplData)

  if (existingCpl) {
    throw new ApiError(409, 'CPL with this ID already exists.')
  }

  return cplModel.create(cplData)
}

const updateCpl = async (paramData, cplData) => {
  if (cplData.id_pl) {
    const parentPl = await plModel.findById({ id_pl: cplData.id_pl })

    if (!parentPl) {
      throw new ApiError(404, `Profil Lulusan with id ${cplData.id_pl} not found`)
    }
  }

  const updatedCpl = await cplModel.update(paramData, cplData)

  if (!updatedCpl) {
    throw new ApiError(404, 'CPL not found.')
  }

  return updatedCpl
}

const deleteCpl = async (paramData) => {
  const wasDeleted = await cplModel.deleteById(paramData)

  if (!wasDeleted) {
    throw new ApiError(404, 'CPL not found.')
  }

  return true
}

module.exports = {
  getAllCpl,
  getCplById,
  createCpl,
  updateCpl,
  deleteCpl,
}
