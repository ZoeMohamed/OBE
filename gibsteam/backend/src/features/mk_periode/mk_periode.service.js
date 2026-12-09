const mkPeriodeModel = require('./mk_periode.model')
const kurikulumModel = require('../kurikulum/kurikulum.model')
const mkModel = require('../mk/mk.model')
const periodeModel = require('../periode/periode.model')
const ApiError = require('../../../utils/ApiError')

const getAllMkPeriode = async (queryData) => {
  if (queryData.id_periode && queryData.kode_mk) {
    return mkPeriodeModel.findIdMkPeriode(queryData)
  }

  if (queryData.id_kurikulum) {
    return mkPeriodeModel.findByKurikulumId(queryData)
  }

  if (queryData.kode_mk) {
    return mkPeriodeModel.findByKodeMk(queryData)
  }

  if (queryData.id_periode) {
    return mkPeriodeModel.findByPeriodeId(queryData)
  }

  return mkPeriodeModel.findAll()
}

const getMkPeriodeById = async (paramData) => {
  const mkPeriode = await mkPeriodeModel.findById(paramData)

  if (!mkPeriode) {
    throw new ApiError(404, 'MK Periode not found.')
  }

  return mkPeriode
}

const createMkPeriode = async (mkPeriodeData) => {
  const { id_kurikulum, kode_mk, id_periode } = mkPeriodeData

  const kurikulum = await kurikulumModel.findById({ id_kurikulum })

  if (!kurikulum) {
    throw new ApiError(404, `Kurikulum with id ${id_kurikulum} not found.`)
  }

  const mk = await mkModel.findByKodeMk({ kode_mk })

  if (!mk) {
    throw new ApiError(404, `Mata Kuliah with kode ${kode_mk} not found.`)
  }

  const periode = await periodeModel.getPeriodeById({ id_periode })

  if (!periode) {
    throw new ApiError(404, `Periode with id ${id_periode} not found.`)
  }

  const existing = await mkPeriodeModel.findByCombination(mkPeriodeData)

  if (existing) {
    throw new ApiError(409, 'MK Periode with this combination already exists.')
  }

  return mkPeriodeModel.create(mkPeriodeData)
}

const updateMkPeriode = async (paramData, mkPeriodeData) => {
  const updatedMkPeriode = await mkPeriodeModel.update(paramData, mkPeriodeData)

  if (!updatedMkPeriode) {
    throw new ApiError(404, 'MK Periode not found.')
  }

  return updatedMkPeriode
}

const deleteMkPeriode = async (paramData) => {
  const wasDeleted = await mkPeriodeModel.deleteById(paramData)

  if (!wasDeleted) {
    throw new ApiError(404, 'MK Periode not found.')
  }

  return true
}

const getIdMkPeriode = async (queryData) => {
  const result = await mkPeriodeModel.findIdMkPeriode(queryData)

  if (!result) {
    throw new ApiError(404, 'Id MK Periode not found.')
  }
}

module.exports = {
  getAllMkPeriode,
  getMkPeriodeById,
  createMkPeriode,
  updateMkPeriode,
  deleteMkPeriode,
  getIdMkPeriode,
}
