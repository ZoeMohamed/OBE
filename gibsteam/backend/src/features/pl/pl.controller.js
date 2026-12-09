const plService = require('./pl.service')

const getAllPl = async (req, res, next) => {
  try {
    const data = await plService.getAllPl()

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getPlById = async (req, res, next) => {
  try {
    const data = await plService.getPlById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createPl = async (req, res, next) => {
  try {
    const data = await plService.createPl(req.body)

    res.status(201).json({ success: true, message: 'PL created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updatePl = async (req, res, next) => {
  try {
    const data = await plService.updatePl(req.params, req.body)

    res.status(200).json({ success: true, message: 'PL updated successfully.', data })
  } catch (error) {
    next(error)

  }
}

const deletePl = async (req, res, next) => {
  try {
    await plService.deletePl(req.params)
    res.status(200).json({ success: true, message: 'PL deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllPl,
  getPlById,
  createPl,
  updatePl,
  deletePl,
}
