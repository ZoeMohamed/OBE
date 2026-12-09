const { PrismaClient } = require('../generated/prisma/client')
const { PrismaPg } = require('@prisma/adapter-pg')
const { DATABASE_URL } = require('../config/envConfig')

const adapter = new PrismaPg({
  connectionString: DATABASE_URL,
})

const prisma = new PrismaClient({ adapter })

module.exports = prisma

// import { PrismaPg } from '@prisma/adapter-pg'
// import { DATABASE_URL } from '../config/envConfig'
// import { PrismaClient } from '../generated/prisma/client'
//
// export const adapter = new PrismaPg({
//   connectionString: DATABASE_URL,
// })
//
// export const prisma = new PrismaClient({ adapter })


