const cplBkModel = require('./cpl_bk.model')
const cplModel = require('../cpl/cpl.model')
const bkModel = require('../bk/bk.model')
const ApiError = require('../../../utils/ApiError')

const getAllCplBk = async (query) => {
  if (query.id_cpl) {
    return cplBkModel.findByCplId(query.id_cpl)
  }

  if (query.id_bk) {
    return cplBkModel.findByBkId(query.id_bk)
  }

  return cplBkModel.findAll()
}

const createCplBk = async (cplBkData) => {
  const { id_cpl, id_bk } = cplBkData

  const cpl = await cplModel.findById({ id_cpl })

  if (!cpl) {
    throw new ApiError(404, `CPL with id ${id_cpl} not found.`)
  }

  const bk = await bkModel.findById({ id_bk })

  if (!bk) {
    throw new ApiError(404, `BK with id ${id_bk} not found.`)
  }

  return cplBkModel.create(cplBkData)
}

const updateCplBk = async (id_cpl_lama, id_bk_lama, cplBkData) => {
  const { id_cpl_baru, id_bk_baru } = cplBkData

  // Cek apakah asosiasi lama ada
  const oldAssociation = await cplBkModel.findByCplAndBkId(id_cpl_lama, id_bk_lama)

  if (!oldAssociation) {
    throw new ApiError(404, 'Association not found.')
  }

  // Cek apakah cpl baru ada
  const cpl = await cplModel.findById({ id_cpl: id_cpl_baru })

  if (!cpl) {
    throw new ApiError(404, `CPL with id ${id_cpl_baru} not found.`)
  }

  // Cek apakah bk baru ada
  const bk = await bkModel.findById({ id_bk: id_bk_baru })

  if (!bk) {
    throw new ApiError(404, `BK with id ${id_bk_baru} not found.`)
  }

  // Cek apakah asosiasi baru sudah ada
  const newAssociation = await cplBkModel.findByCplAndBkId(id_cpl_baru, id_bk_baru)

  if (newAssociation) {
    throw new ApiError(409, 'New association already exists.')
  }

  return cplBkModel.update(id_cpl_lama, id_bk_lama, { id_cpl_baru, id_bk_baru })
}

const deleteCplBk = async (cplBkData) => {
  const wasDeleted = await cplBkModel.deleteAssociation(cplBkData)

  if (!wasDeleted) {
    throw new ApiError(404, 'Association not found.')
  }

  return true
}

module.exports = {
  getAllCplBk,
  createCplBk,
  updateCplBk,
  deleteCplBk,
}
