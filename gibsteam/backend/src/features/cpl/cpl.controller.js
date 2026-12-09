const cplService = require('./cpl.service')

const getAllCpl = async (req, res, next) => {
  try {
    const data = await cplService.getAllCpl(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getCplById = async (req, res, next) => {
  try {
    const data = await cplService.getCplById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createCpl = async (req, res, next) => {
  try {
    const data = await cplService.createCpl(req.body)

    res.status(201).json({ success: true, message: 'CPL created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updateCpl = async (req, res, next) => {
  try {
    const data = await cplService.updateCpl(req.params, req.body)

    res.status(200).json({ success: true, message: 'CPL updated successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteCpl = async (req, res, next) => {
  try {
    await cplService.deleteCpl(req.params)
    res.status(200).json({ success: true, message: 'CPL deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllCpl,
  getCplById,
  createCpl,
  updateCpl,
  deleteCpl,
}
