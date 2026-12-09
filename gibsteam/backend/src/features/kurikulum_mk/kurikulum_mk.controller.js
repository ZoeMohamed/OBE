const kurikulumMkService = require('./kurikulum_mk.service')

const getAllKurikulumMk = async (req, res, next) => {
  try {
    const data = await kurikulumMkService.getAllKurikulumMk(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createKurikulumMk = async (req, res, next) => {
  try {
    const data = await kurikulumMkService.createKurikulumMk(req.body)

    res.status(201).json({ success: true, message: 'Kurikulum-MK association created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updateKurikulumMk = async (req, res, next) => {
  try {
    const data = await kurikulumMkService.updateKurikulumMk(req.params, req.body)

    res.status(200).json({ success: true, message: 'Kurikulum-MK association updated successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteKurikulumMk = async (req, res, next) => {
  try {
    await kurikulumMkService.deleteKurikulumMk(req.params)
    res.status(200).json({ success: true, message: 'Kurikulum-MK association deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllKurikulumMk,
  createKurikulumMk,
  updateKurikulumMk,
  deleteKurikulumMk,
}
