const { PrismaClient } = require('@prisma/client')
const { PrismaBackup } = require('@vorlefan/prisma-backup')

const prisma = new PrismaClient()

async function createBackup() {
  const backup = new PrismaBackup(prisma, {
    folderName: '.db_backups', // The root folder for all backups
    database: 'postgres',

    // Optional: Handle large tables with offset pagination
    offset: {
      Posts: { limit: 100 }, // Backup the 'Posts' table in batches of 100

    },

    // Optional: Encrypt the backup files

    // encrypt: true,
    // password: 'a-very-strong-password',
    //
    // // Optional: Compress the final backup folder into a .zip file
    // compress: true,
  })

  await backup.run()

  console.log('Backup completed!')
}

createBackup()
