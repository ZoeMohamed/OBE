const mkPeriodeService = require('./mk_periode.service')

const getAllMkPeriode = async (req, res, next) => {
  try {
    const data = await mkPeriodeService.getAllMkPeriode(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getIdMkPeriode = async (req, res, next) => {
  try {
    const data = await mkPeriodeService.getIdMkPeriode(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getMkPeriodeById = async (req, res, next) => {
  try {
    const data = await mkPeriodeService.getMkPeriodeById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createMkPeriode = async (req, res, next) => {
  try {
    const data = await mkPeriodeService.createMkPeriode(req.body)

    res.status(201).json({
      success: true,
      message: 'MK Periode created successfully.',
      data,
    })
  } catch (error) {
    next(error)
  }
}

const updateMkPeriode = async (req, res, next) => {
  try {
    const data = await mkPeriodeService.updateMkPeriode(req.params, req.body)

    res.status(200).json({
      success: true,
      message: 'MK Periode updated successfully.',
      data,
    })
  } catch (error) {
    next(error)
  }
}

const deleteMkPeriode = async (req, res, next) => {
  try {
    await mkPeriodeService.deleteMkPeriode(req.params)

    res.status(200).json({
      success: true,
      message: 'MK Periode deleted successfully.',
    })
  } catch (error) {
    next(error)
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
