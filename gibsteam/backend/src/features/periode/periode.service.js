const periodeModel = require('./periode.model')
const { NotFoundError, ConflictError } = require('../../../utils/AppError')

const getAllPeriode = async () => {
  return periodeModel.getAllPeriode()
}

const getPeriodeById = async (paramData) => {
  const periode = await periodeModel.getPeriodeById(paramData)

  if (!periode) {
    throw new NotFoundError('Periode not found.')
  }

  return periode
}

const createPeriode = async (periodeData) => {
  const existingPeriode = await periodeModel.getPeriodeById(periodeData)

  if (existingPeriode) {
    throw new ConflictError('Periode with this ID already exists.')
  }

  return periodeModel.createPeriode(periodeData)
}

const updatePeriode = async (paramData, periodeData) => {
  const updatedPeriode = await periodeModel.updatePeriode(paramData, periodeData)

  if (!updatedPeriode) {
    throw new NotFoundError('Periode not found.')
  }

  return updatedPeriode
}

const deletePeriode = async (paramData) => {
  const wasDeleted = await periodeModel.deletePeriode(paramData)

  if (!wasDeleted) {
    throw new NotFoundError('Periode not found.')
  }

  return true
}

module.exports = {
  getAllPeriode,
  getPeriodeById,
  createPeriode,
  updatePeriode,
  deletePeriode,
}
