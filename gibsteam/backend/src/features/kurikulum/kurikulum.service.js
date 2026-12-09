const kurikulumModel = require('./kurikulum.model')
const ApiError = require('../../../utils/ApiError')

const getAllKurikulum = async () => {
  return kurikulumModel.findAll()
}

const getKurikulumById = async (paramData) => {
  const kurikulum = await kurikulumModel.findById(paramData)

  if (!kurikulum) {
    throw new ApiError(404, 'Kurikulum not found.')
  }

  return kurikulum
}

const createKurikulum = async (kurikulumData) => {
  const existingKurikulum = await kurikulumModel.findById(kurikulumData)

  if (existingKurikulum) {
    throw new ApiError(409, 'Kurikulum with this ID already exists.')
  }

  return kurikulumModel.create(kurikulumData)
}

const updateKurikulum = async (paramData, kurikulumData) => {
  const updatedKurikulum = await kurikulumModel.update(paramData, kurikulumData)

  if (!updatedKurikulum) {
    throw new ApiError(404, 'Kurikulum not found.')
  }

  return updatedKurikulum
}

const deleteKurikulum = async (paramData) => {
  const wasDeleted = await kurikulumModel.deleteById(paramData)

  if (!wasDeleted) {
    throw new ApiError(404, 'Kurikulum not found.')
  }

  return true
}

module.exports = {
  getAllKurikulum,
  getKurikulumById,
  createKurikulum,
  updateKurikulum,
  deleteKurikulum,
}
