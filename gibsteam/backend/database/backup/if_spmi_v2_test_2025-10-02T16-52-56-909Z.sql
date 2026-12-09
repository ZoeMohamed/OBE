--
-- PostgreSQL database dump
--

\restrict 8DgxeMa0uUy054C3S2d48f5AAefp3p2vfedJrl0CdeIcmPZQUP5y4ObcKYnvpY3

-- Dumped from database version 16.10 (Ubuntu 16.10-0ubuntu0.24.04.1)
-- Dumped by pg_dump version 16.10 (Ubuntu 16.10-0ubuntu0.24.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: pgcrypto; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA public;


--
-- Name: EXTENSION pgcrypto; Type: COMMENT; Schema: -; Owner: 
--

COMMENT ON EXTENSION pgcrypto IS 'cryptographic functions';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: bk; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bk (
    id_bk character varying(5) NOT NULL,
    nama character varying(50) NOT NULL,
    deskripsi text
);


ALTER TABLE public.bk OWNER TO postgres;

--
-- Name: bk_mk; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bk_mk (
    id_bk character varying(5) NOT NULL,
    id_mk character varying(10) NOT NULL
);


ALTER TABLE public.bk_mk OWNER TO postgres;

--
-- Name: cpl; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.cpl (
    id_cpl character varying(10) NOT NULL,
    deskripsi text NOT NULL,
    id_pl character varying(10)
);


ALTER TABLE public.cpl OWNER TO postgres;

--
-- Name: cpl_bk; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.cpl_bk (
    id_cpl character varying(10) NOT NULL,
    id_bk character varying(5) NOT NULL
);


ALTER TABLE public.cpl_bk OWNER TO postgres;

--
-- Name: cpl_sndikti; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.cpl_sndikti (
    id_sn character varying(3) NOT NULL,
    aspek character varying(20) NOT NULL,
    deskripsi text,
    id_cpl character varying(10)
);


ALTER TABLE public.cpl_sndikti OWNER TO postgres;

--
-- Name: cpmk; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.cpmk (
    id_cpmk character varying(10) NOT NULL,
    deskripsi text NOT NULL,
    id_cpl character varying(10) NOT NULL
);


ALTER TABLE public.cpmk OWNER TO postgres;

--
-- Name: cpmk_mk; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.cpmk_mk (
    id_cpmk character varying(10) NOT NULL,
    id_mk character varying(10) NOT NULL
);


ALTER TABLE public.cpmk_mk OWNER TO postgres;

--
-- Name: kurikulum; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.kurikulum (
    id_kurikulum character varying(10) NOT NULL,
    nama_kurikulum character varying(100) NOT NULL,
    tahun_mulai integer,
    jumlah_sks_minimal integer
);


ALTER TABLE public.kurikulum OWNER TO postgres;

--
-- Name: mahasiswa; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.mahasiswa (
    nim character(14) NOT NULL,
    nama character varying(100) NOT NULL
);


ALTER TABLE public.mahasiswa OWNER TO postgres;

--
-- Name: mk; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.mk (
    id integer NOT NULL,
    kode_mk character varying(10) NOT NULL,
    nama_mk character varying(50) NOT NULL,
    deskripsi text
);


ALTER TABLE public.mk OWNER TO postgres;

--
-- Name: mk_new_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.mk_new_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.mk_new_id_seq OWNER TO postgres;

--
-- Name: mk_new_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.mk_new_id_seq OWNED BY public.mk.id;


--
-- Name: nilai_mk; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.nilai_mk (
    nim character(14) NOT NULL,
    kurikulum_mk_id integer NOT NULL,
    nilai_akhir numeric(5,2)
);


ALTER TABLE public.nilai_mk OWNER TO postgres;

--
-- Name: pl; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.pl (
    id_pl character varying(10) NOT NULL,
    deskripsi text NOT NULL
);


ALTER TABLE public.pl OWNER TO postgres;

--
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    id integer NOT NULL,
    nip character varying(18) NOT NULL,
    nama character varying(50) NOT NULL,
    password character varying(255) NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.users OWNER TO postgres;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO postgres;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: mk id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.mk ALTER COLUMN id SET DEFAULT nextval('public.mk_new_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: bk; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bk (id_bk, nama, deskripsi) FROM stdin;
\.


--
-- Data for Name: bk_mk; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bk_mk (id_bk, id_mk) FROM stdin;
\.


--
-- Data for Name: cpl; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.cpl (id_cpl, deskripsi, id_pl) FROM stdin;
\.


--
-- Data for Name: cpl_bk; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.cpl_bk (id_cpl, id_bk) FROM stdin;
\.


--
-- Data for Name: cpl_sndikti; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.cpl_sndikti (id_sn, aspek, deskripsi, id_cpl) FROM stdin;
\.


--
-- Data for Name: cpmk; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.cpmk (id_cpmk, deskripsi, id_cpl) FROM stdin;
\.


--
-- Data for Name: cpmk_mk; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.cpmk_mk (id_cpmk, id_mk) FROM stdin;
\.


--
-- Data for Name: kurikulum; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.kurikulum (id_kurikulum, nama_kurikulum, tahun_mulai, jumlah_sks_minimal) FROM stdin;
\.


--
-- Data for Name: mahasiswa; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.mahasiswa (nim, nama) FROM stdin;
\.


--
-- Data for Name: mk; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.mk (id, kode_mk, nama_mk, deskripsi) FROM stdin;
\.


--
-- Data for Name: nilai_mk; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.nilai_mk (nim, kurikulum_mk_id, nilai_akhir) FROM stdin;
\.


--
-- Data for Name: pl; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.pl (id_pl, deskripsi) FROM stdin;
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (id, nip, nama, password, created_at) FROM stdin;
\.


--
-- Name: mk_new_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.mk_new_id_seq', 87, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_id_seq', 15, true);


--
-- Name: bk_mk bk_mk_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bk_mk
    ADD CONSTRAINT bk_mk_pkey PRIMARY KEY (id_bk, id_mk);


--
-- Name: bk bk_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bk
    ADD CONSTRAINT bk_pkey PRIMARY KEY (id_bk);


--
-- Name: cpl_bk cpl_bk_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cpl_bk
    ADD CONSTRAINT cpl_bk_pkey PRIMARY KEY (id_cpl, id_bk);


--
-- Name: cpl cpl_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cpl
    ADD CONSTRAINT cpl_pkey PRIMARY KEY (id_cpl);


--
-- Name: cpl_sndikti cpl_sndikti_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cpl_sndikti
    ADD CONSTRAINT cpl_sndikti_pkey PRIMARY KEY (id_sn);


--
-- Name: cpmk_mk cpmk_mk_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cpmk_mk
    ADD CONSTRAINT cpmk_mk_pkey PRIMARY KEY (id_cpmk, id_mk);


--
-- Name: cpmk cpmk_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cpmk
    ADD CONSTRAINT cpmk_pkey PRIMARY KEY (id_cpmk);


--
-- Name: kurikulum kurikulum_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.kurikulum
    ADD CONSTRAINT kurikulum_pkey PRIMARY KEY (id_kurikulum);


--
-- Name: mahasiswa mahasiswa_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.mahasiswa
    ADD CONSTRAINT mahasiswa_pkey PRIMARY KEY (nim);


--
-- Name: mk mk_new_kode_mk_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.mk
    ADD CONSTRAINT mk_new_kode_mk_key UNIQUE (kode_mk);


--
-- Name: mk mk_new_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.mk
    ADD CONSTRAINT mk_new_pkey PRIMARY KEY (id);


--
-- Name: nilai_mk nilai_mk_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.nilai_mk
    ADD CONSTRAINT nilai_mk_pkey PRIMARY KEY (nim, kurikulum_mk_id);


--
-- Name: pl pl_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pl
    ADD CONSTRAINT pl_pkey PRIMARY KEY (id_pl);


--
-- Name: users users_nip_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_nip_key UNIQUE (nip);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: idx_mk_kode_mk; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_mk_kode_mk ON public.mk USING btree (kode_mk);


--
-- Name: cpl_bk fk_bk_cplbk; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cpl_bk
    ADD CONSTRAINT fk_bk_cplbk FOREIGN KEY (id_bk) REFERENCES public.bk(id_bk) ON DELETE CASCADE;


--
-- Name: bk_mk fk_bkmk_bk_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bk_mk
    ADD CONSTRAINT fk_bkmk_bk_id FOREIGN KEY (id_bk) REFERENCES public.bk(id_bk) ON DELETE CASCADE;


--
-- Name: cpl_bk fk_cpl_cplbk; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cpl_bk
    ADD CONSTRAINT fk_cpl_cplbk FOREIGN KEY (id_cpl) REFERENCES public.cpl(id_cpl) ON DELETE CASCADE;


--
-- Name: cpl fk_cpl_pl_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cpl
    ADD CONSTRAINT fk_cpl_pl_id FOREIGN KEY (id_pl) REFERENCES public.pl(id_pl) ON DELETE RESTRICT;


--
-- Name: cpl_sndikti fk_cpl_sndikti_cpl_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cpl_sndikti
    ADD CONSTRAINT fk_cpl_sndikti_cpl_id FOREIGN KEY (id_cpl) REFERENCES public.cpl(id_cpl) ON DELETE CASCADE;


--
-- Name: cpmk fk_cpmk_cpl_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cpmk
    ADD CONSTRAINT fk_cpmk_cpl_id FOREIGN KEY (id_cpl) REFERENCES public.cpl(id_cpl) ON DELETE RESTRICT;


--
-- Name: cpmk_mk fk_idcpmk_cpmkmk; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cpmk_mk
    ADD CONSTRAINT fk_idcpmk_cpmkmk FOREIGN KEY (id_cpmk) REFERENCES public.cpmk(id_cpmk) ON DELETE CASCADE;


--
-- Name: nilai_mk fk_nilaimk_nim; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.nilai_mk
    ADD CONSTRAINT fk_nilaimk_nim FOREIGN KEY (nim) REFERENCES public.mahasiswa(nim) ON DELETE CASCADE;


--
-- Name: TABLE bk; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.bk TO sirifari;


--
-- Name: TABLE bk_mk; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.bk_mk TO sirifari;


--
-- Name: TABLE cpl; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.cpl TO sirifari;


--
-- Name: TABLE cpl_bk; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.cpl_bk TO sirifari;


--
-- Name: TABLE cpl_sndikti; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.cpl_sndikti TO sirifari;


--
-- Name: TABLE cpmk; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.cpmk TO sirifari;


--
-- Name: TABLE cpmk_mk; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.cpmk_mk TO sirifari;


--
-- Name: TABLE kurikulum; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.kurikulum TO sirifari;


--
-- Name: TABLE mahasiswa; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.mahasiswa TO sirifari;


--
-- Name: TABLE mk; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.mk TO sirifari;


--
-- Name: SEQUENCE mk_new_id_seq; Type: ACL; Schema: public; Owner: postgres
--

GRANT SELECT,USAGE ON SEQUENCE public.mk_new_id_seq TO sirifari;


--
-- Name: TABLE nilai_mk; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.nilai_mk TO sirifari;


--
-- Name: TABLE pl; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.pl TO sirifari;


--
-- Name: TABLE users; Type: ACL; Schema: public; Owner: postgres
--

GRANT ALL ON TABLE public.users TO sirifari;


--
-- Name: SEQUENCE users_id_seq; Type: ACL; Schema: public; Owner: postgres
--

GRANT SELECT,USAGE ON SEQUENCE public.users_id_seq TO sirifari;


--
-- PostgreSQL database dump complete
--

\unrestrict 8DgxeMa0uUy054C3S2d48f5AAefp3p2vfedJrl0CdeIcmPZQUP5y4ObcKYnvpY3

