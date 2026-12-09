-- CreateEnum
CREATE TYPE "roles" AS ENUM ('Admin', 'Dosen', 'Mahasiswa');

-- CreateEnum
CREATE TYPE "roles_temp" AS ENUM ('Admin', 'Dosen', 'GPM', 'Mahasiswa', 'Asesor');

-- CreateTable
CREATE TABLE "bk" (
    "id_bk" VARCHAR(5) NOT NULL,
    "nama" VARCHAR(50) NOT NULL,
    "deskripsi" TEXT,

    CONSTRAINT "bk_pkey" PRIMARY KEY ("id_bk")
);

-- CreateTable
CREATE TABLE "bk_mk" (
    "id_bk" VARCHAR(5) NOT NULL,
    "id_mk" VARCHAR(10) NOT NULL,

    CONSTRAINT "bk_mk_pkey" PRIMARY KEY ("id_bk","id_mk")
);

-- CreateTable
CREATE TABLE "cpl" (
    "id_cpl" VARCHAR(10) NOT NULL,
    "deskripsi" TEXT NOT NULL,
    "id_pl" VARCHAR(10),

    CONSTRAINT "cpl_pkey" PRIMARY KEY ("id_cpl")
);

-- CreateTable
CREATE TABLE "cpl_bk" (
    "id_cpl" VARCHAR(10) NOT NULL,
    "id_bk" VARCHAR(5) NOT NULL,

    CONSTRAINT "cpl_bk_pkey" PRIMARY KEY ("id_cpl","id_bk")
);

-- CreateTable
CREATE TABLE "cpl_sndikti" (
    "id_sn" VARCHAR(3) NOT NULL,
    "aspek" VARCHAR(20) NOT NULL,
    "deskripsi" TEXT,
    "id_cpl" VARCHAR(10),

    CONSTRAINT "cpl_sndikti_pkey" PRIMARY KEY ("id_sn")
);

-- CreateTable
CREATE TABLE "cpmk" (
    "id_cpmk" VARCHAR(10) NOT NULL,
    "deskripsi" TEXT NOT NULL,
    "id_cpl" VARCHAR(10) NOT NULL,

    CONSTRAINT "cpmk_pkey" PRIMARY KEY ("id_cpmk")
);

-- CreateTable
CREATE TABLE "cpmk_mk" (
    "id_cpmk" VARCHAR(10) NOT NULL,
    "id_mk" VARCHAR(10) NOT NULL,

    CONSTRAINT "cpmk_mk_pkey" PRIMARY KEY ("id_cpmk","id_mk")
);

-- CreateTable
CREATE TABLE "kurikulum" (
    "id_kurikulum" VARCHAR(10) NOT NULL,
    "nama_kurikulum" VARCHAR(100) NOT NULL,
    "tahun_mulai" INTEGER,
    "jumlah_sks_minimal" INTEGER,

    CONSTRAINT "kurikulum_pkey" PRIMARY KEY ("id_kurikulum")
);

-- CreateTable
CREATE TABLE "kurikulum_mk" (
    "id_kurikulum" VARCHAR(10) NOT NULL,
    "kode_mk" VARCHAR(10) NOT NULL,
    "sks" INTEGER NOT NULL,
    "semester" INTEGER NOT NULL,

    CONSTRAINT "kurikulum_mk_pkey" PRIMARY KEY ("id_kurikulum","kode_mk")
);

-- CreateTable
CREATE TABLE "mahasiswa" (
    "nim" CHAR(14) NOT NULL,
    "nama" VARCHAR(100) NOT NULL,
    "password" VARCHAR(255),
    "created_at" TIMESTAMPTZ(6),

    CONSTRAINT "mahasiswa_pkey" PRIMARY KEY ("nim")
);

-- CreateTable
CREATE TABLE "mk" (
    "kode_mk" VARCHAR(10) NOT NULL,
    "nama_mk" VARCHAR(50) NOT NULL,
    "deskripsi" TEXT,

    CONSTRAINT "mk_pkey" PRIMARY KEY ("kode_mk")
);

-- CreateTable
CREATE TABLE "mk_periode" (
    "id_kurikulum" VARCHAR(10) NOT NULL,
    "kode_mk" VARCHAR(10) NOT NULL,
    "id_periode" VARCHAR(5) NOT NULL,
    "sks" INTEGER NOT NULL,
    "jenis_mk" VARCHAR(10),

    CONSTRAINT "mk_periode_pkey" PRIMARY KEY ("id_kurikulum","kode_mk","id_periode")
);

