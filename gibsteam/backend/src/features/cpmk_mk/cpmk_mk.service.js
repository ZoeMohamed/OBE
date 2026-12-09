const cpmkMkModel = require('./cpmk_mk.model')
const cpmkModel = require('../cpmk/cpmk.model')
const mkModel = require('../mk/mk.model')
const ApiError = require('../../../utils/ApiError')

const getAllCpmkMk = async (query) => {
  if (query.id_cpmk) {
    return cpmkMkModel.findByCpmkId(query.id_cpmk)
  }

  if (query.id_mk) {
    return cpmkMkModel.findByMkId(query.id_mk)
  }

  return cpmkMkModel.findAll()
}

const createCpmkMk = async (cpmkMkData) => {
  const { id_cpmk, id_mk } = cpmkMkData

  const cpmk = await cpmkModel.findById({ id_cpmk })

  if (!cpmk) {
    throw new ApiError(404, `cpmk with id: ${id_cpmk} not found.`)
  }

  const mk = await mkModel.findByKodeMk({ kode_mk: id_mk })

  if (!mk) {
    throw new ApiError(404, `mk with id (kode_mk): ${id_mk} not found.`)
  }

  return cpmkMkModel.create(cpmkMkData)
}

const deleteCpmkMk = async (cpmkMkData) => {
  const wasDeleted = await cpmkMkModel.deleteAssociation(cpmkMkData)

  if (!wasDeleted) {
    throw new ApiError(404, 'Association not found.')
  }

  return true
}

module.exports = {
  getAllCpmkMk,
  createCpmkMk,
  deleteCpmkMk,
}
