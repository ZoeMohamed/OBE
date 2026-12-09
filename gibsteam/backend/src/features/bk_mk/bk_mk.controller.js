const bkMkService = require('./bk_mk.service')

const getAllBkMk = async (req, res, next) => {
  try {
    const data = await bkMkService.getAllBkMk(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createBkMk = async (req, res, next) => {
  try {
    const data = await bkMkService.createBkMk(req.body)

    res.status(201).json({ success: true, message: 'BK-MK association created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updateBkMk = async (req, res, next) => {
  try {
    const { id_bk_lama, id_mk_lama } = req.params
    const bkMkData = req.body

    const data = await bkMkService.updateBkMk(id_bk_lama, id_mk_lama, bkMkData)

    res.status(200).json({ success: true, message: 'BK-MK association updated successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteBkMk = async (req, res, next) => {
  try {
    const params = {
      id_bk: req.params.id_bk,
      id_mk: req.params.id_mk,
    }

    await bkMkService.deleteBkMk(params)
    res.status(200).json({ success: true, message: 'BK-MK association deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllBkMk,
  createBkMk,
  updateBkMk,
  deleteBkMk,
}
