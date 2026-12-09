--
-- PostgreSQL database dump
--

\restrict UVK6Qyih9nKI9Y6hlZ1KukCusqVw4XX5dWbPK7jOKpcq7T2GItskxlh3yqgRqJ2

-- Dumped from database version 16.6 (Ubuntu 16.6-1.pgdg22.04+1)
-- Dumped by pg_dump version 17.6 (Ubuntu 17.6-2.pgdg24.04+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: public; Type: SCHEMA; Schema: -; Owner: postgres
--

-- *not* creating schema, since initdb creates it


ALTER SCHEMA public OWNER TO postgres;

--
-- Name: pgcrypto; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA public;


--
-- Name: EXTENSION pgcrypto; Type: COMMENT; Schema: -; Owner: 
--

COMMENT ON EXTENSION pgcrypto IS 'cryptographic functions';


--
-- Name: roles; Type: TYPE; Schema: public; Owner: pgobelisk
--

CREATE TYPE public.roles AS ENUM (
    'Admin',
    'Dosen',
    'Mahasiswa'
);


ALTER TYPE public.roles OWNER TO pgobelisk;

--
-- Name: roles_temp; Type: TYPE; Schema: public; Owner: pgobelisk
--

CREATE TYPE public.roles_temp AS ENUM (
    'Admin',
    'Dosen',
    'GPM',
    'Mahasiswa',
    'Asesor'
);


ALTER TYPE public.roles_temp OWNER TO pgobelisk;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: bk; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.bk (
    id_bk character varying(5) NOT NULL,
    nama character varying(50) NOT NULL,
    deskripsi text
);


ALTER TABLE public.bk OWNER TO pgobelisk;

--
-- Name: bk_mk; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.bk_mk (
    id_bk character varying(5) NOT NULL,
    id_mk character varying(10) NOT NULL
);


ALTER TABLE public.bk_mk OWNER TO pgobelisk;

--
-- Name: cpl; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.cpl (
    id_cpl character varying(10) NOT NULL,
    deskripsi text NOT NULL,
    id_pl character varying(10)
);


ALTER TABLE public.cpl OWNER TO pgobelisk;

--
-- Name: cpl_bk; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.cpl_bk (
    id_cpl character varying(10) NOT NULL,
    id_bk character varying(5) NOT NULL
);


ALTER TABLE public.cpl_bk OWNER TO pgobelisk;

--
-- Name: cpl_sndikti; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.cpl_sndikti (
    id_sn character varying(3) NOT NULL,
    aspek character varying(20) NOT NULL,
    deskripsi text,
    id_cpl character varying(10)
);


ALTER TABLE public.cpl_sndikti OWNER TO pgobelisk;

--
-- Name: cpmk; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.cpmk (
    id_cpmk character varying(10) NOT NULL,
    deskripsi text NOT NULL,
    id_cpl character varying(10) NOT NULL
);


ALTER TABLE public.cpmk OWNER TO pgobelisk;

--
-- Name: cpmk_mk; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.cpmk_mk (
    id_cpmk character varying(10) NOT NULL,
    id_mk character varying(10) NOT NULL
);


ALTER TABLE public.cpmk_mk OWNER TO pgobelisk;

--
-- Name: dosen; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.dosen (
    nip character varying(18) NOT NULL,
    nama character varying(50) NOT NULL,
    password character varying(255) NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    role public.roles
);


ALTER TABLE public.dosen OWNER TO pgobelisk;

--
-- Name: kurikulum; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.kurikulum (
    id_kurikulum character varying(10) NOT NULL,
    nama_kurikulum character varying(100) NOT NULL,
    tahun_mulai integer,
    jumlah_sks_minimal integer
);


ALTER TABLE public.kurikulum OWNER TO pgobelisk;

--
-- Name: kurikulum_mk; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.kurikulum_mk (
    id_kurikulum character varying(10) NOT NULL,
    kode_mk character varying(10) NOT NULL,
    sks integer NOT NULL,
    semester integer NOT NULL
);


ALTER TABLE public.kurikulum_mk OWNER TO pgobelisk;

--
-- Name: mahasiswa; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.mahasiswa (
    nim character(14) NOT NULL,
    nama character varying(100) NOT NULL,
    password character varying(255),
    created_at timestamp(6) with time zone
);


ALTER TABLE public.mahasiswa OWNER TO pgobelisk;

--
-- Name: mk; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.mk (
    kode_mk character varying(10) NOT NULL,
    nama_mk character varying(50) NOT NULL,
    deskripsi text
);


ALTER TABLE public.mk OWNER TO pgobelisk;

--
-- Name: mk_periode; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.mk_periode (
    id_kurikulum character varying(10) NOT NULL,
    kode_mk character varying(10) NOT NULL,
    id_periode character varying(5) NOT NULL,
    sks integer NOT NULL,
    jenis_mk character varying(10)
);


ALTER TABLE public.mk_periode OWNER TO pgobelisk;

--
-- Name: nilai_mk; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.nilai_mk (
    id_periode character varying(5) NOT NULL,
    kode_mk character varying(10) NOT NULL,
    nim character(14) NOT NULL,
    nilai_akhir numeric(5,2)
);


ALTER TABLE public.nilai_mk OWNER TO pgobelisk;

--
-- Name: periode; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.periode (
    id_periode character varying(5) NOT NULL
);


ALTER TABLE public.periode OWNER TO pgobelisk;

--
-- Name: pl; Type: TABLE; Schema: public; Owner: pgobelisk
--

CREATE TABLE public.pl (
    id_pl character varying(10) NOT NULL,
    deskripsi text NOT NULL
);


ALTER TABLE public.pl OWNER TO pgobelisk;

--
-- Data for Name: bk; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.bk (id_bk, nama, deskripsi) FROM stdin;
1	Matematika dan Statistika	Landasan logis dan kuantitatif, termasuk kalkulus, aljabar linier, probabilitas, dan statistika untuk mendukung analisis data dan pemodelan.
2	Ilmu Dasar (Sains Dasar)	Konsep dasar sains seperti fisika, kimia, biologi (sesuai kebutuhan prodi) sebagai pondasi pemahaman fenomena alam dan teknologi.
3	Ilmu Sosial dan Humaniora	Kajian etika, filsafat, komunikasi, ekonomi, dan kewarganegaraan untuk membentuk sikap, etika profesional, dan kesadaran sosial.
4	Keilmuan Inti / Body of Knowledge	Teori, prinsip, dan konsep inti dari bidang ilmu (misalnya algoritma, teori ekonomi, teori hukum) yang menjadi pondasi disiplin keilmuan.
5	Keilmuan Penunjang	Bidang penunjang seperti manajemen proyek, bahasa pemrograman tambahan, atau metodologi penelitian yang memperkuat keilmuan inti.
6	Keterampilan Profesi	Aplikasi praktis, perancangan sistem/produk, dan praktik laboratorium untuk menghasilkan solusi sesuai standar profesi.
7	Penelitian dan Inovasi	Metode penelitian, pengolahan data, analisis hasil, penulisan ilmiah, serta pengembangan inovasi berbasis IPTEK.
8	Kewirausahaan dan Kepemimpinan	Pengetahuan dan keterampilan manajerial, leadership, serta entrepreneurial mindset untuk menciptakan peluang kerja/solusi.
9	Pembelajaran Sepanjang Hayat dan Isu Global	Isu-isu kontemporer (sustainability, AI, SDGs) serta keterampilan belajar mandiri untuk adaptasi di era disrupsi.
\.


--
-- Data for Name: bk_mk; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.bk_mk (id_bk, id_mk) FROM stdin;
1	MKU108
1	MKU109
1	MKU110
1	MKK204
1	MKK215
1	MKK216
1	MKK217
1	MKK218
1	MKK226
1	MKK229
1	MKK230
1	MKK234
1	MKK237
1	MKE405
2	MKK201
2	MKK205
2	MKK220
2	MKK227
2	MKK235
2	MKK236
3	MKU101
3	MKU102
3	MKU103
3	MKU104
3	MKU106
3	MKU107
3	MKK238
4	MKK201
4	MKK202
4	MKK203
4	MKK204
4	MKK205
4	MKK206
4	MKK207
4	MKK208
4	MKK209
4	MKK210
4	MKK211
4	MKK212
4	MKK214
4	MKK215
4	MKK216
4	MKK217
4	MKK218
4	MKK219
4	MKK220
4	MKK221
4	MKK222
4	MKK223
4	MKK224
4	MKK225
4	MKK226
4	MKK227
4	MKK229
4	MKK230
4	MKK231
4	MKK234
4	MKK235
4	MKK236
4	MKK237
4	MKK239
5	MKK232
5	MKK233
5	MKK237
5	MKE401
6	MKK213
6	MKK228
6	MKK232
6	MKK233
6	MKE401
6	MKE402
6	MKE406
6	MKE407
6	MKE408
6	MKE409
6	MKE410
6	MKP501
6	MKP502
6	MKP503
6	MKP504
6	MKP505
6	MKP510
6	MKP511
6	MKP512
7	MKK202
7	MKK203
7	MKK204
7	MKK206
7	MKK207
7	MKK208
7	MKK209
7	MKK210
7	MKK211
7	MKK212
7	MKK214
7	MKK215
7	MKK216
7	MKK217
7	MKK218
7	MKK219
7	MKK221
7	MKK222
7	MKK223
7	MKK224
7	MKK225
7	MKK226
7	MKK227
7	MKK229
7	MKK231
7	MKK232
7	MKK233
7	MKK234
7	MKK235
7	MKK236
7	MKK239
8	MKU105
8	MKK228
8	MKE402
8	MKE403
8	MKE404
8	MKE405
8	MKE407
8	MKE408
9	MKU101
9	MKU102
9	MKU103
9	MKU104
9	MKK238
9	MKE402
9	MKE403
9	MKE404
\.


--
-- Data for Name: cpl; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.cpl (id_cpl, deskripsi, id_pl) FROM stdin;
CPL-02	Menghargai keberagaman, bekerja sama, peka sosial, peduli lingkungan, serta taat hukum dan disiplin dalam kehidupan bermasyarakat.	PL-01
CPL-03	Menginternalisasi nilai akademik, tanggung jawab profesional, serta semangat kemandirian, kejuangan, dan kewirausahaan.	PL-02
CPL-04	Menguasai konsep, teori, metode, dan pengetahuan faktual/prosedural bidang ilmu secara sistematis sesuai level sarjana.	PL-03
CPL-05	Memahami perkembangan ilmu dan teknologi mutakhir serta implikasinya untuk pengembangan disiplin dan praktik profesional.	PL-04
CPL-06	Mampu berpikir logis, kritis, sistematis, inovatif, dan berbasis data dalam menganalisis serta memecahkan masalah di bidangnya.	PL-01
CPL-07	Mampu mengambil keputusan tepat dan bertanggung jawab atas hasil kerja secara mandiri maupun dalam kelompok.	PL-02
CPL-08	Mampu mengembangkan jejaring kerja, berkomunikasi efektif, dan menyusun laporan ilmiah/skripsi sesuai kaidah ilmiah.	PL-03
CPL-09	Mampu mendokumentasikan, mengamankan, dan menemukan kembali data untuk menjamin integritas ilmiah dan mencegah plagiarisme.	PL-03
CPL-10	Mampu merancang, mengimplementasikan, dan mengevaluasi solusi/produk/artefak dengan mempertimbangkan etika, keselamatan, dan keberlanjutan.	PL-04
CPL-11	Mampu memimpin dan bekerja dalam tim multidisiplin, melakukan supervisi, serta mengelola pembelajaran sepanjang hayat.	PL-02
CPL-12	Mampu mengoperasikan dan mengembangkan metode, prosedur, atau instrumen serta menyusun rekomendasi berbasis bukti untuk pemangku kepentingan.	PL-04
CPL-01	Bertakwa kepada Tuhan YME, menjunjung tinggi nilai kemanusiaan, etika, dan berperan aktif sebagai warga negara yang menjunjung Pancasila.	PL-01
\.


--
-- Data for Name: cpl_bk; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.cpl_bk (id_cpl, id_bk) FROM stdin;
CPL-06	1
CPL-04	1
CPL-05	1
CPL-12	1
CPL-04	2
CPL-10	2
CPL-01	3
CPL-02	3
CPL-03	3
CPL-08	3
CPL-01	4
CPL-02	4
CPL-03	4
CPL-06	4
CPL-04	4
CPL-09	4
CPL-05	4
CPL-10	4
CPL-12	4
CPL-07	5
CPL-12	5
CPL-06	6
CPL-07	6
CPL-11	6
CPL-08	6
CPL-09	6
CPL-10	6
CPL-12	6
CPL-07	7
CPL-11	7
CPL-12	7
CPL-07	8
CPL-11	8
CPL-01	9
CPL-02	9
CPL-03	9
CPL-05	9
CPL-11	9
\.


--
-- Data for Name: cpl_sndikti; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.cpl_sndikti (id_sn, aspek, deskripsi, id_cpl) FROM stdin;
S1	Sikap	Bertakwa kepada Tuhan YME dan menunjukkan sikap religius.	CPL-01
S2	Sikap	Menjunjung tinggi nilai kemanusiaan berdasarkan agama, moral, dan etika.	CPL-01
S3	Sikap	Berkontribusi pada kualitas hidup bermasyarakat, berbangsa, bernegara berlandaskan Pancasila.	CPL-12
S4	Sikap	Berperan sebagai warga negara yang bangga dan cinta tanah air; memiliki nasionalisme dan tanggung jawab pada negara.	CPL-01
S5	Sikap	Menghargai keberagaman budaya, pandangan, agama/kepercayaan serta pendapat/temuan orang lain.	CPL-02
S6	Sikap	Bekerja sama, peka sosial, dan peduli pada masyarakat serta lingkungan.	CPL-12
S7	Sikap	Taat hukum dan disiplin dalam kehidupan bermasyarakat dan bernegara.	CPL-02
S8	Sikap	Menginternalisasi nilai, norma, dan etika akademik.	CPL-02
S9	Sikap	Menunjukkan sikap bertanggung jawab atas pekerjaan di bidang keahliannya secara mandiri.	CPL-03
S10	Sikap	Menginternalisasi semangat kemandirian, kejuangan, dan kewirausahaan.	CPL-03
P1	Pengetahuan	Menguasai konsep, teori, metode, dan/atau falsafah bidang ilmunya secara sistematis.	CPL-04
P2	Pengetahuan	Menguasai pengetahuan faktual-konseptual dan prosedural untuk pemecahan masalah di bidangnya (level 6 KKNI). (Kemnaker SKKNI)	CPL-04
P3	Pengetahuan	Memahami perkembangan ilmu/teknologi mutakhir dan implikasinya dalam konteks keilmuan dan praksis.	CPL-04
KU1	Keterampilan Umum	Menerapkan pemikiran logis, kritis, sistematis, dan inovatif dalam pengembangan/implementasi IPTEK sesuai bidangnya.	CPL-05
KU2	Keterampilan Umum	Menunjukkan kinerja mandiri, bermutu, dan terukur.	CPL-05
KU3	Keterampilan Umum	Mengkaji implikasi pengembangan/implementasi IPTEK sesuai keahliannya berdasarkan kaidah, tata cara, dan etika ilmiah untuk menghasilkan solusi.	CPL-06
KU4	Keterampilan Umum	Menyusun deskripsi saintifik hasil kajiannya dalam bentuk skripsi/laporan tugas akhir dan mengunggahnya di laman perguruan tinggi.	CPL-06
KU5	Keterampilan Umum	Mengambil keputusan secara tepat dalam konteks penyelesaian masalah di bidang keahliannya berdasarkan analisis informasi dan data.	CPL-06
KU6	Keterampilan Umum	Memelihara dan mengembangkan jaringan kerja dengan pembimbing, kolega, dan sejawat baik di dalam maupun di luar lembaganya.	CPL-07
KU7	Keterampilan Umum	Bertanggung jawab atas pencapaian hasil kerja kelompok dan melakukan supervisi serta evaluasi terhadap penyelesaian pekerjaan yang ditugaskan kepada pekerja di bawah tanggung jawabnya.	CPL-07
KU8	Keterampilan Umum	Melakukan evaluasi diri terhadap kelompok kerja dan mengelola pembelajaran secara mandiri.	CPL-08
KU9	Keterampilan Umum	Mendokumentasikan, menyimpan, mengamankan, dan menemukan kembali data untuk menjamin kesahihan serta mencegah plagiasi.	CPL-08
KK1	Keterampilan Khusus	Mampu mengidentifikasi, merumuskan, dan menyelesaikan masalah kompleks di bidang keilmuan secara terukur menggunakan pendekatan/alat yang sesuai (level 6). (Kemnaker SKKNI)	CPL-08
KK2	Keterampilan Khusus	Mampu merancang solusi/produk/artefak berbasis pengetahuan disiplin dan mempertimbangkan aspek keselamatan, keamanan, etika, dan keberlanjutan. (Kemnaker SKKNI)	CPL-09
KK3	Keterampilan Khusus	Mampu melakukan analisis data, menafsirkan hasil, dan menyusun rekomendasi berbasis bukti untuk pengambilan keputusan. (Kemnaker SKKNI)	CPL-10
KK4	Keterampilan Khusus	Mampu mengoperasikan dan/atau mengembangkan metode, prosedur, atau instrumen di bidangnya secara bertanggung jawab.	CPL-10
KK5	Keterampilan Khusus	Mampu berkomunikasi profesional dan menyajikan hasil kerja/kajian kepada pemangku kepentingan disiplin terkait. (Kemnaker SKKNI)	CPL-10
KK6	Keterampilan Khusus	Mampu bekerja dalam tim multidisiplin dan memimpin pekerjaan untuk mencapai target kinerja bidangnya. (Kemnaker SKKNI)	CPL-11
KK7	Keterampilan Khusus	Mampu menerapkan standar, regulasi, dan etika profesi bidangnya dalam praktik dan inovasi. (Kemnaker SKKNI)	CPL-11
KK8	Keterampilan Khusus	Mampu melakukan pembelajaran sepanjang hayat dan pembaruan kompetensi spesifik bidang seiring kemajuan IPTEK. (Kemnaker SKKNI)	CPL-12
\.


--
-- Data for Name: cpmk; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.cpmk (id_cpmk, deskripsi, id_cpl) FROM stdin;
CPMK-1.1	Menunjukkan sikap religius dalam perilaku akademik dan profesional.	CPL-01
CPMK-1.2	Mengambil keputusan berdasarkan nilai etika, hukum, dan Pancasila dalam konteks kehidupan kampus dan masyarakat.	CPL-01
CPMK-2.1	Bekerja sama dalam tim multidisiplin dengan menghargai perbedaan pandangan.	CPL-02
CPMK-2.2	Mengimplementasikan kedisiplinan dan kepedulian sosial dalam kegiatan akademik maupun non-akademik.	CPL-02
CPMK-3.1	Menunjukkan sikap tanggung jawab dalam penyelesaian tugas individu maupun kelompok.	CPL-03
CPMK-3.2	Mengembangkan kreativitas dan inovasi melalui proyek yang bernilai tambah.	CPL-03
CPMK-3.3	Menunjukkan sikap kewirausahaan dalam merancang solusi atau produk berbasis teknologi.	CPL-03
CPMK-4.1	Menjelaskan konsep, teori, dan metode di bidang keilmuan secara tepat.	CPL-04
CPMK-4.2	Menghubungkan teori dengan praktik pada studi kasus nyata.	CPL-04
CPMK-4.3	Mengidentifikasi permasalahan dengan menggunakan prinsip dan metode ilmiah.	CPL-04
CPMK-5.1	Menjelaskan perkembangan terbaru di bidang keilmuan.	CPL-05
CPMK-5.2	Mengevaluasi dampak perkembangan teknologi terhadap masyarakat dan profesi.	CPL-05
CPMK-6.1	Menganalisis permasalahan dengan pendekatan logis dan berbasis data.	CPL-06
CPMK-6.2	Menghasilkan solusi kreatif dan inovatif untuk permasalahan di bidang keilmuan.	CPL-06
CPMK-7.1	Mengambil keputusan berbasis data dalam penyelesaian proyek.	CPL-07
CPMK-7.2	Memimpin diskusi kelompok untuk menentukan alternatif solusi.	CPL-07
CPMK-7.3	Mengevaluasi risiko dari setiap alternatif keputusan.	CPL-07
CPMK-7.4	Melaksanakan keputusan yang telah disepakati secara konsisten.	CPL-07
CPMK-7.5	Mengevaluasi hasil keputusan dan membuat perbaikan berkelanjutan.	CPL-07
CPMK-7.6	Mendokumentasikan proses pengambilan keputusan untuk pembelajaran selanjutnya.	CPL-07
CPMK-8.1	Menyusun laporan ilmiah sesuai kaidah akademik.	CPL-08
CPMK-8.2	Memaparkan hasil kajian atau proyek secara lisan dengan komunikasi efektif.	CPL-08
CPMK-9.1	Menggunakan perangkat lunak manajemen referensi dan anti-plagiarisme.	CPL-09
CPMK-9.2	Menyimpan dan mengelola data penelitian dengan prosedur yang aman dan terstandar.	CPL-09
CPMK-10.1	Merancang produk/solusi berbasis prinsip desain yang etis dan berkelanjutan.	CPL-10
CPMK-10.2	Mengimplementasikan produk sesuai standar teknis dan keselamatan.	CPL-10
CPMK-10.3	Mengevaluasi kinerja produk dan dampaknya bagi pengguna dan lingkungan.	CPL-10
CPMK-11.1	Mengelola pembagian tugas dan memotivasi tim agar mencapai target.	CPL-11
CPMK-11.2	Melakukan refleksi diri untuk perbaikan kinerja tim.	CPL-11
\.


--
-- Data for Name: cpmk_mk; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.cpmk_mk (id_cpmk, id_mk) FROM stdin;
CPMK-1.1	MKK238
CPMK-1.1	MKU101
CPMK-1.2	MKU102
CPMK-1.2	MKU103
CPMK-1.2	MKU104
CPMK-2.1	MKU106
CPMK-2.1	MKU107
CPMK-2.2	MKP511
CPMK-2.2	MKP512
CPMK-3.1	MKP501
CPMK-3.1	MKP502
CPMK-3.1	MKP503
CPMK-3.2	MKE402
CPMK-3.2	MKU105
CPMK-3.3	MKE401
CPMK-3.3	MKE405
CPMK-4.1	MKK201
CPMK-4.1	MKU108
CPMK-4.1	MKU109
CPMK-4.2	MKK204
CPMK-4.2	MKK205
CPMK-4.2	MKU110
CPMK-4.3	MKK202
CPMK-4.3	MKK203
CPMK-4.3	MKK230
CPMK-5.1	MKK215
CPMK-5.1	MKK216
CPMK-5.1	MKK218
CPMK-5.2	MKE403
CPMK-5.2	MKE404
CPMK-5.2	MKK219
CPMK-6.1	MKK217
CPMK-6.1	MKK226
CPMK-6.1	MKK229
CPMK-6.2	MKK234
CPMK-6.2	MKK237
CPMK-6.2	MKK239
CPMK-7.1	MKE408
CPMK-7.1	MKE409
CPMK-7.1	MKK213
CPMK-7.2	MKP504
CPMK-7.2	MKP505
CPMK-7.3	MKE406
CPMK-7.3	MKE407
CPMK-7.4	MKP301
CPMK-7.4	MKP302
CPMK-7.4	MKP303
CPMK-7.4	MKP304
CPMK-7.4	MKP305
CPMK-7.4	MKP306
CPMK-7.4	MKP307
CPMK-7.4	MKP308
CPMK-7.4	MKP309
CPMK-7.4	MKP310
CPMK-7.5	MKE410
CPMK-7.6	MKK212
CPMK-8.1	MKK228
CPMK-8.2	MKK214
CPMK-9.1	MKP510
CPMK-9.2	MKK221
CPMK-10.1	MKK211
CPMK-10.2	MKK222
CPMK-10.3	MKK225
CPMK-11.1	MKP502
CPMK-11.2	MKP503
\.


--
-- Data for Name: dosen; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.dosen (nip, nama, password, created_at, role) FROM stdin;
123456789123456789	haidar	$2b$10$Rr1ZaytZJuT2clKK5ygTtOMzpla0BC6J4fJ4NOxeqWSCziWUhLiEK	2025-10-02 08:22:09.985071+07	\N
111111111111111111	shakila	$2b$10$yFJ4ZnVIzHRKmkUns6TLx.BMeigw7ta3j.NWJRxPXxi6e6z.LMcde	2025-10-17 09:40:45.249837+07	\N
222222222222222222	haidar	$2b$10$R.8a2ODxKf9ZBlaqCT3MVOjlEjSdE5Iob09dOK5ZXwMPuRlw1smcW	2025-10-17 09:41:03.871387+07	\N
\.


--
-- Data for Name: kurikulum; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.kurikulum (id_kurikulum, nama_kurikulum, tahun_mulai, jumlah_sks_minimal) FROM stdin;
2020	Kurikulum 2020	2020	144
\.


--
-- Data for Name: kurikulum_mk; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.kurikulum_mk (id_kurikulum, kode_mk, sks, semester) FROM stdin;
\.


--
-- Data for Name: mahasiswa; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.mahasiswa (nim, nama, password, created_at) FROM stdin;
24060120140001	Nurul Saputra	\N	\N
24060120140002	Dewi Wijaya	\N	\N
24060120140003	Aditya Tri	\N	\N
24060120140004	Galih Kurnia	\N	\N
24060120140005	Galih Nanda Wibowo	\N	\N
24060120140006	Lestari Lestari	\N	\N
24060120140007	Dewi Hari	\N	\N
24060120140008	Hendra Bayu Pratama	\N	\N
24060120140009	Budi Intan Ramadhan	\N	\N
24060120140010	Joko Lestari Septiani	\N	\N
24060120140011	Teguh Saputra	\N	\N
24060120140012	Indra Maulana Santoso	\N	\N
24060120140013	Indra Intan Putra	\N	\N
24060120140014	Joko Wijaya Syahrini	\N	\N
24060120140015	Nurul Saputra Yulianto	\N	\N
24060120140016	Mulyono Maulana	\N	\N
24060120140017	Utami Maulana	\N	\N
24060120140018	Citra Fitri Kurniawan	\N	\N
24060120140019	Rizki Intan	\N	\N
24060120140020	Mulyono Jaya Nugroho	\N	\N
24060120140021	Hendra Darma	\N	\N
24060120140022	Lestari Wijaya Handayani	\N	\N
24060120140023	Indra Kurnia Wibowo	\N	\N
24060120140024	Budi Bayu	\N	\N
24060120140025	Citra Fitri Syahrini	\N	\N
24060120140026	Galih Agus	\N	\N
24060120140027	Galih Darma	\N	\N
24060120140028	Sari Bayu	\N	\N
24060120140029	Indra Hari Hidayat	\N	\N
24060120140030	Nurul Bayu	\N	\N
24060120140031	Teguh Permata	\N	\N
24060120140032	Citra Bayu	\N	\N
24060120140033	Budi Saputra Utami	\N	\N
24060120140034	Citra Cahyo	\N	\N
24060120140035	Oktaviani Hari Kurniawan	\N	\N
24060120140036	Joko Saputra	\N	\N
24060120140037	Indra Maulana	\N	\N
24060120140038	Sari Maulana	\N	\N
24060120140039	Joko Permata	\N	\N
24060120140040	Dewi Erlangga	\N	\N
24060120140041	Oktaviani Gunawan Hidayat	\N	\N
24060120140042	Budi Erlangga	\N	\N
24060120140043	Aditya Rahma Wijaya	\N	\N
24060120140044	Aditya Permata	\N	\N
24060120140045	Fajar Fitri Kurniawan	\N	\N
24060120140046	Nurul Maulana	\N	\N
24060120140047	Galih Jaya Saputra	\N	\N
24060120140048	Joko Tri	\N	\N
24060120140049	Putri Hari	\N	\N
24060120140050	Citra Nanda Anggraini	\N	\N
24060121140001	Fajar Cahyo Kurniawan	\N	\N
24060121140002	Teguh Jaya Susanto	\N	\N
24060121140003	Kartika Bayu	\N	\N
24060121140004	Mulyono Permata Santoso	\N	\N
24060121140005	Teguh Bayu	\N	\N
24060121140006	Lestari Nanda Santoso	\N	\N
24060121140007	Rizki Saputra	\N	\N
24060121140008	Citra Agus	\N	\N
24060121140009	Oktaviani Rahma Saputra	\N	\N
24060121140010	Sari Permata	\N	\N
24060121140011	Mulyono Darma	\N	\N
24060121140012	Putri Saputra Septiani	\N	\N
24060121140013	Oktaviani Erlangga Kusuma	\N	\N
24060121140014	Indra Qori	\N	\N
24060121140015	Mulyono Jaya Handayani	\N	\N
24060121140016	Sari Agus	\N	\N
24060121140017	Rizki Cahyo Fauzi	\N	\N
24060121140018	Oktaviani Saputra	\N	\N
24060121140019	Putri Nanda Pratama	\N	\N
24060121140020	Joko Maulana Susanto	\N	\N
24060121140021	Galih Bayu Wijaya	\N	\N
24060121140022	Putri Wijaya Septiani	\N	\N
24060121140023	Hendra Fitri Syahrini	\N	\N
24060121140024	Teguh Agus Putra	\N	\N
24060121140025	Putri Agus Pratama	\N	\N
24060121140026	Hendra Lestari	\N	\N
24060121140027	Indra Nanda	\N	\N
24060121140028	Aditya Nanda	\N	\N
24060121140029	Joko Qori	\N	\N
24060121140030	Putri Intan	\N	\N
24060121140031	Putri Maulana	\N	\N
24060121140032	Budi Lestari	\N	\N
24060121140033	Hendra Lestari Syahrini	\N	\N
24060121140034	Utami Tri Anggraini	\N	\N
24060121140035	Lestari Gunawan Pratama	\N	\N
24060121140036	Lestari Jaya	\N	\N
24060121140037	Oktaviani Hari	\N	\N
24060121140038	Budi Wijaya	\N	\N
24060121140039	Nurul Intan Saputra	\N	\N
24060121140040	Nurul Fitri	\N	\N
24060121140041	Citra Darma	\N	\N
24060121140042	Galih Maulana Handayani	\N	\N
24060121140043	Joko Agus Putra	\N	\N
24060121140044	Dewi Saputra	\N	\N
24060121140045	Galih Hari	\N	\N
24060121140046	Budi Qori Ramadhan	\N	\N
24060121140047	Galih Tri	\N	\N
24060121140048	Hendra Rahma	\N	\N
24060121140049	Utami Maulana	\N	\N
24060121140050	Citra Jaya	\N	\N
24060122140001	Lestari Hari Santoso	\N	\N
24060122140002	Nurul Rahma Kurniawan	\N	\N
24060122140003	Citra Bayu	\N	\N
24060122140004	Utami Agus	\N	\N
24060122140005	Eko Erlangga Pratama	\N	\N
24060122140006	Hendra Rahma	\N	\N
24060122140007	Budi Wijaya Kusuma	\N	\N
24060122140008	Dewi Agus	\N	\N
24060122140009	Lestari Rahma	\N	\N
24060122140010	Lestari Qori	\N	\N
24060122140011	Nurul Fitri Ramadhan	\N	\N
24060122140012	Budi Darma	\N	\N
24060122140013	Aditya Fitri	\N	\N
24060122140014	Aditya Intan Pratama	\N	\N
24060122140015	Rizki Nanda Wibowo	\N	\N
24060122140016	Fajar Kurnia	\N	\N
24060122140017	Joko Hari Kurniawan	\N	\N
24060122140018	Joko Bayu	\N	\N
24060122140019	Rizki Erlangga	\N	\N
24060122140020	Galih Rahma Saputra	\N	\N
24060122140021	Galih Fitri Ramadhan	\N	\N
24060122140022	Utami Fitri Septiani	\N	\N
24060122140023	Rizki Rahma	\N	\N
24060122140024	Citra Hari Nugroho	\N	\N
24060122140025	Indra Erlangga Utami	\N	\N
24060122140026	Hendra Agus Wijaya	\N	\N
24060122140027	Nurul Jaya Utami	\N	\N
24060122140028	Kartika Maulana Ramadhan	\N	\N
24060122140029	Eko Darma	\N	\N
24060122140030	Utami Permata	\N	\N
24060122140031	Citra Wijaya Putra	\N	\N
24060122140032	Eko Jaya Wibowo	\N	\N
24060122140033	Kartika Gunawan	\N	\N
24060122140034	Hendra Cahyo Handayani	\N	\N
24060122140035	Aditya Intan	\N	\N
24060122140036	Kartika Rahma Septiani	\N	\N
24060122140037	Fajar Fitri	\N	\N
24060122140038	Lestari Maulana Wijaya	\N	\N
24060122140039	Dewi Lestari	\N	\N
24060122140040	Joko Nanda Kurniawan	\N	\N
24060122140041	Lestari Rahma	\N	\N
24060122140042	Aditya Qori	\N	\N
24060122140043	Putri Permata Syahrini	\N	\N
24060122140044	Sari Permata	\N	\N
24060122140045	Aditya Hari Kusuma	\N	\N
24060122140046	Fajar Lestari Santoso	\N	\N
24060122140047	Mulyono Jaya Fauzi	\N	\N
24060122140048	Aditya Intan	\N	\N
24060122140049	Teguh Maulana Santoso	\N	\N
24060122140050	Putri Maulana Kusuma	\N	\N
24060123140001	Joko Darma	\N	\N
24060123140002	Dewi Jaya Syahrini	\N	\N
24060123140003	Rizki Cahyo Septiani	\N	\N
24060123140004	Indra Permata	\N	\N
24060123140005	Lestari Permata Handayani	\N	\N
24060123140006	Joko Darma	\N	\N
24060123140007	Sari Maulana	\N	\N
24060123140008	Teguh Fitri	\N	\N
24060123140009	Citra Lestari	\N	\N
24060123140010	Sari Rahma	\N	\N
24060123140011	Aditya Hari Susanto	\N	\N
24060123140012	Joko Darma	\N	\N
24060123140013	Hendra Darma Pratama	\N	\N
24060123140014	Kartika Kurnia Santoso	\N	\N
24060123140015	Citra Fitri	\N	\N
24060123140016	Mulyono Rahma	\N	\N
24060123140017	Aditya Intan	\N	\N
24060123140018	Aditya Kurnia	\N	\N
24060123140019	Indra Jaya	\N	\N
24060123140020	Kartika Agus	\N	\N
24060123140021	Citra Saputra Putra	\N	\N
24060123140022	Utami Lestari	\N	\N
24060123140023	Budi Fitri Ramadhan	\N	\N
24060123140024	Lestari Intan	\N	\N
24060123140025	Lestari Saputra Kurniawan	\N	\N
24060123140026	Oktaviani Agus Anggraini	\N	\N
24060123140027	Fajar Jaya	\N	\N
24060123140028	Dewi Saputra	\N	\N
24060123140029	Utami Fitri	\N	\N
24060123140030	Eko Erlangga Utami	\N	\N
24060123140031	Fajar Jaya Putra	\N	\N
24060123140032	Sari Kurnia Septiani	\N	\N
24060123140033	Oktaviani Lestari	\N	\N
24060123140034	Joko Lestari	\N	\N
24060123140035	Rizki Tri	\N	\N
24060123140036	Fajar Jaya Anggraini	\N	\N
24060123140037	Eko Agus	\N	\N
24060123140038	Oktaviani Qori Cahyadi	\N	\N
24060123140039	Galih Permata	\N	\N
24060123140040	Sari Darma Putra	\N	\N
24060123140041	Budi Tri	\N	\N
24060123140042	Galih Qori	\N	\N
24060123140043	Eko Qori	\N	\N
24060123140044	Galih Permata	\N	\N
24060123140045	Joko Hari Fauzi	\N	\N
24060123140046	Sari Bayu Nugroho	\N	\N
24060123140047	Citra Wijaya	\N	\N
24060123140048	Sari Nanda	\N	\N
24060123140049	Sari Nanda Putra	\N	\N
24060123140050	Aditya Intan	\N	\N
\.


--
-- Data for Name: mk; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.mk (kode_mk, nama_mk, deskripsi) FROM stdin;
MKU101	Agama dan Etika Profesi	\N
MKU102	Pancasila dan Kewarganegaraan	\N
MKU103	Bahasa Indonesia Akademik	\N
MKU104	Bahasa Inggris Akademik	\N
MKU105	Kewirausahaan	\N
MKU106	Logika & Berpikir Kritis	\N
MKU107	Komunikasi Efektif	\N
MKU108	Statistik Dasar	\N
MKU109	Matematika Dasar	\N
MKU110	Probabilitas & Statistika Lanjut	\N
MKK201	Pengantar Ilmu Komputer	\N
MKK202	Dasar-Dasar Pemrograman	\N
MKK203	Struktur Data	\N
MKK204	Algoritma & Kompleksitas	\N
MKK205	Organisasi & Arsitektur Komputer	\N
MKK206	Sistem Operasi	\N
MKK207	Jaringan Komputer	\N
MKK208	Basis Data	\N
MKK209	Pemrograman Web	\N
MKK210	Pemrograman Berorientasi Objek	\N
MKK211	Rekayasa Perangkat Lunak	\N
MKK212	Analisis & Desain Sistem	\N
MKK213	Manajemen Proyek TI	\N
MKK214	Interaksi Manusia & Komputer	\N
MKK215	Kecerdasan Buatan	\N
MKK216	Pembelajaran Mesin	\N
MKK217	Data Mining	\N
MKK218	Big Data & Analitik	\N
MKK219	Cloud Computing	\N
MKK220	Internet of Things (IoT)	\N
MKK221	Keamanan Siber	\N
MKK222	Sistem Terdistribusi	\N
MKK223	Pengembangan Aplikasi Mobile	\N
MKK224	Pemrograman Lanjut (Python/R)	\N
MKK225	Pemrograman Game Dasar	\N
MKK226	Visualisasi Data	\N
MKK227	Sistem Informasi Geografis	\N
MKK228	Metodologi Penelitian	\N
MKK229	Kecerdasan Komputasional	\N
MKK230	Teori Bahasa & Automata	\N
MKK231	Kompilator	\N
MKK232	Manajemen Basis Data	\N
MKK233	Data Warehouse & OLAP	\N
MKK234	Analisis Performa Sistem	\N
MKK235	Sistem Embedded	\N
MKK236	Robotika Dasar	\N
MKK237	Analisis Keputusan	\N
MKK238	Etika & Regulasi TI	\N
MKK239	Komputasi Awan Terapan	\N
MKP301	Praktikum Pemrograman Dasar	\N
MKP302	Praktikum Basis Data	\N
MKP303	Praktikum Jaringan	\N
MKP304	Praktikum Sistem Operasi	\N
MKP305	Praktikum Web Programming	\N
MKP306	Praktikum Mobile Development	\N
MKP307	Praktikum Data Mining	\N
MKP308	Praktikum IoT	\N
MKP309	Praktikum Cloud Computing	\N
MKP310	Praktikum AI/ML	\N
MKE401	Sistem Informasi Manajemen	\N
MKE402	E-Business & Digital Economy	\N
MKE403	Teknologi Finansial (FinTech)	\N
MKE404	Teknologi Kesehatan Digital	\N
MKE405	Analisis Bisnis	\N
MKE406	Sistem Enterprise (ERP)	\N
MKE407	Audit & Tata Kelola TI	\N
MKE408	IT Service Management (ITIL)	\N
MKE409	Manajemen Risiko TI	\N
MKP501	Proyek 1 – Perancangan Sistem	\N
MKP502	Proyek 2 – Implementasi Sistem	\N
MKP503	Proyek 3 – Integrasi & Uji Sistem	\N
MKP504	Kuliah Kerja Praktik / PKL	\N
MKP505	Magang Industri	\N
MKP506	Seminar Proposal	\N
MKP507	Skripsi / Tugas Akhir	\N
MKP508	Presentasi Hasil Riset	\N
MKP509	Publikasi Ilmiah	\N
MKP510	Capstone Project	\N
MKP511	Kegiatan MBKM (Transfer SKS)	\N
MKP512	Kompetisi/Pengabdian Masyarakat	\N
\.


--
-- Data for Name: mk_periode; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.mk_periode (id_kurikulum, kode_mk, id_periode, sks, jenis_mk) FROM stdin;
2020	MKU102	20201	2	\N
2020	MKU103	20201	2	\N
2020	MKU104	20201	2	\N
2020	MKU106	20201	2	\N
2020	MKU107	20201	2	\N
2020	MKU108	20201	2	\N
2020	MKU109	20201	2	\N
2020	MKK201	20201	3	\N
2020	MKK202	20201	3	\N
2020	MKU101	20211	2	\N
2020	MKU102	20211	2	\N
2020	MKU103	20211	2	\N
2020	MKU104	20211	2	\N
2020	MKU106	20211	2	\N
2020	MKU107	20211	2	\N
2020	MKU108	20211	2	\N
2020	MKU109	20211	2	\N
2020	MKK201	20211	3	\N
2020	MKK202	20211	3	\N
2020	MKU101	20221	2	\N
2020	MKU102	20221	2	\N
2020	MKU103	20221	2	\N
2020	MKU104	20221	2	\N
2020	MKU106	20221	2	\N
2020	MKU107	20221	2	\N
2020	MKU108	20221	2	\N
2020	MKU109	20221	2	\N
2020	MKK201	20221	3	\N
2020	MKK202	20221	3	\N
2020	MKU101	20231	2	\N
2020	MKU102	20231	2	\N
2020	MKU103	20231	2	\N
2020	MKU104	20231	2	\N
2020	MKU106	20231	2	\N
2020	MKU107	20231	2	\N
2020	MKU108	20231	2	\N
2020	MKU109	20231	2	\N
2020	MKK201	20231	3	\N
2020	MKK202	20231	3	\N
\.


--
-- Data for Name: nilai_mk; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.nilai_mk (id_periode, kode_mk, nim, nilai_akhir) FROM stdin;
20201	MKU101	24060120140001	96.09
20201	MKU102	24060120140001	78.86
20201	MKU103	24060120140001	88.77
20201	MKU104	24060120140001	82.67
20201	MKU106	24060120140001	58.82
20201	MKU107	24060120140001	54.78
20201	MKU108	24060120140001	91.56
20201	MKU109	24060120140001	70.31
20201	MKK201	24060120140001	97.96
20201	MKK202	24060120140001	60.87
20201	MKU101	24060120140002	55.13
20201	MKU102	24060120140002	84.60
20201	MKU103	24060120140002	64.90
20201	MKU104	24060120140002	85.24
20201	MKU106	24060120140002	68.46
20201	MKU107	24060120140002	72.22
20201	MKU108	24060120140002	55.73
20201	MKU109	24060120140002	71.39
20201	MKK201	24060120140002	99.34
20201	MKK202	24060120140002	95.10
20201	MKU101	24060120140003	84.86
20201	MKU102	24060120140003	82.10
20201	MKU103	24060120140003	92.91
20201	MKU104	24060120140003	92.17
20201	MKU106	24060120140003	64.38
20201	MKU107	24060120140003	95.51
20201	MKU108	24060120140003	74.23
20201	MKU109	24060120140003	57.66
20201	MKK201	24060120140003	52.09
20201	MKK202	24060120140003	52.98
20201	MKU101	24060120140004	99.54
20201	MKU102	24060120140004	52.30
20201	MKU103	24060120140004	63.19
20201	MKU104	24060120140004	79.49
20201	MKU106	24060120140004	98.91
20201	MKU107	24060120140004	78.83
20201	MKU108	24060120140004	57.21
20201	MKU109	24060120140004	73.42
20201	MKK201	24060120140004	56.36
20201	MKK202	24060120140004	53.12
20201	MKU101	24060120140005	72.29
20201	MKU102	24060120140005	62.06
20201	MKU103	24060120140005	99.75
20201	MKU104	24060120140005	54.12
20201	MKU106	24060120140005	93.13
20201	MKU107	24060120140005	93.94
20201	MKU108	24060120140005	59.46
20201	MKU109	24060120140005	86.13
20201	MKK201	24060120140005	95.36
20201	MKK202	24060120140005	59.19
20201	MKU101	24060120140006	88.00
20201	MKU102	24060120140006	87.88
20201	MKU103	24060120140006	92.98
20201	MKU104	24060120140006	58.88
20201	MKU106	24060120140006	79.40
20201	MKU107	24060120140006	80.67
20201	MKU108	24060120140006	87.19
20201	MKU109	24060120140006	63.48
20201	MKK201	24060120140006	51.25
20201	MKK202	24060120140006	93.27
20201	MKU101	24060120140007	96.50
20201	MKU102	24060120140007	55.61
20201	MKU103	24060120140007	83.58
20201	MKU104	24060120140007	78.76
20201	MKU106	24060120140007	82.21
20201	MKU107	24060120140007	62.25
20201	MKU108	24060120140007	71.67
20201	MKU109	24060120140007	74.30
20201	MKK201	24060120140007	75.69
20201	MKK202	24060120140007	74.09
20201	MKU101	24060120140008	63.98
20201	MKU102	24060120140008	57.63
20201	MKU103	24060120140008	76.80
20201	MKU104	24060120140008	57.19
20201	MKU106	24060120140008	70.89
20201	MKU107	24060120140008	87.96
20201	MKU108	24060120140008	75.57
20201	MKU109	24060120140008	99.87
20201	MKK201	24060120140008	62.19
20201	MKK202	24060120140008	98.55
20201	MKU101	24060120140009	59.97
20201	MKU102	24060120140009	95.23
20201	MKU103	24060120140009	95.31
20201	MKU104	24060120140009	75.77
20201	MKU106	24060120140009	59.60
20201	MKU107	24060120140009	58.23
20201	MKU108	24060120140009	85.21
20201	MKU109	24060120140009	90.15
20201	MKK201	24060120140009	82.41
20201	MKK202	24060120140009	91.31
20201	MKU101	24060120140010	73.62
20201	MKU102	24060120140010	84.58
20201	MKU103	24060120140010	96.75
20201	MKU104	24060120140010	97.88
20201	MKU106	24060120140010	51.35
20201	MKU107	24060120140010	76.44
20201	MKU108	24060120140010	65.17
20201	MKU109	24060120140010	87.89
20201	MKK201	24060120140010	79.38
20201	MKK202	24060120140010	66.24
20201	MKU101	24060120140011	61.42
20201	MKU102	24060120140011	76.11
20201	MKU103	24060120140011	87.39
20201	MKU104	24060120140011	74.99
20201	MKU106	24060120140011	84.46
20201	MKU107	24060120140011	66.41
20201	MKU108	24060120140011	50.68
20201	MKU109	24060120140011	89.66
20201	MKK201	24060120140011	54.42
20201	MKK202	24060120140011	74.26
20201	MKU101	24060120140012	80.90
20201	MKU102	24060120140012	63.68
20201	MKU103	24060120140012	76.51
20201	MKU104	24060120140012	77.95
20201	MKU106	24060120140012	80.58
20201	MKU107	24060120140012	92.08
20201	MKU108	24060120140012	78.53
20201	MKU109	24060120140012	64.14
20201	MKK201	24060120140012	53.47
20201	MKK202	24060120140012	96.04
20201	MKU101	24060120140013	81.90
20201	MKU102	24060120140013	95.30
20201	MKU103	24060120140013	62.74
20201	MKU104	24060120140013	86.81
20201	MKU106	24060120140013	86.57
20201	MKU107	24060120140013	63.19
20201	MKU108	24060120140013	87.22
20201	MKU109	24060120140013	66.65
20201	MKK201	24060120140013	50.19
20201	MKK202	24060120140013	67.66
20201	MKU101	24060120140014	56.65
20201	MKU102	24060120140014	92.20
20201	MKU103	24060120140014	57.95
20201	MKU104	24060120140014	60.70
20201	MKU106	24060120140014	98.68
20201	MKU107	24060120140014	90.50
20201	MKU108	24060120140014	77.70
20201	MKU109	24060120140014	85.16
20201	MKK201	24060120140014	67.63
20201	MKK202	24060120140014	99.99
20201	MKU101	24060120140015	55.96
20201	MKU102	24060120140015	96.45
20201	MKU103	24060120140015	52.62
20201	MKU104	24060120140015	77.87
20201	MKU106	24060120140015	66.83
20201	MKU107	24060120140015	64.53
20201	MKU108	24060120140015	71.28
20201	MKU109	24060120140015	54.96
20201	MKK201	24060120140015	86.42
20201	MKK202	24060120140015	97.52
20201	MKU101	24060120140016	70.04
20201	MKU102	24060120140016	82.04
20201	MKU103	24060120140016	63.18
20201	MKU104	24060120140016	82.52
20201	MKU106	24060120140016	68.24
20201	MKU107	24060120140016	75.26
20201	MKU108	24060120140016	85.53
20201	MKU109	24060120140016	90.64
20201	MKK201	24060120140016	64.99
20201	MKK202	24060120140016	60.27
20201	MKU101	24060120140017	80.20
20201	MKU102	24060120140017	63.53
20201	MKU103	24060120140017	80.44
20201	MKU104	24060120140017	85.96
20201	MKU106	24060120140017	75.22
20201	MKU107	24060120140017	99.35
20201	MKU108	24060120140017	64.92
20201	MKU109	24060120140017	89.53
20201	MKK201	24060120140017	89.53
20201	MKK202	24060120140017	75.88
20201	MKU101	24060120140018	64.47
20201	MKU102	24060120140018	89.55
20201	MKU103	24060120140018	51.69
20201	MKU104	24060120140018	93.88
20201	MKU106	24060120140018	84.34
20201	MKU107	24060120140018	53.65
20201	MKU108	24060120140018	72.77
20201	MKU109	24060120140018	69.00
20201	MKK201	24060120140018	71.51
20201	MKK202	24060120140018	57.83
20201	MKU101	24060120140019	63.66
20201	MKU102	24060120140019	69.74
20201	MKU103	24060120140019	66.72
20201	MKU104	24060120140019	82.57
20201	MKU106	24060120140019	55.57
20201	MKU107	24060120140019	78.16
20201	MKU108	24060120140019	55.13
20201	MKU109	24060120140019	85.17
20201	MKK201	24060120140019	91.65
20201	MKK202	24060120140019	83.07
20201	MKU101	24060120140020	81.61
20201	MKU102	24060120140020	71.69
20201	MKU103	24060120140020	63.78
20201	MKU104	24060120140020	64.90
20201	MKU106	24060120140020	80.96
20201	MKU107	24060120140020	92.92
20201	MKU108	24060120140020	50.94
20201	MKU109	24060120140020	57.71
20201	MKK201	24060120140020	55.93
20201	MKK202	24060120140020	62.74
20201	MKU101	24060120140021	93.84
20201	MKU102	24060120140021	64.14
20201	MKU103	24060120140021	82.10
20201	MKU104	24060120140021	95.04
20201	MKU106	24060120140021	71.71
20201	MKU107	24060120140021	53.72
20201	MKU108	24060120140021	82.99
20201	MKU109	24060120140021	91.32
20201	MKK201	24060120140021	67.24
20201	MKK202	24060120140021	56.99
20201	MKU101	24060120140022	78.43
20201	MKU102	24060120140022	87.21
20201	MKU103	24060120140022	83.46
20201	MKU104	24060120140022	88.33
20201	MKU106	24060120140022	87.73
20201	MKU107	24060120140022	61.70
20201	MKU108	24060120140022	91.68
20201	MKU109	24060120140022	53.30
20201	MKK201	24060120140022	74.74
20201	MKK202	24060120140022	87.30
20201	MKU101	24060120140023	61.64
20201	MKU102	24060120140023	76.63
20201	MKU103	24060120140023	59.61
20201	MKU104	24060120140023	70.06
20201	MKU106	24060120140023	80.73
20201	MKU107	24060120140023	77.13
20201	MKU108	24060120140023	70.84
20201	MKU109	24060120140023	62.86
20201	MKK201	24060120140023	95.87
20201	MKK202	24060120140023	85.80
20201	MKU101	24060120140024	56.39
20201	MKU102	24060120140024	75.45
20201	MKU103	24060120140024	68.22
20201	MKU104	24060120140024	57.86
20201	MKU106	24060120140024	75.98
20201	MKU107	24060120140024	54.63
20201	MKU108	24060120140024	74.35
20201	MKU109	24060120140024	53.07
20201	MKK201	24060120140024	73.56
20201	MKK202	24060120140024	80.00
20201	MKU101	24060120140025	97.73
20201	MKU102	24060120140025	63.02
20201	MKU103	24060120140025	54.75
20201	MKU104	24060120140025	72.05
20201	MKU106	24060120140025	95.81
20201	MKU107	24060120140025	99.63
20201	MKU108	24060120140025	83.87
20201	MKU109	24060120140025	70.40
20201	MKK201	24060120140025	85.25
20201	MKK202	24060120140025	97.44
20201	MKU101	24060120140026	59.40
20201	MKU102	24060120140026	54.73
20201	MKU103	24060120140026	76.94
20201	MKU104	24060120140026	56.20
20201	MKU106	24060120140026	83.77
20201	MKU107	24060120140026	56.01
20201	MKU108	24060120140026	85.41
20201	MKU109	24060120140026	91.24
20201	MKK201	24060120140026	60.84
20201	MKK202	24060120140026	81.47
20201	MKU101	24060120140027	64.64
20201	MKU102	24060120140027	76.98
20201	MKU103	24060120140027	88.04
20201	MKU104	24060120140027	53.88
20201	MKU106	24060120140027	83.88
20201	MKU107	24060120140027	82.47
20201	MKU108	24060120140027	86.38
20201	MKU109	24060120140027	91.51
20201	MKK201	24060120140027	62.14
20201	MKK202	24060120140027	62.52
20201	MKU101	24060120140028	60.43
20201	MKU102	24060120140028	90.81
20201	MKU103	24060120140028	53.99
20201	MKU104	24060120140028	85.54
20201	MKU106	24060120140028	94.83
20201	MKU107	24060120140028	84.04
20201	MKU108	24060120140028	99.82
20201	MKU109	24060120140028	87.72
20201	MKK201	24060120140028	55.08
20201	MKK202	24060120140028	91.07
20201	MKU101	24060120140029	99.42
20201	MKU102	24060120140029	95.50
20201	MKU103	24060120140029	55.17
20201	MKU104	24060120140029	83.45
20201	MKU106	24060120140029	73.60
20201	MKU107	24060120140029	85.52
20201	MKU108	24060120140029	83.34
20201	MKU109	24060120140029	53.93
20201	MKK201	24060120140029	75.45
20201	MKK202	24060120140029	53.82
20201	MKU101	24060120140030	82.29
20201	MKU102	24060120140030	70.18
20201	MKU103	24060120140030	78.45
20201	MKU104	24060120140030	99.68
20201	MKU106	24060120140030	99.89
20201	MKU107	24060120140030	77.84
20201	MKU108	24060120140030	92.49
20201	MKU109	24060120140030	90.46
20201	MKK201	24060120140030	55.56
20201	MKK202	24060120140030	76.74
20201	MKU101	24060120140031	65.04
20201	MKU102	24060120140031	59.96
20201	MKU103	24060120140031	68.70
20201	MKU104	24060120140031	76.47
20201	MKU106	24060120140031	81.00
20201	MKU107	24060120140031	68.30
20201	MKU108	24060120140031	80.24
20201	MKU109	24060120140031	83.15
20201	MKK201	24060120140031	61.14
20201	MKK202	24060120140031	97.22
20201	MKU101	24060120140032	55.26
20201	MKU102	24060120140032	83.14
20201	MKU103	24060120140032	97.36
20201	MKU104	24060120140032	82.78
20201	MKU106	24060120140032	55.90
20201	MKU107	24060120140032	59.69
20201	MKU108	24060120140032	91.23
20201	MKU109	24060120140032	55.71
20201	MKK201	24060120140032	96.71
20201	MKK202	24060120140032	97.39
20201	MKU101	24060120140033	85.33
20201	MKU102	24060120140033	92.89
20201	MKU103	24060120140033	96.73
20201	MKU104	24060120140033	51.52
20201	MKU106	24060120140033	50.89
20201	MKU107	24060120140033	85.43
20201	MKU108	24060120140033	80.64
20201	MKU109	24060120140033	59.45
20201	MKK201	24060120140033	62.97
20201	MKK202	24060120140033	79.64
20201	MKU101	24060120140034	86.11
20201	MKU102	24060120140034	86.87
20201	MKU103	24060120140034	81.05
20201	MKU104	24060120140034	81.89
20201	MKU106	24060120140034	60.41
20201	MKU107	24060120140034	77.97
20201	MKU108	24060120140034	78.89
20201	MKU109	24060120140034	58.01
20201	MKK201	24060120140034	73.22
20201	MKK202	24060120140034	52.61
20201	MKU101	24060120140035	94.58
20201	MKU102	24060120140035	53.19
20201	MKU103	24060120140035	90.29
20201	MKU104	24060120140035	50.69
20201	MKU106	24060120140035	85.91
20201	MKU107	24060120140035	54.59
20201	MKU108	24060120140035	50.99
20201	MKU109	24060120140035	68.25
20201	MKK201	24060120140035	68.45
20201	MKK202	24060120140035	86.43
20201	MKU101	24060120140036	66.77
20201	MKU102	24060120140036	74.40
20201	MKU103	24060120140036	84.95
20201	MKU104	24060120140036	61.85
20201	MKU106	24060120140036	61.30
20201	MKU107	24060120140036	94.93
20201	MKU108	24060120140036	77.94
20201	MKU109	24060120140036	65.39
20201	MKK201	24060120140036	67.34
20201	MKK202	24060120140036	74.13
20201	MKU101	24060120140037	95.81
20201	MKU102	24060120140037	50.78
20201	MKU103	24060120140037	76.60
20201	MKU104	24060120140037	94.29
20201	MKU106	24060120140037	58.65
20201	MKU107	24060120140037	82.30
20201	MKU108	24060120140037	58.43
20201	MKU109	24060120140037	70.84
20201	MKK201	24060120140037	54.54
20201	MKK202	24060120140037	93.51
20201	MKU101	24060120140038	73.82
20201	MKU102	24060120140038	55.96
20201	MKU103	24060120140038	81.50
20201	MKU104	24060120140038	78.03
20201	MKU106	24060120140038	69.86
20201	MKU107	24060120140038	63.38
20201	MKU108	24060120140038	54.24
20201	MKU109	24060120140038	71.10
20201	MKK201	24060120140038	54.60
20201	MKK202	24060120140038	99.50
20201	MKU101	24060120140039	68.60
20201	MKU102	24060120140039	93.24
20201	MKU103	24060120140039	67.21
20201	MKU104	24060120140039	89.00
20201	MKU106	24060120140039	92.41
20201	MKU107	24060120140039	86.37
20201	MKU108	24060120140039	84.74
20201	MKU109	24060120140039	80.94
20201	MKK201	24060120140039	96.07
20201	MKK202	24060120140039	55.18
20201	MKU101	24060120140040	95.25
20201	MKU102	24060120140040	69.74
20201	MKU103	24060120140040	50.80
20201	MKU104	24060120140040	53.63
20201	MKU106	24060120140040	78.54
20201	MKU107	24060120140040	81.76
20201	MKU108	24060120140040	54.42
20201	MKU109	24060120140040	90.93
20201	MKK201	24060120140040	74.28
20201	MKK202	24060120140040	70.97
20201	MKU101	24060120140041	59.15
20201	MKU102	24060120140041	64.60
20201	MKU103	24060120140041	98.00
20201	MKU104	24060120140041	85.62
20201	MKU106	24060120140041	75.83
20201	MKU107	24060120140041	96.82
20201	MKU108	24060120140041	79.59
20201	MKU109	24060120140041	71.61
20201	MKK201	24060120140041	50.08
20201	MKK202	24060120140041	85.51
20201	MKU101	24060120140042	51.39
20201	MKU102	24060120140042	96.34
20201	MKU103	24060120140042	78.04
20201	MKU104	24060120140042	89.30
20201	MKU106	24060120140042	94.30
20201	MKU107	24060120140042	58.16
20201	MKU108	24060120140042	53.31
20201	MKU109	24060120140042	90.50
20201	MKK201	24060120140042	57.96
20201	MKK202	24060120140042	75.14
20201	MKU101	24060120140043	74.96
20201	MKU102	24060120140043	70.00
20201	MKU103	24060120140043	54.56
20201	MKU104	24060120140043	84.72
20201	MKU106	24060120140043	96.22
20201	MKU107	24060120140043	68.61
20201	MKU108	24060120140043	82.46
20201	MKU109	24060120140043	57.03
20201	MKK201	24060120140043	64.46
20201	MKK202	24060120140043	78.48
20201	MKU101	24060120140044	54.06
20201	MKU102	24060120140044	83.68
20201	MKU103	24060120140044	78.54
20201	MKU104	24060120140044	61.71
20201	MKU106	24060120140044	60.31
20201	MKU107	24060120140044	50.34
20201	MKU108	24060120140044	89.90
20201	MKU109	24060120140044	50.70
20201	MKK201	24060120140044	81.13
20201	MKK202	24060120140044	52.93
20201	MKU101	24060120140045	60.13
20201	MKU102	24060120140045	88.90
20201	MKU103	24060120140045	66.10
20201	MKU104	24060120140045	80.87
20201	MKU106	24060120140045	95.41
20201	MKU107	24060120140045	99.65
20201	MKU108	24060120140045	76.50
20201	MKU109	24060120140045	54.86
20201	MKK201	24060120140045	56.03
20201	MKK202	24060120140045	78.99
20201	MKU101	24060120140046	94.62
20201	MKU102	24060120140046	78.60
20201	MKU103	24060120140046	66.57
20201	MKU104	24060120140046	61.91
20201	MKU106	24060120140046	68.33
20201	MKU107	24060120140046	64.09
20201	MKU108	24060120140046	77.71
20201	MKU109	24060120140046	66.08
20201	MKK201	24060120140046	85.09
20201	MKK202	24060120140046	91.31
20201	MKU101	24060120140047	87.95
20201	MKU102	24060120140047	69.14
20201	MKU103	24060120140047	77.95
20201	MKU104	24060120140047	85.42
20201	MKU106	24060120140047	95.77
20201	MKU107	24060120140047	54.65
20201	MKU108	24060120140047	58.61
20201	MKU109	24060120140047	75.60
20201	MKK201	24060120140047	62.17
20201	MKK202	24060120140047	86.15
20201	MKU101	24060120140048	72.95
20201	MKU102	24060120140048	62.43
20201	MKU103	24060120140048	61.52
20201	MKU104	24060120140048	93.86
20201	MKU106	24060120140048	63.07
20201	MKU107	24060120140048	70.74
20201	MKU108	24060120140048	78.42
20201	MKU109	24060120140048	54.39
20201	MKK201	24060120140048	92.95
20201	MKK202	24060120140048	93.55
20201	MKU101	24060120140049	71.39
20201	MKU102	24060120140049	67.56
20201	MKU103	24060120140049	99.65
20201	MKU104	24060120140049	97.71
20201	MKU106	24060120140049	79.64
20201	MKU107	24060120140049	61.74
20201	MKU108	24060120140049	50.33
20201	MKU109	24060120140049	89.92
20201	MKK201	24060120140049	65.86
20201	MKK202	24060120140049	72.57
20201	MKU101	24060120140050	90.16
20201	MKU102	24060120140050	74.40
20201	MKU103	24060120140050	95.49
20201	MKU104	24060120140050	74.02
20201	MKU106	24060120140050	69.62
20201	MKU107	24060120140050	76.14
20201	MKU108	24060120140050	74.80
20201	MKU109	24060120140050	75.66
20201	MKK201	24060120140050	93.18
20201	MKK202	24060120140050	60.95
20211	MKU101	24060121140001	91.05
20211	MKU102	24060121140001	87.49
20211	MKU103	24060121140001	73.18
20211	MKU104	24060121140001	78.64
20211	MKU106	24060121140001	95.54
20211	MKU107	24060121140001	54.08
20211	MKU108	24060121140001	89.64
20211	MKU109	24060121140001	65.01
20211	MKK201	24060121140001	79.15
20211	MKK202	24060121140001	81.30
20211	MKU101	24060121140002	99.96
20211	MKU102	24060121140002	88.27
20211	MKU103	24060121140002	84.50
20211	MKU104	24060121140002	68.83
20211	MKU106	24060121140002	53.05
20211	MKU107	24060121140002	82.51
20211	MKU108	24060121140002	83.41
20211	MKU109	24060121140002	99.29
20211	MKK201	24060121140002	84.34
20211	MKK202	24060121140002	51.89
20211	MKU101	24060121140003	59.24
20211	MKU102	24060121140003	53.28
20211	MKU103	24060121140003	57.08
20211	MKU104	24060121140003	96.23
20211	MKU106	24060121140003	65.02
20211	MKU107	24060121140003	95.11
20211	MKU108	24060121140003	56.05
20211	MKU109	24060121140003	62.92
20211	MKK201	24060121140003	69.07
20211	MKK202	24060121140003	50.72
20211	MKU101	24060121140004	73.69
20211	MKU102	24060121140004	70.03
20211	MKU103	24060121140004	99.63
20211	MKU104	24060121140004	63.02
20211	MKU106	24060121140004	81.38
20211	MKU107	24060121140004	77.59
20211	MKU108	24060121140004	73.94
20211	MKU109	24060121140004	96.28
20211	MKK201	24060121140004	60.94
20211	MKK202	24060121140004	79.03
20211	MKU101	24060121140005	83.73
20211	MKU102	24060121140005	79.03
20211	MKU103	24060121140005	87.62
20211	MKU104	24060121140005	88.47
20211	MKU106	24060121140005	54.14
20211	MKU107	24060121140005	77.03
20211	MKU108	24060121140005	74.94
20211	MKU109	24060121140005	81.36
20211	MKK201	24060121140005	70.32
20211	MKK202	24060121140005	86.13
20211	MKU101	24060121140006	77.30
20211	MKU102	24060121140006	75.40
20211	MKU103	24060121140006	99.51
20211	MKU104	24060121140006	69.62
20211	MKU106	24060121140006	87.39
20211	MKU107	24060121140006	80.86
20211	MKU108	24060121140006	57.39
20211	MKU109	24060121140006	73.79
20211	MKK201	24060121140006	55.77
20211	MKK202	24060121140006	94.05
20211	MKU101	24060121140007	88.49
20211	MKU102	24060121140007	68.07
20211	MKU103	24060121140007	54.47
20211	MKU104	24060121140007	64.34
20211	MKU106	24060121140007	52.88
20211	MKU107	24060121140007	57.58
20211	MKU108	24060121140007	94.77
20211	MKU109	24060121140007	72.18
20211	MKK201	24060121140007	92.45
20211	MKK202	24060121140007	91.02
20211	MKU101	24060121140008	98.85
20211	MKU102	24060121140008	77.26
20211	MKU103	24060121140008	55.56
20211	MKU104	24060121140008	93.18
20211	MKU106	24060121140008	82.89
20211	MKU107	24060121140008	72.65
20211	MKU108	24060121140008	74.50
20211	MKU109	24060121140008	71.38
20211	MKK201	24060121140008	55.35
20211	MKK202	24060121140008	85.31
20211	MKU101	24060121140009	70.92
20211	MKU102	24060121140009	67.95
20211	MKU103	24060121140009	56.58
20211	MKU104	24060121140009	51.90
20211	MKU106	24060121140009	76.39
20211	MKU107	24060121140009	94.56
20211	MKU108	24060121140009	55.35
20211	MKU109	24060121140009	66.00
20211	MKK201	24060121140009	74.86
20211	MKK202	24060121140009	50.39
20211	MKU101	24060121140010	68.47
20211	MKU102	24060121140010	78.32
20211	MKU103	24060121140010	65.81
20211	MKU104	24060121140010	97.19
20211	MKU106	24060121140010	93.41
20211	MKU107	24060121140010	99.51
20211	MKU108	24060121140010	71.30
20211	MKU109	24060121140010	75.04
20211	MKK201	24060121140010	90.18
20211	MKK202	24060121140010	89.82
20211	MKU101	24060121140011	74.28
20211	MKU102	24060121140011	97.51
20211	MKU103	24060121140011	53.68
20211	MKU104	24060121140011	71.10
20211	MKU106	24060121140011	60.39
20211	MKU107	24060121140011	81.83
20211	MKU108	24060121140011	55.48
20211	MKU109	24060121140011	93.76
20211	MKK201	24060121140011	57.43
20211	MKK202	24060121140011	65.92
20211	MKU101	24060121140012	61.44
20211	MKU102	24060121140012	76.25
20211	MKU103	24060121140012	81.77
20211	MKU104	24060121140012	86.89
20211	MKU106	24060121140012	61.13
20211	MKU107	24060121140012	95.57
20211	MKU108	24060121140012	96.92
20211	MKU109	24060121140012	66.20
20211	MKK201	24060121140012	50.63
20211	MKK202	24060121140012	79.79
20211	MKU101	24060121140013	68.41
20211	MKU102	24060121140013	90.53
20211	MKU103	24060121140013	55.60
20211	MKU104	24060121140013	81.01
20211	MKU106	24060121140013	93.42
20211	MKU107	24060121140013	51.64
20211	MKU108	24060121140013	79.68
20211	MKU109	24060121140013	58.87
20211	MKK201	24060121140013	84.40
20211	MKK202	24060121140013	61.27
20211	MKU101	24060121140014	55.24
20211	MKU102	24060121140014	57.17
20211	MKU103	24060121140014	82.20
20211	MKU104	24060121140014	76.83
20211	MKU106	24060121140014	60.02
20211	MKU107	24060121140014	51.13
20211	MKU108	24060121140014	63.88
20211	MKU109	24060121140014	52.57
20211	MKK201	24060121140014	76.12
20211	MKK202	24060121140014	64.68
20211	MKU101	24060121140015	67.68
20211	MKU102	24060121140015	70.96
20211	MKU103	24060121140015	88.44
20211	MKU104	24060121140015	56.19
20211	MKU106	24060121140015	52.55
20211	MKU107	24060121140015	70.14
20211	MKU108	24060121140015	89.68
20211	MKU109	24060121140015	77.86
20211	MKK201	24060121140015	55.72
20211	MKK202	24060121140015	99.48
20211	MKU101	24060121140016	81.44
20211	MKU102	24060121140016	93.44
20211	MKU103	24060121140016	82.07
20211	MKU104	24060121140016	67.82
20211	MKU106	24060121140016	89.78
20211	MKU107	24060121140016	92.41
20211	MKU108	24060121140016	90.04
20211	MKU109	24060121140016	91.84
20211	MKK201	24060121140016	92.52
20211	MKK202	24060121140016	56.29
20211	MKU101	24060121140017	63.54
20211	MKU102	24060121140017	86.94
20211	MKU103	24060121140017	74.99
20211	MKU104	24060121140017	93.37
20211	MKU106	24060121140017	53.47
20211	MKU107	24060121140017	74.26
20211	MKU108	24060121140017	65.88
20211	MKU109	24060121140017	91.18
20211	MKK201	24060121140017	99.66
20211	MKK202	24060121140017	50.63
20211	MKU101	24060121140018	71.01
20211	MKU102	24060121140018	86.45
20211	MKU103	24060121140018	85.54
20211	MKU104	24060121140018	67.35
20211	MKU106	24060121140018	99.58
20211	MKU107	24060121140018	70.70
20211	MKU108	24060121140018	67.88
20211	MKU109	24060121140018	87.07
20211	MKK201	24060121140018	50.58
20211	MKK202	24060121140018	82.45
20211	MKU101	24060121140019	85.13
20211	MKU102	24060121140019	68.69
20211	MKU103	24060121140019	73.72
20211	MKU104	24060121140019	96.11
20211	MKU106	24060121140019	61.09
20211	MKU107	24060121140019	60.47
20211	MKU108	24060121140019	88.58
20211	MKU109	24060121140019	57.33
20211	MKK201	24060121140019	66.52
20211	MKK202	24060121140019	51.93
20211	MKU101	24060121140020	61.83
20211	MKU102	24060121140020	53.53
20211	MKU103	24060121140020	50.07
20211	MKU104	24060121140020	53.35
20211	MKU106	24060121140020	92.43
20211	MKU107	24060121140020	51.41
20211	MKU108	24060121140020	90.67
20211	MKU109	24060121140020	76.77
20211	MKK201	24060121140020	96.74
20211	MKK202	24060121140020	82.04
20211	MKU101	24060121140021	60.01
20211	MKU102	24060121140021	71.23
20211	MKU103	24060121140021	63.15
20211	MKU104	24060121140021	80.40
20211	MKU106	24060121140021	62.23
20211	MKU107	24060121140021	81.26
20211	MKU108	24060121140021	87.72
20211	MKU109	24060121140021	79.32
20211	MKK201	24060121140021	60.98
20211	MKK202	24060121140021	89.23
20211	MKU101	24060121140022	62.85
20211	MKU102	24060121140022	80.50
20211	MKU103	24060121140022	85.45
20211	MKU104	24060121140022	88.03
20211	MKU106	24060121140022	88.04
20211	MKU107	24060121140022	67.66
20211	MKU108	24060121140022	72.79
20211	MKU109	24060121140022	74.55
20211	MKK201	24060121140022	79.56
20211	MKK202	24060121140022	74.86
20211	MKU101	24060121140023	89.03
20211	MKU102	24060121140023	90.72
20211	MKU103	24060121140023	99.61
20211	MKU104	24060121140023	66.28
20211	MKU106	24060121140023	53.60
20211	MKU107	24060121140023	67.79
20211	MKU108	24060121140023	66.40
20211	MKU109	24060121140023	99.52
20211	MKK201	24060121140023	57.41
20211	MKK202	24060121140023	53.42
20211	MKU101	24060121140024	89.54
20211	MKU102	24060121140024	94.37
20211	MKU103	24060121140024	99.82
20211	MKU104	24060121140024	98.48
20211	MKU106	24060121140024	75.64
20211	MKU107	24060121140024	83.21
20211	MKU108	24060121140024	66.47
20211	MKU109	24060121140024	80.23
20211	MKK201	24060121140024	96.63
20211	MKK202	24060121140024	59.20
20211	MKU101	24060121140025	61.18
20211	MKU102	24060121140025	73.25
20211	MKU103	24060121140025	67.72
20211	MKU104	24060121140025	92.69
20211	MKU106	24060121140025	72.31
20211	MKU107	24060121140025	99.55
20211	MKU108	24060121140025	59.13
20211	MKU109	24060121140025	88.30
20211	MKK201	24060121140025	69.22
20211	MKK202	24060121140025	76.92
20211	MKU101	24060121140026	59.64
20211	MKU102	24060121140026	75.77
20211	MKU103	24060121140026	60.64
20211	MKU104	24060121140026	92.76
20211	MKU106	24060121140026	55.36
20211	MKU107	24060121140026	75.99
20211	MKU108	24060121140026	70.52
20211	MKU109	24060121140026	56.43
20211	MKK201	24060121140026	75.50
20211	MKK202	24060121140026	91.46
20211	MKU101	24060121140027	92.56
20211	MKU102	24060121140027	81.94
20211	MKU103	24060121140027	77.98
20211	MKU104	24060121140027	93.68
20211	MKU106	24060121140027	81.41
20211	MKU107	24060121140027	83.46
20211	MKU108	24060121140027	96.35
20211	MKU109	24060121140027	79.05
20211	MKK201	24060121140027	56.97
20211	MKK202	24060121140027	65.63
20211	MKU101	24060121140028	73.89
20211	MKU102	24060121140028	56.58
20211	MKU103	24060121140028	70.79
20211	MKU104	24060121140028	80.32
20211	MKU106	24060121140028	51.85
20211	MKU107	24060121140028	55.48
20211	MKU108	24060121140028	90.51
20211	MKU109	24060121140028	97.48
20211	MKK201	24060121140028	61.85
20211	MKK202	24060121140028	69.57
20211	MKU101	24060121140029	75.03
20211	MKU102	24060121140029	79.75
20211	MKU103	24060121140029	90.24
20211	MKU104	24060121140029	63.17
20211	MKU106	24060121140029	78.93
20211	MKU107	24060121140029	60.27
20211	MKU108	24060121140029	70.73
20211	MKU109	24060121140029	66.33
20211	MKK201	24060121140029	91.46
20211	MKK202	24060121140029	69.54
20211	MKU101	24060121140030	52.96
20211	MKU102	24060121140030	65.77
20211	MKU103	24060121140030	91.36
20211	MKU104	24060121140030	58.84
20211	MKU106	24060121140030	97.17
20211	MKU107	24060121140030	78.84
20211	MKU108	24060121140030	53.11
20211	MKU109	24060121140030	85.24
20211	MKK201	24060121140030	92.40
20211	MKK202	24060121140030	70.54
20211	MKU101	24060121140031	76.82
20211	MKU102	24060121140031	50.71
20211	MKU103	24060121140031	84.10
20211	MKU104	24060121140031	60.35
20211	MKU106	24060121140031	78.36
20211	MKU107	24060121140031	63.26
20211	MKU108	24060121140031	55.06
20211	MKU109	24060121140031	62.11
20211	MKK201	24060121140031	62.00
20211	MKK202	24060121140031	86.01
20211	MKU101	24060121140032	69.16
20211	MKU102	24060121140032	53.05
20211	MKU103	24060121140032	77.84
20211	MKU104	24060121140032	61.66
20211	MKU106	24060121140032	73.72
20211	MKU107	24060121140032	74.59
20211	MKU108	24060121140032	77.65
20211	MKU109	24060121140032	95.66
20211	MKK201	24060121140032	64.63
20211	MKK202	24060121140032	58.63
20211	MKU101	24060121140033	79.05
20211	MKU102	24060121140033	81.66
20211	MKU103	24060121140033	81.14
20211	MKU104	24060121140033	88.36
20211	MKU106	24060121140033	85.42
20211	MKU107	24060121140033	56.56
20211	MKU108	24060121140033	74.57
20211	MKU109	24060121140033	76.77
20211	MKK201	24060121140033	67.82
20211	MKK202	24060121140033	86.17
20211	MKU101	24060121140034	55.69
20211	MKU102	24060121140034	56.18
20211	MKU103	24060121140034	85.87
20211	MKU104	24060121140034	52.96
20211	MKU106	24060121140034	67.48
20211	MKU107	24060121140034	62.84
20211	MKU108	24060121140034	67.26
20211	MKU109	24060121140034	64.00
20211	MKK201	24060121140034	54.21
20211	MKK202	24060121140034	69.00
20211	MKU101	24060121140035	95.48
20211	MKU102	24060121140035	55.79
20211	MKU103	24060121140035	97.92
20211	MKU104	24060121140035	65.13
20211	MKU106	24060121140035	84.34
20211	MKU107	24060121140035	88.19
20211	MKU108	24060121140035	64.35
20211	MKU109	24060121140035	66.58
20211	MKK201	24060121140035	96.61
20211	MKK202	24060121140035	71.16
20211	MKU101	24060121140036	51.57
20211	MKU102	24060121140036	75.66
20211	MKU103	24060121140036	74.28
20211	MKU104	24060121140036	90.21
20211	MKU106	24060121140036	96.96
20211	MKU107	24060121140036	89.87
20211	MKU108	24060121140036	96.91
20211	MKU109	24060121140036	55.10
20211	MKK201	24060121140036	74.44
20211	MKK202	24060121140036	65.00
20211	MKU101	24060121140037	71.35
20211	MKU102	24060121140037	53.90
20211	MKU103	24060121140037	58.42
20211	MKU104	24060121140037	88.34
20211	MKU106	24060121140037	68.44
20211	MKU107	24060121140037	68.80
20211	MKU108	24060121140037	53.76
20211	MKU109	24060121140037	99.61
20211	MKK201	24060121140037	93.94
20211	MKK202	24060121140037	74.61
20211	MKU101	24060121140038	75.98
20211	MKU102	24060121140038	93.74
20211	MKU103	24060121140038	55.61
20211	MKU104	24060121140038	69.68
20211	MKU106	24060121140038	52.25
20211	MKU107	24060121140038	53.32
20211	MKU108	24060121140038	84.75
20211	MKU109	24060121140038	68.40
20211	MKK201	24060121140038	87.74
20211	MKK202	24060121140038	72.74
20211	MKU101	24060121140039	60.03
20211	MKU102	24060121140039	92.74
20211	MKU103	24060121140039	76.18
20211	MKU104	24060121140039	88.64
20211	MKU106	24060121140039	88.17
20211	MKU107	24060121140039	64.64
20211	MKU108	24060121140039	74.41
20211	MKU109	24060121140039	92.87
20211	MKK201	24060121140039	57.88
20211	MKK202	24060121140039	73.55
20211	MKU101	24060121140040	70.26
20211	MKU102	24060121140040	50.29
20211	MKU103	24060121140040	86.99
20211	MKU104	24060121140040	96.12
20211	MKU106	24060121140040	57.89
20211	MKU107	24060121140040	72.43
20211	MKU108	24060121140040	92.47
20211	MKU109	24060121140040	52.31
20211	MKK201	24060121140040	78.37
20211	MKK202	24060121140040	83.73
20211	MKU101	24060121140041	82.88
20211	MKU102	24060121140041	62.50
20211	MKU103	24060121140041	65.60
20211	MKU104	24060121140041	68.90
20211	MKU106	24060121140041	83.71
20211	MKU107	24060121140041	60.95
20211	MKU108	24060121140041	88.79
20211	MKU109	24060121140041	94.96
20211	MKK201	24060121140041	88.22
20211	MKK202	24060121140041	63.68
20211	MKU101	24060121140042	58.69
20211	MKU102	24060121140042	68.17
20211	MKU103	24060121140042	82.19
20211	MKU104	24060121140042	88.67
20211	MKU106	24060121140042	56.46
20211	MKU107	24060121140042	91.20
20211	MKU108	24060121140042	98.89
20211	MKU109	24060121140042	61.36
20211	MKK201	24060121140042	90.75
20211	MKK202	24060121140042	66.64
20211	MKU101	24060121140043	80.03
20211	MKU102	24060121140043	75.74
20211	MKU103	24060121140043	88.08
20211	MKU104	24060121140043	69.59
20211	MKU106	24060121140043	93.08
20211	MKU107	24060121140043	78.63
20211	MKU108	24060121140043	70.18
20211	MKU109	24060121140043	88.24
20211	MKK201	24060121140043	67.38
20211	MKK202	24060121140043	68.05
20211	MKU101	24060121140044	84.85
20211	MKU102	24060121140044	82.40
20211	MKU103	24060121140044	75.77
20211	MKU104	24060121140044	66.05
20211	MKU106	24060121140044	66.81
20211	MKU107	24060121140044	70.16
20211	MKU108	24060121140044	67.05
20211	MKU109	24060121140044	88.97
20211	MKK201	24060121140044	59.08
20211	MKK202	24060121140044	66.19
20211	MKU101	24060121140045	54.42
20211	MKU102	24060121140045	86.46
20211	MKU103	24060121140045	57.98
20211	MKU104	24060121140045	73.42
20211	MKU106	24060121140045	93.65
20211	MKU107	24060121140045	76.15
20211	MKU108	24060121140045	86.08
20211	MKU109	24060121140045	73.56
20211	MKK201	24060121140045	63.90
20211	MKK202	24060121140045	82.15
20211	MKU101	24060121140046	62.25
20211	MKU102	24060121140046	51.54
20211	MKU103	24060121140046	92.60
20211	MKU104	24060121140046	58.86
20211	MKU106	24060121140046	81.00
20211	MKU107	24060121140046	59.43
20211	MKU108	24060121140046	70.16
20211	MKU109	24060121140046	83.33
20211	MKK201	24060121140046	88.56
20211	MKK202	24060121140046	60.60
20211	MKU101	24060121140047	68.59
20211	MKU102	24060121140047	57.20
20211	MKU103	24060121140047	81.85
20211	MKU104	24060121140047	63.79
20211	MKU106	24060121140047	65.49
20211	MKU107	24060121140047	62.23
20211	MKU108	24060121140047	63.14
20211	MKU109	24060121140047	87.02
20211	MKK201	24060121140047	89.65
20211	MKK202	24060121140047	52.44
20211	MKU101	24060121140048	63.64
20211	MKU102	24060121140048	74.09
20211	MKU103	24060121140048	73.76
20211	MKU104	24060121140048	88.99
20211	MKU106	24060121140048	71.74
20211	MKU107	24060121140048	61.95
20211	MKU108	24060121140048	86.37
20211	MKU109	24060121140048	57.32
20211	MKK201	24060121140048	92.61
20211	MKK202	24060121140048	58.57
20211	MKU101	24060121140049	99.40
20211	MKU102	24060121140049	59.00
20211	MKU103	24060121140049	58.73
20211	MKU104	24060121140049	92.72
20211	MKU106	24060121140049	74.97
20211	MKU107	24060121140049	84.57
20211	MKU108	24060121140049	63.16
20211	MKU109	24060121140049	63.90
20211	MKK201	24060121140049	81.85
20211	MKK202	24060121140049	88.14
20211	MKU101	24060121140050	83.46
20211	MKU102	24060121140050	96.54
20211	MKU103	24060121140050	76.59
20211	MKU104	24060121140050	50.73
20211	MKU106	24060121140050	88.29
20211	MKU107	24060121140050	72.69
20211	MKU108	24060121140050	52.29
20211	MKU109	24060121140050	52.87
20211	MKK201	24060121140050	52.24
20211	MKK202	24060121140050	55.02
20221	MKU101	24060122140001	61.33
20221	MKU102	24060122140001	70.67
20221	MKU103	24060122140001	60.96
20221	MKU104	24060122140001	73.51
20221	MKU106	24060122140001	67.73
20221	MKU107	24060122140001	90.04
20221	MKU108	24060122140001	54.99
20221	MKU109	24060122140001	99.78
20221	MKK201	24060122140001	97.72
20221	MKK202	24060122140001	61.44
20221	MKU101	24060122140002	79.19
20221	MKU102	24060122140002	78.84
20221	MKU103	24060122140002	90.41
20221	MKU104	24060122140002	57.40
20221	MKU106	24060122140002	83.92
20221	MKU107	24060122140002	65.80
20221	MKU108	24060122140002	77.43
20221	MKU109	24060122140002	73.49
20221	MKK201	24060122140002	86.74
20221	MKK202	24060122140002	70.18
20221	MKU101	24060122140003	89.63
20221	MKU102	24060122140003	73.54
20221	MKU103	24060122140003	88.88
20221	MKU104	24060122140003	89.89
20221	MKU106	24060122140003	80.47
20221	MKU107	24060122140003	84.31
20221	MKU108	24060122140003	56.87
20221	MKU109	24060122140003	58.68
20221	MKK201	24060122140003	80.58
20221	MKK202	24060122140003	92.47
20221	MKU101	24060122140004	99.04
20221	MKU102	24060122140004	64.66
20221	MKU103	24060122140004	84.70
20221	MKU104	24060122140004	62.22
20221	MKU106	24060122140004	75.80
20221	MKU107	24060122140004	55.89
20221	MKU108	24060122140004	79.92
20221	MKU109	24060122140004	60.43
20221	MKK201	24060122140004	80.66
20221	MKK202	24060122140004	89.80
20221	MKU101	24060122140005	95.68
20221	MKU102	24060122140005	56.25
20221	MKU103	24060122140005	73.46
20221	MKU104	24060122140005	71.29
20221	MKU106	24060122140005	71.40
20221	MKU107	24060122140005	57.99
20221	MKU108	24060122140005	91.37
20221	MKU109	24060122140005	78.82
20221	MKK201	24060122140005	51.39
20221	MKK202	24060122140005	66.45
20221	MKU101	24060122140006	67.61
20221	MKU102	24060122140006	77.35
20221	MKU103	24060122140006	57.92
20221	MKU104	24060122140006	85.38
20221	MKU106	24060122140006	65.76
20221	MKU107	24060122140006	71.26
20221	MKU108	24060122140006	60.81
20221	MKU109	24060122140006	66.10
20221	MKK201	24060122140006	63.43
20221	MKK202	24060122140006	65.88
20221	MKU101	24060122140007	70.42
20221	MKU102	24060122140007	52.60
20221	MKU103	24060122140007	77.62
20221	MKU104	24060122140007	54.53
20221	MKU106	24060122140007	87.10
20221	MKU107	24060122140007	60.03
20221	MKU108	24060122140007	67.76
20221	MKU109	24060122140007	63.81
20221	MKK201	24060122140007	63.70
20221	MKK202	24060122140007	86.52
20221	MKU101	24060122140008	59.73
20221	MKU102	24060122140008	88.59
20221	MKU103	24060122140008	73.32
20221	MKU104	24060122140008	66.23
20221	MKU106	24060122140008	82.11
20221	MKU107	24060122140008	51.48
20221	MKU108	24060122140008	82.73
20221	MKU109	24060122140008	96.90
20221	MKK201	24060122140008	73.82
20221	MKK202	24060122140008	97.63
20221	MKU101	24060122140009	51.83
20221	MKU102	24060122140009	82.31
20221	MKU103	24060122140009	74.51
20221	MKU104	24060122140009	79.79
20221	MKU106	24060122140009	59.66
20221	MKU107	24060122140009	63.62
20221	MKU108	24060122140009	88.30
20221	MKU109	24060122140009	79.86
20221	MKK201	24060122140009	58.24
20221	MKK202	24060122140009	60.83
20221	MKU101	24060122140010	52.31
20221	MKU102	24060122140010	57.11
20221	MKU103	24060122140010	62.69
20221	MKU104	24060122140010	55.26
20221	MKU106	24060122140010	87.32
20221	MKU107	24060122140010	82.67
20221	MKU108	24060122140010	55.63
20221	MKU109	24060122140010	67.83
20221	MKK201	24060122140010	54.80
20221	MKK202	24060122140010	57.74
20221	MKU101	24060122140011	68.62
20221	MKU102	24060122140011	98.90
20221	MKU103	24060122140011	84.40
20221	MKU104	24060122140011	91.66
20221	MKU106	24060122140011	51.70
20221	MKU107	24060122140011	88.00
20221	MKU108	24060122140011	68.61
20221	MKU109	24060122140011	93.84
20221	MKK201	24060122140011	64.17
20221	MKK202	24060122140011	63.58
20221	MKU101	24060122140012	51.62
20221	MKU102	24060122140012	72.17
20221	MKU103	24060122140012	87.93
20221	MKU104	24060122140012	56.57
20221	MKU106	24060122140012	53.54
20221	MKU107	24060122140012	55.99
20221	MKU108	24060122140012	94.47
20221	MKU109	24060122140012	57.60
20221	MKK201	24060122140012	69.38
20221	MKK202	24060122140012	57.66
20221	MKU101	24060122140013	74.50
20221	MKU102	24060122140013	76.59
20221	MKU103	24060122140013	73.00
20221	MKU104	24060122140013	66.91
20221	MKU106	24060122140013	74.14
20221	MKU107	24060122140013	52.02
20221	MKU108	24060122140013	95.41
20221	MKU109	24060122140013	67.01
20221	MKK201	24060122140013	69.78
20221	MKK202	24060122140013	61.20
20221	MKU101	24060122140014	89.57
20221	MKU102	24060122140014	82.83
20221	MKU103	24060122140014	87.90
20221	MKU104	24060122140014	57.86
20221	MKU106	24060122140014	80.41
20221	MKU107	24060122140014	51.58
20221	MKU108	24060122140014	93.39
20221	MKU109	24060122140014	71.39
20221	MKK201	24060122140014	63.17
20221	MKK202	24060122140014	87.98
20221	MKU101	24060122140015	88.29
20221	MKU102	24060122140015	50.82
20221	MKU103	24060122140015	51.95
20221	MKU104	24060122140015	72.46
20221	MKU106	24060122140015	88.29
20221	MKU107	24060122140015	91.52
20221	MKU108	24060122140015	85.01
20221	MKU109	24060122140015	93.64
20221	MKK201	24060122140015	54.99
20221	MKK202	24060122140015	88.66
20221	MKU101	24060122140016	85.74
20221	MKU102	24060122140016	80.42
20221	MKU103	24060122140016	95.95
20221	MKU104	24060122140016	94.09
20221	MKU106	24060122140016	73.34
20221	MKU107	24060122140016	94.64
20221	MKU108	24060122140016	95.73
20221	MKU109	24060122140016	70.44
20221	MKK201	24060122140016	62.59
20221	MKK202	24060122140016	50.40
20221	MKU101	24060122140017	82.04
20221	MKU102	24060122140017	59.53
20221	MKU103	24060122140017	65.81
20221	MKU104	24060122140017	87.43
20221	MKU106	24060122140017	60.82
20221	MKU107	24060122140017	89.25
20221	MKU108	24060122140017	95.33
20221	MKU109	24060122140017	56.18
20221	MKK201	24060122140017	82.92
20221	MKK202	24060122140017	97.43
20221	MKU101	24060122140018	72.04
20221	MKU102	24060122140018	96.32
20221	MKU103	24060122140018	75.71
20221	MKU104	24060122140018	53.46
20221	MKU106	24060122140018	83.95
20221	MKU107	24060122140018	86.31
20221	MKU108	24060122140018	88.31
20221	MKU109	24060122140018	75.70
20221	MKK201	24060122140018	50.64
20221	MKK202	24060122140018	51.77
20221	MKU101	24060122140019	52.96
20221	MKU102	24060122140019	69.25
20221	MKU103	24060122140019	51.91
20221	MKU104	24060122140019	99.68
20221	MKU106	24060122140019	85.18
20221	MKU107	24060122140019	71.19
20221	MKU108	24060122140019	89.87
20221	MKU109	24060122140019	99.21
20221	MKK201	24060122140019	95.94
20221	MKK202	24060122140019	54.75
20221	MKU101	24060122140020	83.60
20221	MKU102	24060122140020	91.96
20221	MKU103	24060122140020	89.59
20221	MKU104	24060122140020	66.72
20221	MKU106	24060122140020	86.94
20221	MKU107	24060122140020	56.88
20221	MKU108	24060122140020	97.28
20221	MKU109	24060122140020	66.63
20221	MKK201	24060122140020	83.21
20221	MKK202	24060122140020	86.25
20221	MKU101	24060122140021	79.54
20221	MKU102	24060122140021	67.33
20221	MKU103	24060122140021	63.90
20221	MKU104	24060122140021	79.20
20221	MKU106	24060122140021	67.24
20221	MKU107	24060122140021	68.89
20221	MKU108	24060122140021	63.40
20221	MKU109	24060122140021	93.51
20221	MKK201	24060122140021	68.77
20221	MKK202	24060122140021	93.90
20221	MKU101	24060122140022	66.76
20221	MKU102	24060122140022	88.57
20221	MKU103	24060122140022	63.69
20221	MKU104	24060122140022	89.94
20221	MKU106	24060122140022	79.57
20221	MKU107	24060122140022	99.68
20221	MKU108	24060122140022	87.79
20221	MKU109	24060122140022	72.38
20221	MKK201	24060122140022	76.93
20221	MKK202	24060122140022	64.84
20221	MKU101	24060122140023	80.40
20221	MKU102	24060122140023	76.08
20221	MKU103	24060122140023	79.33
20221	MKU104	24060122140023	91.28
20221	MKU106	24060122140023	62.88
20221	MKU107	24060122140023	70.55
20221	MKU108	24060122140023	62.31
20221	MKU109	24060122140023	62.80
20221	MKK201	24060122140023	73.81
20221	MKK202	24060122140023	70.24
20221	MKU101	24060122140024	55.17
20221	MKU102	24060122140024	91.71
20221	MKU103	24060122140024	91.47
20221	MKU104	24060122140024	79.42
20221	MKU106	24060122140024	96.93
20221	MKU107	24060122140024	76.27
20221	MKU108	24060122140024	65.93
20221	MKU109	24060122140024	58.36
20221	MKK201	24060122140024	63.40
20221	MKK202	24060122140024	50.71
20221	MKU101	24060122140025	60.02
20221	MKU102	24060122140025	63.53
20221	MKU103	24060122140025	75.61
20221	MKU104	24060122140025	95.12
20221	MKU106	24060122140025	95.68
20221	MKU107	24060122140025	72.47
20221	MKU108	24060122140025	81.90
20221	MKU109	24060122140025	52.50
20221	MKK201	24060122140025	78.95
20221	MKK202	24060122140025	53.58
20221	MKU101	24060122140026	82.42
20221	MKU102	24060122140026	98.51
20221	MKU103	24060122140026	73.60
20221	MKU104	24060122140026	58.63
20221	MKU106	24060122140026	63.85
20221	MKU107	24060122140026	99.88
20221	MKU108	24060122140026	82.11
20221	MKU109	24060122140026	50.72
20221	MKK201	24060122140026	60.05
20221	MKK202	24060122140026	88.91
20221	MKU101	24060122140027	99.17
20221	MKU102	24060122140027	98.64
20221	MKU103	24060122140027	97.07
20221	MKU104	24060122140027	95.87
20221	MKU106	24060122140027	85.27
20221	MKU107	24060122140027	62.22
20221	MKU108	24060122140027	84.36
20221	MKU109	24060122140027	92.17
20221	MKK201	24060122140027	59.14
20221	MKK202	24060122140027	89.55
20221	MKU101	24060122140028	93.62
20221	MKU102	24060122140028	57.26
20221	MKU103	24060122140028	61.54
20221	MKU104	24060122140028	67.26
20221	MKU106	24060122140028	62.16
20221	MKU107	24060122140028	75.18
20221	MKU108	24060122140028	95.01
20221	MKU109	24060122140028	88.50
20221	MKK201	24060122140028	74.93
20221	MKK202	24060122140028	50.79
20221	MKU101	24060122140029	77.73
20221	MKU102	24060122140029	63.61
20221	MKU103	24060122140029	99.25
20221	MKU104	24060122140029	58.99
20221	MKU106	24060122140029	50.80
20221	MKU107	24060122140029	65.33
20221	MKU108	24060122140029	50.71
20221	MKU109	24060122140029	94.79
20221	MKK201	24060122140029	67.89
20221	MKK202	24060122140029	50.31
20221	MKU101	24060122140030	58.72
20221	MKU102	24060122140030	65.55
20221	MKU103	24060122140030	57.24
20221	MKU104	24060122140030	77.03
20221	MKU106	24060122140030	92.77
20221	MKU107	24060122140030	78.64
20221	MKU108	24060122140030	78.88
20221	MKU109	24060122140030	75.78
20221	MKK201	24060122140030	96.55
20221	MKK202	24060122140030	99.33
20221	MKU101	24060122140031	59.65
20221	MKU102	24060122140031	96.38
20221	MKU103	24060122140031	96.68
20221	MKU104	24060122140031	63.23
20221	MKU106	24060122140031	99.93
20221	MKU107	24060122140031	63.93
20221	MKU108	24060122140031	66.48
20221	MKU109	24060122140031	61.07
20221	MKK201	24060122140031	89.06
20221	MKK202	24060122140031	90.25
20221	MKU101	24060122140032	82.72
20221	MKU102	24060122140032	79.48
20221	MKU103	24060122140032	73.76
20221	MKU104	24060122140032	50.66
20221	MKU106	24060122140032	67.01
20221	MKU107	24060122140032	60.97
20221	MKU108	24060122140032	83.28
20221	MKU109	24060122140032	71.13
20221	MKK201	24060122140032	89.47
20221	MKK202	24060122140032	76.51
20221	MKU101	24060122140033	84.13
20221	MKU102	24060122140033	90.57
20221	MKU103	24060122140033	73.09
20221	MKU104	24060122140033	64.88
20221	MKU106	24060122140033	85.61
20221	MKU107	24060122140033	98.85
20221	MKU108	24060122140033	77.09
20221	MKU109	24060122140033	62.34
20221	MKK201	24060122140033	53.96
20221	MKK202	24060122140033	81.04
20221	MKU101	24060122140034	63.65
20221	MKU102	24060122140034	71.52
20221	MKU103	24060122140034	96.80
20221	MKU104	24060122140034	92.98
20221	MKU106	24060122140034	90.05
20221	MKU107	24060122140034	90.15
20221	MKU108	24060122140034	99.31
20221	MKU109	24060122140034	82.02
20221	MKK201	24060122140034	68.66
20221	MKK202	24060122140034	84.92
20221	MKU101	24060122140035	73.02
20221	MKU102	24060122140035	77.28
20221	MKU103	24060122140035	94.14
20221	MKU104	24060122140035	85.26
20221	MKU106	24060122140035	64.50
20221	MKU107	24060122140035	65.06
20221	MKU108	24060122140035	59.59
20221	MKU109	24060122140035	54.68
20221	MKK201	24060122140035	93.03
20221	MKK202	24060122140035	84.06
20221	MKU101	24060122140036	59.26
20221	MKU102	24060122140036	78.85
20221	MKU103	24060122140036	59.45
20221	MKU104	24060122140036	62.37
20221	MKU106	24060122140036	91.09
20221	MKU107	24060122140036	82.08
20221	MKU108	24060122140036	71.66
20221	MKU109	24060122140036	84.45
20221	MKK201	24060122140036	65.51
20221	MKK202	24060122140036	69.00
20221	MKU101	24060122140037	75.50
20221	MKU102	24060122140037	84.87
20221	MKU103	24060122140037	74.91
20221	MKU104	24060122140037	58.41
20221	MKU106	24060122140037	64.28
20221	MKU107	24060122140037	72.03
20221	MKU108	24060122140037	86.03
20221	MKU109	24060122140037	60.42
20221	MKK201	24060122140037	92.85
20221	MKK202	24060122140037	84.79
20221	MKU101	24060122140038	88.93
20221	MKU102	24060122140038	94.27
20221	MKU103	24060122140038	52.76
20221	MKU104	24060122140038	56.71
20221	MKU106	24060122140038	92.84
20221	MKU107	24060122140038	62.40
20221	MKU108	24060122140038	78.70
20221	MKU109	24060122140038	80.77
20221	MKK201	24060122140038	94.17
20221	MKK202	24060122140038	89.74
20221	MKU101	24060122140039	79.87
20221	MKU102	24060122140039	77.11
20221	MKU103	24060122140039	82.25
20221	MKU104	24060122140039	58.01
20221	MKU106	24060122140039	81.70
20221	MKU107	24060122140039	80.75
20221	MKU108	24060122140039	51.39
20221	MKU109	24060122140039	93.64
20221	MKK201	24060122140039	80.26
20221	MKK202	24060122140039	53.05
20221	MKU101	24060122140040	92.37
20221	MKU102	24060122140040	79.17
20221	MKU103	24060122140040	62.49
20221	MKU104	24060122140040	73.88
20221	MKU106	24060122140040	50.68
20221	MKU107	24060122140040	78.47
20221	MKU108	24060122140040	72.92
20221	MKU109	24060122140040	86.19
20221	MKK201	24060122140040	54.97
20221	MKK202	24060122140040	97.26
20221	MKU101	24060122140041	64.20
20221	MKU102	24060122140041	97.29
20221	MKU103	24060122140041	92.20
20221	MKU104	24060122140041	90.16
20221	MKU106	24060122140041	52.89
20221	MKU107	24060122140041	74.43
20221	MKU108	24060122140041	68.80
20221	MKU109	24060122140041	64.03
20221	MKK201	24060122140041	81.98
20221	MKK202	24060122140041	64.18
20221	MKU101	24060122140042	57.29
20221	MKU102	24060122140042	68.66
20221	MKU103	24060122140042	78.16
20221	MKU104	24060122140042	61.42
20221	MKU106	24060122140042	63.66
20221	MKU107	24060122140042	72.91
20221	MKU108	24060122140042	99.86
20221	MKU109	24060122140042	65.66
20221	MKK201	24060122140042	63.83
20221	MKK202	24060122140042	76.33
20221	MKU101	24060122140043	50.52
20221	MKU102	24060122140043	97.21
20221	MKU103	24060122140043	90.15
20221	MKU104	24060122140043	66.97
20221	MKU106	24060122140043	51.82
20221	MKU107	24060122140043	63.22
20221	MKU108	24060122140043	84.30
20221	MKU109	24060122140043	61.85
20221	MKK201	24060122140043	56.65
20221	MKK202	24060122140043	75.18
20221	MKU101	24060122140044	91.99
20221	MKU102	24060122140044	83.90
20221	MKU103	24060122140044	90.10
20221	MKU104	24060122140044	77.24
20221	MKU106	24060122140044	67.06
20221	MKU107	24060122140044	64.03
20221	MKU108	24060122140044	69.40
20221	MKU109	24060122140044	83.28
20221	MKK201	24060122140044	98.50
20221	MKK202	24060122140044	92.88
20221	MKU101	24060122140045	50.83
20221	MKU102	24060122140045	67.97
20221	MKU103	24060122140045	63.80
20221	MKU104	24060122140045	72.69
20221	MKU106	24060122140045	87.18
20221	MKU107	24060122140045	75.52
20221	MKU108	24060122140045	50.42
20221	MKU109	24060122140045	73.62
20221	MKK201	24060122140045	83.01
20221	MKK202	24060122140045	93.94
20221	MKU101	24060122140046	95.34
20221	MKU102	24060122140046	53.87
20221	MKU103	24060122140046	50.26
20221	MKU104	24060122140046	52.84
20221	MKU106	24060122140046	94.29
20221	MKU107	24060122140046	91.58
20221	MKU108	24060122140046	90.36
20221	MKU109	24060122140046	58.69
20221	MKK201	24060122140046	52.68
20221	MKK202	24060122140046	95.93
20221	MKU101	24060122140047	60.67
20221	MKU102	24060122140047	65.55
20221	MKU103	24060122140047	58.91
20221	MKU104	24060122140047	92.07
20221	MKU106	24060122140047	87.78
20221	MKU107	24060122140047	86.96
20221	MKU108	24060122140047	76.11
20221	MKU109	24060122140047	69.63
20221	MKK201	24060122140047	69.30
20221	MKK202	24060122140047	54.87
20221	MKU101	24060122140048	51.55
20221	MKU102	24060122140048	52.41
20221	MKU103	24060122140048	56.30
20221	MKU104	24060122140048	97.56
20221	MKU106	24060122140048	79.58
20221	MKU107	24060122140048	69.92
20221	MKU108	24060122140048	73.12
20221	MKU109	24060122140048	95.38
20221	MKK201	24060122140048	88.44
20221	MKK202	24060122140048	95.86
20221	MKU101	24060122140049	58.56
20221	MKU102	24060122140049	50.26
20221	MKU103	24060122140049	99.94
20221	MKU104	24060122140049	79.91
20221	MKU106	24060122140049	99.98
20221	MKU107	24060122140049	53.39
20221	MKU108	24060122140049	69.69
20221	MKU109	24060122140049	59.17
20221	MKK201	24060122140049	92.82
20221	MKK202	24060122140049	87.16
20221	MKU101	24060122140050	73.62
20221	MKU102	24060122140050	77.97
20221	MKU103	24060122140050	73.11
20221	MKU104	24060122140050	61.70
20221	MKU106	24060122140050	95.50
20221	MKU107	24060122140050	81.12
20221	MKU108	24060122140050	50.78
20221	MKU109	24060122140050	80.71
20221	MKK201	24060122140050	93.58
20221	MKK202	24060122140050	87.69
20231	MKU101	24060123140001	55.27
20231	MKU102	24060123140001	97.50
20231	MKU103	24060123140001	73.56
20231	MKU104	24060123140001	64.27
20231	MKU106	24060123140001	50.48
20231	MKU107	24060123140001	80.01
20231	MKU108	24060123140001	53.95
20231	MKU109	24060123140001	97.00
20231	MKK201	24060123140001	87.01
20231	MKK202	24060123140001	56.94
20231	MKU101	24060123140002	65.71
20231	MKU102	24060123140002	98.88
20231	MKU103	24060123140002	91.04
20231	MKU104	24060123140002	78.29
20231	MKU106	24060123140002	73.44
20231	MKU107	24060123140002	97.06
20231	MKU108	24060123140002	99.61
20231	MKU109	24060123140002	91.65
20231	MKK201	24060123140002	76.58
20231	MKK202	24060123140002	99.93
20231	MKU101	24060123140003	56.36
20231	MKU102	24060123140003	82.72
20231	MKU103	24060123140003	53.70
20231	MKU104	24060123140003	68.01
20231	MKU106	24060123140003	67.27
20231	MKU107	24060123140003	81.10
20231	MKU108	24060123140003	86.87
20231	MKU109	24060123140003	69.02
20231	MKK201	24060123140003	70.37
20231	MKK202	24060123140003	73.88
20231	MKU101	24060123140004	58.80
20231	MKU102	24060123140004	93.26
20231	MKU103	24060123140004	78.34
20231	MKU104	24060123140004	97.45
20231	MKU106	24060123140004	68.57
20231	MKU107	24060123140004	90.05
20231	MKU108	24060123140004	82.55
20231	MKU109	24060123140004	94.23
20231	MKK201	24060123140004	72.41
20231	MKK202	24060123140004	71.40
20231	MKU101	24060123140005	99.67
20231	MKU102	24060123140005	71.07
20231	MKU103	24060123140005	96.90
20231	MKU104	24060123140005	99.01
20231	MKU106	24060123140005	61.30
20231	MKU107	24060123140005	70.46
20231	MKU108	24060123140005	61.88
20231	MKU109	24060123140005	68.96
20231	MKK201	24060123140005	78.07
20231	MKK202	24060123140005	74.75
20231	MKU101	24060123140006	95.08
20231	MKU102	24060123140006	75.74
20231	MKU103	24060123140006	76.49
20231	MKU104	24060123140006	60.52
20231	MKU106	24060123140006	66.85
20231	MKU107	24060123140006	74.48
20231	MKU108	24060123140006	96.54
20231	MKU109	24060123140006	57.59
20231	MKK201	24060123140006	73.65
20231	MKK202	24060123140006	50.52
20231	MKU101	24060123140007	80.03
20231	MKU102	24060123140007	80.49
20231	MKU103	24060123140007	57.69
20231	MKU104	24060123140007	96.38
20231	MKU106	24060123140007	73.94
20231	MKU107	24060123140007	94.00
20231	MKU108	24060123140007	73.76
20231	MKU109	24060123140007	79.46
20231	MKK201	24060123140007	78.22
20231	MKK202	24060123140007	83.99
20231	MKU101	24060123140008	81.32
20231	MKU102	24060123140008	87.12
20231	MKU103	24060123140008	55.10
20231	MKU104	24060123140008	81.60
20231	MKU106	24060123140008	71.76
20231	MKU107	24060123140008	73.19
20231	MKU108	24060123140008	86.56
20231	MKU109	24060123140008	69.94
20231	MKK201	24060123140008	91.44
20231	MKK202	24060123140008	65.96
20231	MKU101	24060123140009	83.97
20231	MKU102	24060123140009	74.41
20231	MKU103	24060123140009	91.49
20231	MKU104	24060123140009	85.91
20231	MKU106	24060123140009	95.13
20231	MKU107	24060123140009	94.56
20231	MKU108	24060123140009	84.94
20231	MKU109	24060123140009	68.65
20231	MKK201	24060123140009	89.16
20231	MKK202	24060123140009	94.32
20231	MKU101	24060123140010	53.39
20231	MKU102	24060123140010	65.96
20231	MKU103	24060123140010	80.08
20231	MKU104	24060123140010	63.14
20231	MKU106	24060123140010	71.88
20231	MKU107	24060123140010	64.18
20231	MKU108	24060123140010	56.37
20231	MKU109	24060123140010	83.39
20231	MKK201	24060123140010	64.56
20231	MKK202	24060123140010	91.20
20231	MKU101	24060123140011	66.05
20231	MKU102	24060123140011	74.92
20231	MKU103	24060123140011	78.03
20231	MKU104	24060123140011	50.32
20231	MKU106	24060123140011	93.74
20231	MKU107	24060123140011	97.77
20231	MKU108	24060123140011	88.82
20231	MKU109	24060123140011	60.49
20231	MKK201	24060123140011	87.49
20231	MKK202	24060123140011	53.97
20231	MKU101	24060123140012	84.31
20231	MKU102	24060123140012	84.76
20231	MKU103	24060123140012	73.21
20231	MKU104	24060123140012	62.61
20231	MKU106	24060123140012	94.62
20231	MKU107	24060123140012	92.25
20231	MKU108	24060123140012	88.51
20231	MKU109	24060123140012	80.50
20231	MKK201	24060123140012	91.46
20231	MKK202	24060123140012	50.38
20231	MKU101	24060123140013	81.35
20231	MKU102	24060123140013	97.81
20231	MKU103	24060123140013	75.69
20231	MKU104	24060123140013	93.55
20231	MKU106	24060123140013	61.35
20231	MKU107	24060123140013	72.35
20231	MKU108	24060123140013	82.33
20231	MKU109	24060123140013	84.38
20231	MKK201	24060123140013	69.89
20231	MKK202	24060123140013	76.45
20231	MKU101	24060123140014	92.11
20231	MKU102	24060123140014	98.34
20231	MKU103	24060123140014	87.98
20231	MKU104	24060123140014	61.41
20231	MKU106	24060123140014	81.06
20231	MKU107	24060123140014	94.58
20231	MKU108	24060123140014	82.66
20231	MKU109	24060123140014	86.28
20231	MKK201	24060123140014	87.02
20231	MKK202	24060123140014	94.27
20231	MKU101	24060123140015	79.08
20231	MKU102	24060123140015	67.21
20231	MKU103	24060123140015	87.88
20231	MKU104	24060123140015	99.91
20231	MKU106	24060123140015	83.65
20231	MKU107	24060123140015	58.23
20231	MKU108	24060123140015	73.02
20231	MKU109	24060123140015	95.05
20231	MKK201	24060123140015	55.73
20231	MKK202	24060123140015	94.40
20231	MKU101	24060123140016	58.14
20231	MKU102	24060123140016	67.43
20231	MKU103	24060123140016	91.19
20231	MKU104	24060123140016	95.15
20231	MKU106	24060123140016	97.77
20231	MKU107	24060123140016	71.39
20231	MKU108	24060123140016	87.70
20231	MKU109	24060123140016	79.42
20231	MKK201	24060123140016	91.55
20231	MKK202	24060123140016	76.28
20231	MKU101	24060123140017	82.32
20231	MKU102	24060123140017	96.22
20231	MKU103	24060123140017	98.56
20231	MKU104	24060123140017	67.99
20231	MKU106	24060123140017	69.71
20231	MKU107	24060123140017	84.23
20231	MKU108	24060123140017	95.27
20231	MKU109	24060123140017	86.29
20231	MKK201	24060123140017	72.00
20231	MKK202	24060123140017	65.22
20231	MKU101	24060123140018	89.46
20231	MKU102	24060123140018	53.23
20231	MKU103	24060123140018	64.64
20231	MKU104	24060123140018	92.30
20231	MKU106	24060123140018	79.18
20231	MKU107	24060123140018	75.77
20231	MKU108	24060123140018	76.13
20231	MKU109	24060123140018	76.89
20231	MKK201	24060123140018	83.73
20231	MKK202	24060123140018	61.71
20231	MKU101	24060123140019	78.01
20231	MKU102	24060123140019	55.07
20231	MKU103	24060123140019	76.45
20231	MKU104	24060123140019	90.23
20231	MKU106	24060123140019	95.47
20231	MKU107	24060123140019	77.64
20231	MKU108	24060123140019	70.01
20231	MKU109	24060123140019	74.32
20231	MKK201	24060123140019	73.07
20231	MKK202	24060123140019	54.56
20231	MKU101	24060123140020	74.82
20231	MKU102	24060123140020	56.12
20231	MKU103	24060123140020	65.10
20231	MKU104	24060123140020	98.14
20231	MKU106	24060123140020	57.49
20231	MKU107	24060123140020	54.64
20231	MKU108	24060123140020	52.22
20231	MKU109	24060123140020	72.46
20231	MKK201	24060123140020	85.33
20231	MKK202	24060123140020	50.65
20231	MKU101	24060123140021	97.07
20231	MKU102	24060123140021	78.42
20231	MKU103	24060123140021	82.30
20231	MKU104	24060123140021	94.16
20231	MKU106	24060123140021	51.36
20231	MKU107	24060123140021	95.75
20231	MKU108	24060123140021	79.05
20231	MKU109	24060123140021	93.92
20231	MKK201	24060123140021	76.81
20231	MKK202	24060123140021	63.16
20231	MKU101	24060123140022	68.56
20231	MKU102	24060123140022	64.86
20231	MKU103	24060123140022	74.77
20231	MKU104	24060123140022	71.56
20231	MKU106	24060123140022	83.56
20231	MKU107	24060123140022	97.81
20231	MKU108	24060123140022	61.06
20231	MKU109	24060123140022	92.92
20231	MKK201	24060123140022	69.34
20231	MKK202	24060123140022	85.76
20231	MKU101	24060123140023	69.72
20231	MKU102	24060123140023	62.80
20231	MKU103	24060123140023	88.16
20231	MKU104	24060123140023	50.42
20231	MKU106	24060123140023	70.34
20231	MKU107	24060123140023	90.26
20231	MKU108	24060123140023	95.95
20231	MKU109	24060123140023	51.76
20231	MKK201	24060123140023	79.04
20231	MKK202	24060123140023	69.87
20231	MKU101	24060123140024	76.93
20231	MKU102	24060123140024	53.83
20231	MKU103	24060123140024	77.49
20231	MKU104	24060123140024	72.18
20231	MKU106	24060123140024	60.76
20231	MKU107	24060123140024	82.24
20231	MKU108	24060123140024	82.61
20231	MKU109	24060123140024	87.64
20231	MKK201	24060123140024	87.42
20231	MKK202	24060123140024	80.61
20231	MKU101	24060123140025	81.65
20231	MKU102	24060123140025	59.60
20231	MKU103	24060123140025	92.67
20231	MKU104	24060123140025	81.09
20231	MKU106	24060123140025	60.56
20231	MKU107	24060123140025	61.13
20231	MKU108	24060123140025	72.02
20231	MKU109	24060123140025	65.59
20231	MKK201	24060123140025	51.99
20231	MKK202	24060123140025	89.14
20231	MKU101	24060123140026	81.35
20231	MKU102	24060123140026	73.55
20231	MKU103	24060123140026	80.74
20231	MKU104	24060123140026	88.13
20231	MKU106	24060123140026	67.60
20231	MKU107	24060123140026	95.16
20231	MKU108	24060123140026	78.22
20231	MKU109	24060123140026	52.94
20231	MKK201	24060123140026	64.78
20231	MKK202	24060123140026	95.75
20231	MKU101	24060123140027	85.04
20231	MKU102	24060123140027	51.81
20231	MKU103	24060123140027	89.30
20231	MKU104	24060123140027	82.18
20231	MKU106	24060123140027	67.20
20231	MKU107	24060123140027	83.96
20231	MKU108	24060123140027	61.21
20231	MKU109	24060123140027	71.25
20231	MKK201	24060123140027	60.61
20231	MKK202	24060123140027	92.00
20231	MKU101	24060123140028	77.88
20231	MKU102	24060123140028	53.42
20231	MKU103	24060123140028	82.93
20231	MKU104	24060123140028	72.45
20231	MKU106	24060123140028	55.48
20231	MKU107	24060123140028	54.25
20231	MKU108	24060123140028	63.28
20231	MKU109	24060123140028	87.87
20231	MKK201	24060123140028	98.98
20231	MKK202	24060123140028	83.46
20231	MKU101	24060123140029	99.51
20231	MKU102	24060123140029	93.35
20231	MKU103	24060123140029	80.08
20231	MKU104	24060123140029	71.64
20231	MKU106	24060123140029	80.86
20231	MKU107	24060123140029	95.75
20231	MKU108	24060123140029	74.47
20231	MKU109	24060123140029	94.54
20231	MKK201	24060123140029	72.08
20231	MKK202	24060123140029	58.77
20231	MKU101	24060123140030	56.19
20231	MKU102	24060123140030	55.94
20231	MKU103	24060123140030	94.55
20231	MKU104	24060123140030	54.14
20231	MKU106	24060123140030	59.95
20231	MKU107	24060123140030	57.32
20231	MKU108	24060123140030	58.11
20231	MKU109	24060123140030	55.78
20231	MKK201	24060123140030	78.75
20231	MKK202	24060123140030	65.09
20231	MKU101	24060123140031	78.12
20231	MKU102	24060123140031	53.90
20231	MKU103	24060123140031	54.82
20231	MKU104	24060123140031	76.00
20231	MKU106	24060123140031	72.32
20231	MKU107	24060123140031	55.82
20231	MKU108	24060123140031	55.12
20231	MKU109	24060123140031	54.87
20231	MKK201	24060123140031	93.02
20231	MKK202	24060123140031	66.19
20231	MKU101	24060123140032	58.17
20231	MKU102	24060123140032	89.57
20231	MKU103	24060123140032	86.76
20231	MKU104	24060123140032	75.21
20231	MKU106	24060123140032	61.46
20231	MKU107	24060123140032	66.53
20231	MKU108	24060123140032	92.75
20231	MKU109	24060123140032	53.05
20231	MKK201	24060123140032	80.30
20231	MKK202	24060123140032	60.25
20231	MKU101	24060123140033	96.02
20231	MKU102	24060123140033	91.20
20231	MKU103	24060123140033	76.67
20231	MKU104	24060123140033	95.49
20231	MKU106	24060123140033	80.29
20231	MKU107	24060123140033	65.76
20231	MKU108	24060123140033	63.22
20231	MKU109	24060123140033	83.63
20231	MKK201	24060123140033	61.21
20231	MKK202	24060123140033	61.04
20231	MKU101	24060123140034	91.95
20231	MKU102	24060123140034	51.05
20231	MKU103	24060123140034	94.17
20231	MKU104	24060123140034	52.68
20231	MKU106	24060123140034	68.86
20231	MKU107	24060123140034	97.10
20231	MKU108	24060123140034	92.13
20231	MKU109	24060123140034	97.70
20231	MKK201	24060123140034	61.96
20231	MKK202	24060123140034	98.76
20231	MKU101	24060123140035	72.78
20231	MKU102	24060123140035	94.19
20231	MKU103	24060123140035	62.21
20231	MKU104	24060123140035	75.72
20231	MKU106	24060123140035	50.19
20231	MKU107	24060123140035	74.75
20231	MKU108	24060123140035	84.67
20231	MKU109	24060123140035	78.91
20231	MKK201	24060123140035	71.99
20231	MKK202	24060123140035	84.46
20231	MKU101	24060123140036	84.37
20231	MKU102	24060123140036	66.16
20231	MKU103	24060123140036	54.64
20231	MKU104	24060123140036	95.50
20231	MKU106	24060123140036	57.64
20231	MKU107	24060123140036	64.06
20231	MKU108	24060123140036	95.69
20231	MKU109	24060123140036	54.13
20231	MKK201	24060123140036	64.37
20231	MKK202	24060123140036	92.91
20231	MKU101	24060123140037	89.26
20231	MKU102	24060123140037	66.52
20231	MKU103	24060123140037	95.54
20231	MKU104	24060123140037	72.32
20231	MKU106	24060123140037	60.82
20231	MKU107	24060123140037	81.20
20231	MKU108	24060123140037	51.81
20231	MKU109	24060123140037	78.77
20231	MKK201	24060123140037	54.56
20231	MKK202	24060123140037	91.97
20231	MKU101	24060123140038	85.00
20231	MKU102	24060123140038	92.63
20231	MKU103	24060123140038	93.65
20231	MKU104	24060123140038	86.85
20231	MKU106	24060123140038	84.30
20231	MKU107	24060123140038	89.12
20231	MKU108	24060123140038	77.76
20231	MKU109	24060123140038	61.48
20231	MKK201	24060123140038	83.21
20231	MKK202	24060123140038	57.36
20231	MKU101	24060123140039	70.07
20231	MKU102	24060123140039	93.53
20231	MKU103	24060123140039	75.33
20231	MKU104	24060123140039	50.45
20231	MKU106	24060123140039	91.08
20231	MKU107	24060123140039	93.93
20231	MKU108	24060123140039	74.42
20231	MKU109	24060123140039	61.15
20231	MKK201	24060123140039	89.74
20231	MKK202	24060123140039	60.21
20231	MKU101	24060123140040	81.89
20231	MKU102	24060123140040	52.15
20231	MKU103	24060123140040	70.91
20231	MKU104	24060123140040	52.63
20231	MKU106	24060123140040	72.02
20231	MKU107	24060123140040	65.59
20231	MKU108	24060123140040	50.06
20231	MKU109	24060123140040	65.66
20231	MKK201	24060123140040	74.38
20231	MKK202	24060123140040	84.98
20231	MKU101	24060123140041	52.15
20231	MKU102	24060123140041	72.55
20231	MKU103	24060123140041	96.35
20231	MKU104	24060123140041	54.03
20231	MKU106	24060123140041	78.80
20231	MKU107	24060123140041	68.10
20231	MKU108	24060123140041	69.18
20231	MKU109	24060123140041	50.41
20231	MKK201	24060123140041	54.92
20231	MKK202	24060123140041	93.58
20231	MKU101	24060123140042	82.95
20231	MKU102	24060123140042	72.30
20231	MKU103	24060123140042	91.10
20231	MKU104	24060123140042	78.79
20231	MKU106	24060123140042	51.26
20231	MKU107	24060123140042	61.81
20231	MKU108	24060123140042	52.47
20231	MKU109	24060123140042	57.25
20231	MKK201	24060123140042	88.26
20231	MKK202	24060123140042	88.25
20231	MKU101	24060123140043	88.52
20231	MKU102	24060123140043	70.52
20231	MKU103	24060123140043	80.70
20231	MKU104	24060123140043	83.39
20231	MKU106	24060123140043	78.99
20231	MKU107	24060123140043	82.66
20231	MKU108	24060123140043	80.34
20231	MKU109	24060123140043	53.15
20231	MKK201	24060123140043	64.76
20231	MKK202	24060123140043	90.14
20231	MKU101	24060123140044	79.90
20231	MKU102	24060123140044	59.28
20231	MKU103	24060123140044	99.03
20231	MKU104	24060123140044	64.11
20231	MKU106	24060123140044	62.11
20231	MKU107	24060123140044	90.40
20231	MKU108	24060123140044	64.74
20231	MKU109	24060123140044	62.44
20231	MKK201	24060123140044	81.29
20231	MKK202	24060123140044	78.13
20231	MKU101	24060123140045	98.72
20231	MKU102	24060123140045	84.38
20231	MKU103	24060123140045	71.95
20231	MKU104	24060123140045	96.57
20231	MKU106	24060123140045	73.39
20231	MKU107	24060123140045	77.44
20231	MKU108	24060123140045	57.54
20231	MKU109	24060123140045	64.62
20231	MKK201	24060123140045	60.78
20231	MKK202	24060123140045	58.08
20231	MKU101	24060123140046	86.77
20231	MKU102	24060123140046	67.29
20231	MKU103	24060123140046	56.39
20231	MKU104	24060123140046	98.44
20231	MKU106	24060123140046	64.38
20231	MKU107	24060123140046	91.63
20231	MKU108	24060123140046	93.97
20231	MKU109	24060123140046	91.54
20231	MKK201	24060123140046	60.57
20231	MKK202	24060123140046	86.79
20231	MKU101	24060123140047	62.45
20231	MKU102	24060123140047	96.80
20231	MKU103	24060123140047	91.20
20231	MKU104	24060123140047	66.88
20231	MKU106	24060123140047	71.58
20231	MKU107	24060123140047	71.41
20231	MKU108	24060123140047	89.05
20231	MKU109	24060123140047	79.46
20231	MKK201	24060123140047	51.68
20231	MKK202	24060123140047	98.43
20231	MKU101	24060123140048	68.09
20231	MKU102	24060123140048	85.53
20231	MKU103	24060123140048	93.37
20231	MKU104	24060123140048	75.30
20231	MKU106	24060123140048	63.41
20231	MKU107	24060123140048	54.58
20231	MKU108	24060123140048	60.96
20231	MKU109	24060123140048	83.42
20231	MKK201	24060123140048	69.13
20231	MKK202	24060123140048	78.94
20231	MKU101	24060123140049	75.47
20231	MKU102	24060123140049	81.75
20231	MKU103	24060123140049	82.88
20231	MKU104	24060123140049	88.42
20231	MKU106	24060123140049	85.09
20231	MKU107	24060123140049	65.08
20231	MKU108	24060123140049	93.37
20231	MKU109	24060123140049	72.86
20231	MKK201	24060123140049	51.15
20231	MKK202	24060123140049	51.91
20231	MKU101	24060123140050	78.03
20231	MKU102	24060123140050	78.93
20231	MKU103	24060123140050	66.54
20231	MKU104	24060123140050	69.55
20231	MKU106	24060123140050	71.14
20231	MKU107	24060123140050	52.50
20231	MKU108	24060123140050	77.28
20231	MKU109	24060123140050	71.44
20231	MKK201	24060123140050	94.99
20231	MKK202	24060123140050	90.63
\.


--
-- Data for Name: periode; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.periode (id_periode) FROM stdin;
20201
20221
20211
20231
20241
\.


--
-- Data for Name: pl; Type: TABLE DATA; Schema: public; Owner: pgobelisk
--

COPY public.pl (id_pl, deskripsi) FROM stdin;
PL-01	Mampu menganalisis dan merancang solusi berbasis teknologi informasi yang inovatif untuk menyelesaikan permasalahan di bidang industri, pemerintahan, atau masyarakat.
PL-02	Menguasai prinsip etika, profesionalisme, dan tanggung jawab sosial dalam setiap pengambilan keputusan dan implementasi solusi teknologi.
PL-03	Memiliki kemampuan komunikasi efektif, kerja sama tim lintas disiplin, serta kepemimpinan untuk mendukung pencapaian tujuan organisasi.
PL-04	Mampu mengembangkan pengetahuan secara mandiri melalui pembelajaran sepanjang hayat dan beradaptasi terhadap perkembangan teknologi terbaru.
\.


--
-- Name: bk_mk bk_mk_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.bk_mk
    ADD CONSTRAINT bk_mk_pkey PRIMARY KEY (id_bk, id_mk);


--
-- Name: bk bk_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.bk
    ADD CONSTRAINT bk_pkey PRIMARY KEY (id_bk);


--
-- Name: cpl_bk cpl_bk_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.cpl_bk
    ADD CONSTRAINT cpl_bk_pkey PRIMARY KEY (id_cpl, id_bk);


--
-- Name: cpl cpl_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.cpl
    ADD CONSTRAINT cpl_pkey PRIMARY KEY (id_cpl);


--
-- Name: cpl_sndikti cpl_sndikti_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.cpl_sndikti
    ADD CONSTRAINT cpl_sndikti_pkey PRIMARY KEY (id_sn);


--
-- Name: cpmk_mk cpmk_mk_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.cpmk_mk
    ADD CONSTRAINT cpmk_mk_pkey PRIMARY KEY (id_cpmk, id_mk);


--
-- Name: cpmk cpmk_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.cpmk
    ADD CONSTRAINT cpmk_pkey PRIMARY KEY (id_cpmk);


--
-- Name: kurikulum_mk kurikulum_mk_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.kurikulum_mk
    ADD CONSTRAINT kurikulum_mk_pkey PRIMARY KEY (id_kurikulum, kode_mk);


--
-- Name: kurikulum kurikulum_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.kurikulum
    ADD CONSTRAINT kurikulum_pkey PRIMARY KEY (id_kurikulum);


--
-- Name: mahasiswa mahasiswa_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.mahasiswa
    ADD CONSTRAINT mahasiswa_pkey PRIMARY KEY (nim);


--
-- Name: mk_periode mk_periode_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.mk_periode
    ADD CONSTRAINT mk_periode_pkey PRIMARY KEY (id_kurikulum, kode_mk, id_periode);


--
-- Name: mk mk_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.mk
    ADD CONSTRAINT mk_pkey PRIMARY KEY (kode_mk);


--
-- Name: nilai_mk nilai_mk_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.nilai_mk
    ADD CONSTRAINT nilai_mk_pkey PRIMARY KEY (id_periode, kode_mk, nim);


--
-- Name: periode periode_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.periode
    ADD CONSTRAINT periode_pkey PRIMARY KEY (id_periode);


--
-- Name: pl pl_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.pl
    ADD CONSTRAINT pl_pkey PRIMARY KEY (id_pl);


--
-- Name: dosen users_nip_key; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.dosen
    ADD CONSTRAINT users_nip_key UNIQUE (nip);


--
-- Name: dosen users_pkey; Type: CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.dosen
    ADD CONSTRAINT users_pkey PRIMARY KEY (nip);


--
-- Name: cpl_bk fk_bk_cplbk; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.cpl_bk
    ADD CONSTRAINT fk_bk_cplbk FOREIGN KEY (id_bk) REFERENCES public.bk(id_bk) ON DELETE CASCADE;


--
-- Name: bk_mk fk_bkmk_bk_id; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.bk_mk
    ADD CONSTRAINT fk_bkmk_bk_id FOREIGN KEY (id_bk) REFERENCES public.bk(id_bk) ON DELETE CASCADE;


--
-- Name: cpl_bk fk_cpl_cplbk; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.cpl_bk
    ADD CONSTRAINT fk_cpl_cplbk FOREIGN KEY (id_cpl) REFERENCES public.cpl(id_cpl) ON DELETE CASCADE;


--
-- Name: cpl fk_cpl_pl_id; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.cpl
    ADD CONSTRAINT fk_cpl_pl_id FOREIGN KEY (id_pl) REFERENCES public.pl(id_pl) ON DELETE RESTRICT;


--
-- Name: cpl_sndikti fk_cpl_sndikti_cpl_id; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.cpl_sndikti
    ADD CONSTRAINT fk_cpl_sndikti_cpl_id FOREIGN KEY (id_cpl) REFERENCES public.cpl(id_cpl) ON DELETE CASCADE;


--
-- Name: cpmk fk_cpmk_cpl_id; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.cpmk
    ADD CONSTRAINT fk_cpmk_cpl_id FOREIGN KEY (id_cpl) REFERENCES public.cpl(id_cpl) ON DELETE RESTRICT;


--
-- Name: cpmk_mk fk_idcpmk_cpmkmk; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.cpmk_mk
    ADD CONSTRAINT fk_idcpmk_cpmkmk FOREIGN KEY (id_cpmk) REFERENCES public.cpmk(id_cpmk) ON DELETE CASCADE;


--
-- Name: mk_periode fk_idkur_mkperiode; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.mk_periode
    ADD CONSTRAINT fk_idkur_mkperiode FOREIGN KEY (id_kurikulum) REFERENCES public.kurikulum(id_kurikulum) ON DELETE CASCADE;


--
-- Name: kurikulum_mk fk_kodemk_kurikulummk; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.kurikulum_mk
    ADD CONSTRAINT fk_kodemk_kurikulummk FOREIGN KEY (kode_mk) REFERENCES public.mk(kode_mk) ON DELETE CASCADE;


--
-- Name: mk_periode fk_kodemk_mkperiode; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.mk_periode
    ADD CONSTRAINT fk_kodemk_mkperiode FOREIGN KEY (kode_mk) REFERENCES public.mk(kode_mk) ON DELETE CASCADE;


--
-- Name: nilai_mk fk_kodemk_nim; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.nilai_mk
    ADD CONSTRAINT fk_kodemk_nim FOREIGN KEY (kode_mk) REFERENCES public.mk(kode_mk) ON DELETE CASCADE;


--
-- Name: kurikulum_mk fk_kurikulum_kurikulummk; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.kurikulum_mk
    ADD CONSTRAINT fk_kurikulum_kurikulummk FOREIGN KEY (id_kurikulum) REFERENCES public.kurikulum(id_kurikulum);


--
-- Name: nilai_mk fk_nim_nilai; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.nilai_mk
    ADD CONSTRAINT fk_nim_nilai FOREIGN KEY (nim) REFERENCES public.mahasiswa(nim) ON DELETE CASCADE;


--
-- Name: mk_periode fk_periode_mkperiode; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.mk_periode
    ADD CONSTRAINT fk_periode_mkperiode FOREIGN KEY (id_periode) REFERENCES public.periode(id_periode);


--
-- Name: nilai_mk fk_periode_nilai; Type: FK CONSTRAINT; Schema: public; Owner: pgobelisk
--

ALTER TABLE ONLY public.nilai_mk
    ADD CONSTRAINT fk_periode_nilai FOREIGN KEY (id_periode) REFERENCES public.periode(id_periode) ON DELETE CASCADE;


--
-- Name: SCHEMA public; Type: ACL; Schema: -; Owner: postgres
--

REVOKE USAGE ON SCHEMA public FROM PUBLIC;
GRANT ALL ON SCHEMA public TO PUBLIC;


--
-- PostgreSQL database dump complete
--

\unrestrict UVK6Qyih9nKI9Y6hlZ1KukCusqVw4XX5dWbPK7jOKpcq7T2GItskxlh3yqgRqJ2

