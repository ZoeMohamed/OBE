const cpmkMkService = require('./cpmk_mk.service')

const getAllCpmkMk = async (req, res, next) => {
  try {
    const data = await cpmkMkService.getAllCpmkMk(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createCpmkMk = async (req, res, next) => {

  try {
    const data = await cpmkMkService.createCpmkMk(req.body)

    res.status(201).json({ success: true, message: 'CPMK-MK association created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteCpmkMk = async (req, res, next) => {
  try {
    await cpmkMkService.deleteCpmkMk(req.params)
    res.status(200).json({ success: true, message: 'CPMK-MK association deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllCpmkMk,
  createCpmkMk,
  deleteCpmkMk,
}
