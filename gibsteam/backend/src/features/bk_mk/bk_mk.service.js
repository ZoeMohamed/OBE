const bkMkModel = require('./bk_mk.model')
const bkModel = require('../bk/bk.model')
const mkModel = require('../mk/mk.model')
const ApiError = require('../../../utils/ApiError')

const getAllBkMk = async (query) => {
  if (query.id_bk) {
    return bkMkModel.findByBkId(query.id_bk)
  }

  if (query.id_mk) {
    return bkMkModel.findByMkId(query.id_mk)
  }

  return bkMkModel.findAll()
}

const createBkMk = async (bkMkData) => {
  const { id_bk, id_mk } = bkMkData

  const bk = await bkModel.findById({ id_bk })

  if (!bk) {
    throw new ApiError(404, `BK with id ${id_bk} not found.`)
  }

  const mk = await mkModel.findByKodeMk({ kode_mk: id_mk })

  if (!mk) {
    throw new ApiError(404, `MK with id ${id_mk} not found.`)
  }

  return bkMkModel.create(bkMkData)
}

const updateBkMk = async (id_bk_lama, id_mk_lama, bkMkData) => {
  const { id_bk_baru, id_mk_baru } = bkMkData

  // Cek apakah asosiasi lama ada
  const oldAssociation = await bkMkModel.findByBkAndMkId(id_bk_lama, id_mk_lama)
  if (!oldAssociation) {
    throw new ApiError(404, 'Association not found.')
  }

  // Cek apakah bk baru ada
  const bk = await bkModel.findById({ id_bk: id_bk_baru })
  if (!bk) {
    throw new ApiError(404, `BK with id ${id_bk_baru} not found.`)
  }

  // Cek apakah mk baru ada
  const mk = await mkModel.findByKodeMk({ kode_mk: id_mk_baru })
  if (!mk) {
    throw new ApiError(404, `MK with id ${id_mk_baru} not found.`)
  }

  // Cek apakah asosiasi baru sudah ada
  const newAssociation = await bkMkModel.findByBkAndMkId(id_bk_baru, id_mk_baru)
  if (newAssociation) {
    throw new ApiError(409, 'New association already exists.')
  }

  return bkMkModel.update(id_bk_lama, id_mk_lama, { id_bk_baru, id_mk_baru })
}

const deleteBkMk = async (bkMkData) => {
  const wasDeleted = await bkMkModel.deleteAssociation(bkMkData)

  if (!wasDeleted) {
    throw new ApiError(404, 'Association not found.')
  }

  return true
}

module.exports = {
  getAllBkMk,
  createBkMk,
  updateBkMk,
  deleteBkMk,
}
