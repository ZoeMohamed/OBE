const kurikulumMkModel = require('./kurikulum_mk.model')
const kurikulumModel = require('../kurikulum/kurikulum.model')
const mkModel = require('../mk/mk.model')
const { NotFoundError, ConflictError } = require('../../../utils/AppError')

const getAllKurikulumMk = async (queryData) => {
  if (queryData.id_kurikulum) {
    return kurikulumMkModel.getKurikulumMkByKurikulumId(queryData)
  }

  if (queryData.kode_mk) {
    return kurikulumMkModel.getKurikulumMkByMkId(queryData)
  }

  return kurikulumMkModel.getAllKurikulumMk()
}

const createKurikulumMk = async (kurikulumMkData) => {
  const kurikulum = await kurikulumModel.findById({ id_kurikulum: kurikulumMkData.id_kurikulum })

  if (!kurikulum) {
    throw new NotFoundError(`Kurikulum with id ${kurikulumMkData.id_kurikulum} not found.`)
  }

  const mk = await mkModel.findById({ id: kurikulumMkData.kode_mk })

  if (!mk) {
    throw new NotFoundError(`Mata Kuliah with kode_mk ${kurikulumMkData.kode_mk} not found.`)
  }

  const existing = await kurikulumMkModel.getKurikulumMkById(kurikulumMkData)

  if (existing) {
    throw new ConflictError('This Kurikulum-MK association already exists.')
  }

  return kurikulumMkModel.createKurikulumMk(kurikulumMkData)
}

const updateKurikulumMk = async (params, kurikulumMkData) => {
  const existing = await kurikulumMkModel.getKurikulumMkById(params)

  if (!existing) {
    throw new NotFoundError('Kurikulum-MK association not found.')
  }

  const dataToUpdate = {
    sks: kurikulumMkData.sks,
    semester: kurikulumMkData.semester,
  }

  return kurikulumMkModel.updateKurikulumMk(params, dataToUpdate)
}

const deleteKurikulumMk = async (params) => {
  const wasDeleted = await kurikulumMkModel.deleteKurikulumMk(params)

  if (!wasDeleted) {
    throw new NotFoundError('Kurikulum-MK association not found.')
  }

  return true
}

module.exports = {
  getAllKurikulumMk,
  createKurikulumMk,
  updateKurikulumMk,
  deleteKurikulumMk,
}
