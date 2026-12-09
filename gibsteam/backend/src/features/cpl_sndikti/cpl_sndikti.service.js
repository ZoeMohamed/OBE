const cplSndiktiModel = require('./cpl_sndikti.model')
const cplModel = require('../cpl/cpl.model')
const ApiError = require('../../../utils/ApiError')

const getAllCplSndikti = async (queryData) => {
  if (queryData.id_cpl) {
    return cplSndiktiModel.findByCplId(queryData)
  }

  return cplSndiktiModel.findAll()
}

const getCplSndiktiById = async (paramData) => {
  const cplSndikti = await cplSndiktiModel.findById(paramData)

  if (!cplSndikti) {
    throw new ApiError(404, 'CPL SNDIKTI not found.')
  }

  return cplSndikti
}

const createCplSndikti = async (cplSndiktiData) => {
  if (cplSndiktiData.id_cpl) {
    const parentCpl = await cplModel.findById({ id_cpl: cplSndiktiData.id_cpl })

    if (!parentCpl) {
      throw new ApiError(404, `CPL with id ${cplSndiktiData.id_cpl} not found.`)
    }
  }

  const existingCplSndikti = await cplSndiktiModel.findById(cplSndiktiData)

  if (existingCplSndikti) {
    throw new ApiError(409, 'CPL SNDIKTI with this ID already exists.')
  }

  return cplSndiktiModel.create(cplSndiktiData)
}

const updateCplSndikti = async (paramData, cplSndiktiData) => {
  if (cplSndiktiData.id_cpl) {
    const parentCpl = await cplModel.findById({ id_cpl: cplSndiktiData.id_cpl })

    if (!parentCpl) {
      throw new ApiError(404, `CPL with id ${cplSndiktiData.id_cpl} not found.`)
    }
  }

  const updatedCplSndikti = await cplSndiktiModel.update(paramData, cplSndiktiData)

  if (!updatedCplSndikti) {
    throw new ApiError(404, 'CPL SNDIKTI not found.')
  }

  return updatedCplSndikti
}

const deleteCplSndikti = async (paramData) => {
  const wasDeleted = await cplSndiktiModel.deleteById(paramData)

  if (!wasDeleted) {
    throw new ApiError(404, 'CPL SNDIKTI not found.')
  }

  return true
}

module.exports = {
  getAllCplSndikti,
  getCplSndiktiById,
  createCplSndikti,
  updateCplSndikti,
  deleteCplSndikti,
}