-- CreateTable
CREATE TABLE "nilai_mk" (
    "id_periode" VARCHAR(5) NOT NULL,
    "kode_mk" VARCHAR(10) NOT NULL,
    "nim" CHAR(14) NOT NULL,
    "nilai_akhir" DECIMAL(5,2),

    CONSTRAINT "nilai_mk_pkey" PRIMARY KEY ("id_periode","kode_mk","nim")
);

-- CreateTable
CREATE TABLE "periode" (
    "id_periode" VARCHAR(5) NOT NULL,

    CONSTRAINT "periode_pkey" PRIMARY KEY ("id_periode")
);

-- CreateTable
CREATE TABLE "pl" (
    "id_pl" VARCHAR(10) NOT NULL,
    "deskripsi" TEXT NOT NULL,

    CONSTRAINT "pl_pkey" PRIMARY KEY ("id_pl")
);

-- CreateTable
CREATE TABLE "dosen" (
    "nip" VARCHAR(18) NOT NULL,
    "nama" VARCHAR(50) NOT NULL,
    "password" VARCHAR(255) NOT NULL,
    "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "role" "roles",

    CONSTRAINT "users_pkey" PRIMARY KEY ("nip")
);

-- CreateIndex
CREATE UNIQUE INDEX "users_nip_key" ON "dosen"("nip");

-- AddForeignKey
ALTER TABLE "bk_mk" ADD CONSTRAINT "fk_bkmk_bk_id" FOREIGN KEY ("id_bk") REFERENCES "bk"("id_bk") ON DELETE CASCADE ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "cpl" ADD CONSTRAINT "fk_cpl_pl_id" FOREIGN KEY ("id_pl") REFERENCES "pl"("id_pl") ON DELETE RESTRICT ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "cpl_bk" ADD CONSTRAINT "fk_bk_cplbk" FOREIGN KEY ("id_bk") REFERENCES "bk"("id_bk") ON DELETE CASCADE ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "cpl_bk" ADD CONSTRAINT "fk_cpl_cplbk" FOREIGN KEY ("id_cpl") REFERENCES "cpl"("id_cpl") ON DELETE CASCADE ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "cpl_sndikti" ADD CONSTRAINT "fk_cpl_sndikti_cpl_id" FOREIGN KEY ("id_cpl") REFERENCES "cpl"("id_cpl") ON DELETE CASCADE ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "cpmk" ADD CONSTRAINT "fk_cpmk_cpl_id" FOREIGN KEY ("id_cpl") REFERENCES "cpl"("id_cpl") ON DELETE RESTRICT ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "cpmk_mk" ADD CONSTRAINT "fk_idcpmk_cpmkmk" FOREIGN KEY ("id_cpmk") REFERENCES "cpmk"("id_cpmk") ON DELETE CASCADE ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "kurikulum_mk" ADD CONSTRAINT "fk_kodemk_kurikulummk" FOREIGN KEY ("kode_mk") REFERENCES "mk"("kode_mk") ON DELETE CASCADE ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "kurikulum_mk" ADD CONSTRAINT "fk_kurikulum_kurikulummk" FOREIGN KEY ("id_kurikulum") REFERENCES "kurikulum"("id_kurikulum") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "mk_periode" ADD CONSTRAINT "fk_idkur_mkperiode" FOREIGN KEY ("id_kurikulum") REFERENCES "kurikulum"("id_kurikulum") ON DELETE CASCADE ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "mk_periode" ADD CONSTRAINT "fk_kodemk_mkperiode" FOREIGN KEY ("kode_mk") REFERENCES "mk"("kode_mk") ON DELETE CASCADE ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "mk_periode" ADD CONSTRAINT "fk_periode_mkperiode" FOREIGN KEY ("id_periode") REFERENCES "periode"("id_periode") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "nilai_mk" ADD CONSTRAINT "fk_kodemk_nim" FOREIGN KEY ("kode_mk") REFERENCES "mk"("kode_mk") ON DELETE CASCADE ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "nilai_mk" ADD CONSTRAINT "fk_nim_nilai" FOREIGN KEY ("nim") REFERENCES "mahasiswa"("nim") ON DELETE CASCADE ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "nilai_mk" ADD CONSTRAINT "fk_periode_nilai" FOREIGN KEY ("id_periode") REFERENCES "periode"("id_periode") ON DELETE CASCADE ON UPDATE NO ACTION;
