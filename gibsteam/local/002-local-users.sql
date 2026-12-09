-- Local-only login fixtures are added after importing the supplied database dump.
-- The supplied lecturer fixture uses 19 digits, while the original schema only
-- allows 18, so the local copy accepts both lengths.
ALTER TABLE public.dosen ALTER COLUMN nip TYPE character varying(20);

INSERT INTO public.dosen (nip, nama, password, role)
VALUES
  (
    '444444444444444444',
    'shakilaAdmin',
    '$2b$10$/OHNEF0mSSZoDMIEw4T.XuD2cniBLVCPpesGurAJ.pEIZknXTM1uy',
    'Admin'
  ),
  (
    '5555555555555555555',
    'haidarDosen',
    '$2b$10$XFKV53NFxUH65NQGA0jgA.yhfw9le4WzQyyINdKb/rOSvxSkc8FA6',
    'Dosen'
  )
ON CONFLICT (nip) DO UPDATE SET
  nama = EXCLUDED.nama,
  password = EXCLUDED.password,
  role = EXCLUDED.role;

INSERT INTO public.mahasiswa (nim, nama, password, created_at)
VALUES
  (
    '24060120140005',
    'Galih Nanda Wibowo',
    '$2b$10$wQ1TmAWZJCK/QJbs9BzcpuGKYLzYKRcjlYf0MEX/tKkxAsTm50X1C',
    CURRENT_TIMESTAMP
  ),
  (
    '24060120111111',
    'Gibran Mahasiswa',
    '$2b$10$3lob1forwk9OyWQClCQGxu1vg1FueOMV3HIizT9KU6L4R3bOMyf0G',
    CURRENT_TIMESTAMP
  )
ON CONFLICT (nim) DO UPDATE SET
  nama = EXCLUDED.nama,
  password = EXCLUDED.password,
  created_at = COALESCE(public.mahasiswa.created_at, EXCLUDED.created_at);
