const mkService = require('./mk.service')

const getAllMk = async (req, res, next) => {
  try {
    const data = await mkService.getAllMk()

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getMkById = async (req, res, next) => {
  try {
    const data = await mkService.getMkById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createMk = async (req, res, next) => {
  try {
    const data = await mkService.createMk(req.body)

    res.status(201).json({ success: true, message: 'Mata Kuliah created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updateMk = async (req, res, next) => {
  try {
    const data = await mkService.updateMk(req.params, req.body)

    res.status(200).json({ success: true, message: 'Mata Kuliah updated successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteMk = async (req, res, next) => {
  try {
    await mkService.deleteMk(req.params)
    res.status(200).json({ success: true, message: 'Mata Kuliah deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllMk,
  getMkById,
  createMk,
  updateMk,
  deleteMk,
}
