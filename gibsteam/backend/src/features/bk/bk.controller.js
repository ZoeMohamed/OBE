const bkService = require('./bk.service')

const getAllBk = async (req, res, next) => {
  try {
    const data = await bkService.getAllBk()

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getBkById = async (req, res, next) => {
  try {
    const data = await bkService.getBkById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createBk = async (req, res, next) => {
  try {
    const data = await bkService.createBk(req.body)

    res.status(201).json({ success: true, message: 'BK created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updateBk = async (req, res, next) => {
  try {
    const data = await bkService.updateBk(req.params, req.body)

    res.status(200).json({ success: true, message: 'BK updated successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteBk = async (req, res, next) => {
  try {
    await bkService.deleteBk(req.params)
    res.status(200).json({ success: true, message: 'BK deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllBk,
  getBkById,
  createBk,
  updateBk,
  deleteBk,
}
