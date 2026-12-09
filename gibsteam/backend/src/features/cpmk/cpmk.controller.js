const cpmkService = require('./cpmk.service')

const getAllCpmk = async (req, res, next) => {
  try {
    const data = await cpmkService.getAllCpmk(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getCpmkById = async (req, res, next) => {
  try {
    const data = await cpmkService.getCpmkById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createCpmk = async (req, res, next) => {
  try {
    const data = await cpmkService.createCpmk(req.body)

    res.status(201).json({ success: true, message: 'CPMK created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updateCpmk = async (req, res, next) => {
  try {
    const data = await cpmkService.updateCpmk(req.params, req.body)

    res.status(200).json({ success: true, message: 'CPMK updated successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteCpmk = async (req, res, next) => {
  try {
    await cpmkService.deleteCpmk(req.params)
    res.status(200).json({ success: true, message: 'CPMK deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllCpmk,
  getCpmkById,
  createCpmk,
  updateCpmk,
  deleteCpmk,
}
