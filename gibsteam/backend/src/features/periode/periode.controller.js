const periodeService = require('./periode.service')

const getAllPeriode = async (req, res, next) => {
  try {
    const data = await periodeService.getAllPeriode()

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getPeriodeById = async (req, res, next) => {
  try {
    const data = await periodeService.getPeriodeById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createPeriode = async (req, res, next) => {
  try {
    const data = await periodeService.createPeriode(req.body)

    res.status(201).json({ success: true, message: 'Periode created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updatePeriode = async (req, res, next) => {
  try {
    const data = await periodeService.updatePeriode(req.params, req.body)

    res.status(200).json({ success: true, message: 'Periode updated successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deletePeriode = async (req, res, next) => {
  try {
    await periodeService.deletePeriode(req.params)

    res.status(200).json({ success: true, message: 'Periode deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllPeriode,
  getPeriodeById,
  createPeriode,
  updatePeriode,
  deletePeriode,
}
