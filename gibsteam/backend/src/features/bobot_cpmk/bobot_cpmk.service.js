const bobotCpmkModel = require('./bobot_cpmk.model')
const mkPeriodeModel = require('../mk_periode/mk_periode.model')
const cpmkModel = require('../cpmk/cpmk.model')
const ApiError = require('../../../utils/ApiError')

const getAllBobotCpmk = async (queryData) => {
  if (queryData.id_mk_periode) {
    return bobotCpmkModel.findByMkPeriodeId(queryData)
  }

  if (queryData.id_cpmk) {
    return bobotCpmkModel.findByCpmkId(queryData)
  }

  return bobotCpmkModel.findAll()
}

const getBobotCpmkById = async (paramData) => {
  const bobotCpmk = await bobotCpmkModel.findById(paramData)

  if (!bobotCpmk) {
    throw new ApiError(404, 'Bobot CPMK not found.')
  }

  return bobotCpmk
}

const createBobotCpmk = async (bobotCpmkData) => {
  const { id_mk_periode, id_cpmk } = bobotCpmkData

  const mkPeriode = await mkPeriodeModel.findById({ id_mk_periode })

  if (!mkPeriode) {
    throw new ApiError(404, `MK Periode with id ${id_mk_periode} not found.`)
  }

  const cpmk = await cpmkModel.findById({ id_cpmk })

  if (!cpmk) {
    throw new ApiError(404, `CPMK with id ${id_cpmk} not found.`)
  }

  const existingBobot = await bobotCpmkModel.findById({ id_mk_periode, id_cpmk })

  if (existingBobot) {
    throw new ApiError(409, 'Bobot CPMK for this MK Periode and CPMK already exists.')
  }

  return bobotCpmkModel.create(bobotCpmkData)
}

const updateBobotCpmk = async (paramData, bobotCpmkData) => {
  const updatedBobot = await bobotCpmkModel.update(paramData, bobotCpmkData)

  if (!updatedBobot) {
    throw new ApiError(404, 'Bobot CPMK not found.')
  }

  return updatedBobot
}

const deleteBobotCpmk = async (paramData) => {
  const wasDeleted = await bobotCpmkModel.deleteById(paramData)

  if (!wasDeleted) {
    throw new ApiError(404, 'Bobot CPMK not found.')
  }

  return true
}

module.exports = {
  getAllBobotCpmk,
  getBobotCpmkById,
  createBobotCpmk,
  updateBobotCpmk,
  deleteBobotCpmk,
}
