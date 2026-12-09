const cplBkService = require('./cpl_bk.service')

const getAllCplBk = async (req, res, next) => {
  try {
    const data = await cplBkService.getAllCplBk(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createCplBk = async (req, res, next) => {
  try {
    const data = await cplBkService.createCplBk(req.body)

    res.status(201).json({ success: true, message: 'CPL-BK association created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updateCplBk = async (req, res, next) => {
  try {
    const { id_cpl_lama, id_bk_lama } = req.params
    const cplBkData = req.body

    const data = await cplBkService.updateCplBk(id_cpl_lama, id_bk_lama, cplBkData)

    res.status(200).json({ success: true, message: 'CPL-BK association updated successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteCplBk = async (req, res, next) => {
  try {
    await cplBkService.deleteCplBk(req.params)
    res.status(200).json({ success: true, message: 'CPL-BK association deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllCplBk,
  createCplBk,
  updateCplBk,
  deleteCplBk,
}
