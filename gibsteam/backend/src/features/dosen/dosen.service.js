const dosenModel = require('./dosen.model')

const getAllDosen = async () => {
  return dosenModel.findAll()
}

module.exports = {
  getAllDosen,
}
