const userModel = require('./user.model')
const { ConflictError, NotFoundError, UnauthorizedError } = require('../../../utils/AppError.js')
const { generateToken } = require('../../../utils/jwtHelper.js')
const { comparePassword, hashPassword } = require('../../../utils/hashHelper.js')

const registerUserDosen = async (userData) => {
  const existingUser = await userModel.findUserByNipDosen(userData)

  if (existingUser) {
    throw new ConflictError('NIP already in use.')

  }

  const newUser = {
    nip: userData.nip,
    nama: userData.nama,
    password: await hashPassword(userData.password),
    role: userData.role || 'Dosen',

  }

  return await userModel.createUserDosen(newUser)
}

const registerUserMahasiswa = async (userData) => {
  const existingUser = await userModel.findUserByNimMahasiswa(userData)

  if (!existingUser) {
    throw new UnauthorizedError('User not found')

  }

  const newUser = {
    nim: userData.nim,
    nama: userData.nama,
    password: await hashPassword(userData.password),
  }

  return await userModel.createUserMahasiswa(newUser)
}

const loginUserDosen = async (userData) => {
  const user = await userModel.findUserByNipDosen(userData)

  if (!user) {
    throw new NotFoundError('User not found.')
  }

  const isPasswordValid = await comparePassword(userData.password, user.password)

  if (!isPasswordValid) {
    throw new UnauthorizedError('Invalid credentials.')
  }

  return {
    user,
    token: generateToken(user),
  }

}

const loginUserMahasiswa = async (userData) => {
  const user = await userModel.findUserByNimMahasiswa(userData)

  if (!user) {
    throw new NotFoundError('User not found.')
  }

  const isPasswordValid = await comparePassword(userData.password, user.password)

  if (!isPasswordValid) {
    throw new UnauthorizedError('Invalid credentials.')
  }

  return {
    user,
    token: generateToken(user),
  }

}

module.exports = {
  registerUserDosen,
  registerUserMahasiswa,
  loginUserDosen,
  loginUserMahasiswa,
}
