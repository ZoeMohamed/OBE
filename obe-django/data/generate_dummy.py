from pathlib import Path
import csv, json, hashlib, sqlite3, zipfile, collections

ROOT=Path(__file__).resolve().parent
if Path(__file__).name != 'generate_dummy.py': ROOT=ROOT/'OBE_Dummy_Relational'
for d in ['csv','json','sql','docs','evidence']:(ROOT/d).mkdir(parents=True,exist_ok=True)
tables={}; meta={}; checks={}; uniques={}; descriptions={}
def table(name,desc,cols,unique=(),check=()):
    spec=[('id','TEXT',False,None)]
    for item in cols.split():
        col,typ=item.split(':',1); nullable=typ.endswith('?');typ=typ.rstrip('?')
        ref=None
        if typ.startswith('@'):ref=typ[1:];typ='TEXT'
        typ={'s':'TEXT','i':'INTEGER','n':'NUMERIC','d':'DATE','t':'TIMESTAMPTZ'}.get(typ,typ)
        spec.append((col,typ,nullable,ref))
    tables[name]=[];meta[name]=spec;descriptions[name]=desc;uniques[name]=unique;checks[name]=check
def add(t,id,*args,**kw):
    cols=[x[0] for x in meta[t]]; r=dict(zip(cols,[id,*args]));r.update(kw)
    for c in cols:r.setdefault(c,None)
    assert not set(r)-set(cols),(t,r)
    tables[t].append(r);return id
def obj(t,id):return next(x for x in tables[t] if x['id']==id)
def J(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def H(x):return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()
def writejson(path,data):(ROOT/path).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

table('program','Program studi pemilik data','code:s name:s',unique=[('code',)])
table('app_user','Identitas domain; akun Django ditautkan melalui LoginProfile','name:s email:s status:s',unique=[('email',)])
table('role','Lima peran akademik','code:s name:s',unique=[('code',)])
table('user_role','Peran pengguna dalam scope prodi','user_id:@app_user role_id:@role program_id:@program',unique=[('user_id','role_id','program_id')])
table('session','Contoh sesi kedaluwarsa; token dummy nonaktif','user_id:@app_user token_hash:s expires_at:t revoked_at:t?',unique=[('token_hash',)])
table('period','Periode akademik dan tanggal penutupan','code:s starts_on:d ends_on:d closed_at:t?',unique=[('code',)])
table('curriculum','Versi kurikulum; approval terpisah dari penetapan cohort','program_id:@program code:s version:i status:s owner_id:@app_user approved_at:t?',unique=[('program_id','code','version')])
table('cohort','Angkatan dengan satu kurikulum yang ditetapkan','program_id:@program curriculum_id:@curriculum entry_year:i status:s',unique=[('program_id','entry_year')])
table('graduate_profile','Tambahan desain: profil lulusan (PL)','curriculum_id:@curriculum code:s statement:s',unique=[('curriculum_id','code')])
table('cpl','CPL versi kurikulum; target historis ada di outcome_target','curriculum_id:@curriculum code:s statement:s version:i status:s owner_id:@app_user',unique=[('curriculum_id','code','version')])
table('cpl_profile_map','Tambahan desain: CPL ke PL many-to-many','cpl_id:@cpl profile_id:@graduate_profile rationale:s',unique=[('cpl_id','profile_id')])
table('knowledge_area','Tambahan desain: bahan kajian','curriculum_id:@curriculum code:s name:s',unique=[('curriculum_id','code')])
table('course','Katalog mata kuliah','program_id:@program code:s name:s credits:i',unique=[('program_id','code')],check=['credits > 0'])
table('curriculum_course','Penempatan MK dalam kurikulum','curriculum_id:@curriculum course_id:@course semester:i',unique=[('curriculum_id','course_id')])
table('course_knowledge_map','MK dan bahan kajian','curriculum_course_id:@curriculum_course knowledge_area_id:@knowledge_area',unique=[('curriculum_course_id','knowledge_area_id')])
table('course_cpl_map','Kontribusi MK terhadap CPL; versi mapping tidak ditimpa','curriculum_course_id:@curriculum_course cpl_id:@cpl contribution:n version:i status:s rationale:s',unique=[('curriculum_course_id','cpl_id','version')],check=['contribution > 0 AND contribution <= 1'])
table('class_section','Kelas per periode termasuk kelas pengukuran ulang','curriculum_course_id:@curriculum_course cohort_id:@cohort period_id:@period code:s delivery_type:s status:s',unique=[('curriculum_course_id','period_id','code')])
table('teaching_assignment','Scope pengampu dibatasi kelas','class_id:@class_section user_id:@app_user responsibility:s',unique=[('class_id','user_id')])
table('student','Mahasiswa sintetis; NIM harus dibaca sebagai teks','user_id:@app_user cohort_id:@cohort nim:s status:s',unique=[('user_id',),('nim',)])
table('student_advisor','Scope wali dengan rentang waktu','student_id:@student advisor_id:@app_user starts_on:d ends_on:d?',unique=[('student_id','starts_on')])
table('enrollment','Keikutsertaan mahasiswa dalam kelas','class_id:@class_section student_id:@student status:s',unique=[('class_id','student_id')])
table('rps','RPS per kelas dan versi','class_id:@class_section version:i title:s status:s author_id:@app_user submitted_at:t? verified_by:@app_user? verified_at:t?',unique=[('class_id','version')],check=["status != 'Verified' OR (verified_by IS NOT NULL AND verified_at IS NOT NULL AND verified_by != author_id)"])
table('cpmk','Versi outcome MK digunakan ulang oleh RPS','course_id:@course code:s statement:s bloom_domain:s bloom_level:i version:i status:s',unique=[('course_id','code','version')])
table('rps_cpmk','Outcome yang digunakan versi RPS','rps_id:@rps cpmk_id:@cpmk',unique=[('rps_id','cpmk_id')])
table('cpmk_cpl_map','Mapping outcome ke CPL yang spesifik versi RPS','rps_cpmk_id:@rps_cpmk course_cpl_map_id:@course_cpl_map contribution:n rationale:s status:s',unique=[('rps_cpmk_id','course_cpl_map_id')],check=['contribution > 0 AND contribution <= 1'])
table('sub_cpmk','Tambahan desain: SubCPMK dengan domain Bloom','rps_cpmk_id:@rps_cpmk code:s statement:s bloom_domain:s bloom_level:i',unique=[('rps_cpmk_id','code')])
table('rps_meeting','Rencana 16 pertemuan termasuk UTS dan UAS','rps_id:@rps week:i topic:s method:s minutes:i',unique=[('rps_id','week')],check=['week BETWEEN 1 AND 16'])
table('meeting_sub_cpmk','Relasi pertemuan ke satu atau beberapa SubCPMK','meeting_id:@rps_meeting sub_cpmk_id:@sub_cpmk',unique=[('meeting_id','sub_cpmk_id')])
table('learning_material','Materi metadata per pertemuan','meeting_id:@rps_meeting title:s reference_text:s')
table('assessment','Instrumen penilaian per versi RPS','rps_id:@rps code:s name:s type:s course_weight:n max_score:n status:s due_at:t',unique=[('rps_id','code')],check=['course_weight > 0 AND course_weight <= 1','max_score > 0'])
table('assessment_cpmk_map','Alokasi assessment ke CPMK','assessment_id:@assessment rps_cpmk_id:@rps_cpmk weight:n',unique=[('assessment_id','rps_cpmk_id')],check=['weight > 0 AND weight <= 1'])
table('meeting_assessment','Pertemuan pelaksanaan asesmen','meeting_id:@rps_meeting assessment_id:@assessment',unique=[('meeting_id','assessment_id')])
table('rubric','Rubrik per assessment versi tetap','assessment_id:@assessment version:i name:s status:s',unique=[('assessment_id','version')])
table('rubric_item','Kriteria rubrik dan maksimum poin','rubric_id:@rubric criterion:s max_score:n',check=['max_score > 0'])
table('rubric_level','Deskriptor rentang poin inklusif per kriteria','rubric_item_id:@rubric_item level:i descriptor:s min_points:n max_points:n',unique=[('rubric_item_id','level')],check=['min_points >= 0 AND max_points >= min_points'])
table('score','Nilai sumber berbasis enrollment; draft dikecualikan','enrollment_id:@enrollment assessment_id:@assessment attempt:i raw_score:n rubric_score_total:n status:s graded_by:@app_user released_at:t?',unique=[('enrollment_id','assessment_id','attempt')],check=["status != 'Released' OR released_at IS NOT NULL",'raw_score >= 0'])
table('rubric_score','Nilai per kriteria; jumlahnya sama dengan skor assessment','score_id:@score rubric_item_id:@rubric_item points:n feedback:s',unique=[('score_id','rubric_item_id')],check=['points >= 0'])
table('json_document','Indeks payload JSON terpisah; isi dimuat ke JSONB','kind:s json_file:s json_key:s sha256:s',unique=[('json_file','json_key')])
table('formula_policy','Kebijakan perhitungan immutable per versi','program_id:@program code:s version:i threshold:n target_percent:n missing_score_rule:s draft_rule:s parameters_id:@json_document effective_from:d',unique=[('program_id','code','version')],check=['threshold BETWEEN 0 AND 100','target_percent BETWEEN 0 AND 100'])
table('outcome_target','Target outcome per periode ditetapkan sebelum release','period_id:@period cpl_id:@cpl? cpmk_id:@cpmk? formula_id:@formula_policy target_percent:n threshold:n set_by:@app_user set_at:t',check=['(CASE WHEN cpl_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cpmk_id IS NULL THEN 0 ELSE 1 END) = 1'])
table('calculation_run','Snapshot eksekusi perhitungan authoritative','class_id:@class_section formula_id:@formula_policy started_at:t completed_at:t status:s input_sha256:s')
table('achievement','Capaian individual atau kelas; unit tidak tercampur','run_id:@calculation_run target_id:@outcome_target scope:s student_id:@student? value:n target:n unit:s valid_count:i attained_count:i status:s',check=["(scope = 'Student' AND student_id IS NOT NULL AND unit = 'score_0_100') OR (scope = 'Class' AND student_id IS NULL AND unit = 'percent_students')",'value BETWEEN 0 AND 100'])
table('achievement_source','Provenance nilai serta mapping yang membentuk capaian individu','achievement_id:@achievement score_id:@score assessment_map_id:@assessment_cpmk_map cpmk_cpl_map_id:@cpmk_cpl_map? coefficient:n standardized_score:n',unique=[('achievement_id','score_id','assessment_map_id','cpmk_cpl_map_id')],check=['coefficient > 0 AND coefficient <= 1'])
table('achievement_member','Capaian kelas dibangun dari individu; tanpa double count','achievement_id:@achievement member_id:@achievement',unique=[('achievement_id','member_id')])
table('cqi','Finding dan disposition untuk gap material','achievement_id:@achievement code:s finding:s root_cause:s disposition:s owner_id:@app_user due_on:d status:s created_at:t closed_at:t?',unique=[('code',)])
table('cqi_action','Satu finding dapat memiliki beberapa aksi','cqi_id:@cqi action:s owner_id:@app_user due_on:d status:s expected_evidence:s completed_at:t?')
table('evidence','Bukti lokal dummy dengan checksum riil dan induk FK eksplisit','rps_id:@rps? assessment_id:@assessment? cqi_action_id:@cqi_action? storage_key:s filename:s mime_type:s sha256:s size_bytes:i uploaded_by:@app_user uploaded_at:t visibility:s',unique=[('storage_key',)],check=['(CASE WHEN rps_id IS NULL THEN 0 ELSE 1 END + CASE WHEN assessment_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cqi_action_id IS NULL THEN 0 ELSE 1 END) = 1'])
table('cqi_verification','Efektivitas dibanding capaian periode berikutnya','cqi_id:@cqi followup_achievement_id:@achievement evidence_id:@evidence verifier_id:@app_user result:s note:s verified_at:t')
table('approval','Workflow formal dengan target FK eksplisit','curriculum_id:@curriculum? rps_id:@rps? cqi_id:@cqi? submitted_by:@app_user reviewer_id:@app_user from_status:s to_status:s comment:s decided_at:t',check=['submitted_by != reviewer_id','(CASE WHEN curriculum_id IS NULL THEN 0 ELSE 1 END + CASE WHEN rps_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cqi_id IS NULL THEN 0 ELSE 1 END) = 1'])
table('ai_prompt','Template AI versi, tanpa rahasia','feature:s version:i instruction:s',unique=[('feature','version')])
table('ai_suggestion','Usulan AI dan keputusan manusia; bukan data akademik resmi','prompt_id:@ai_prompt requested_by:@app_user provider:s model_id:s input_id:@json_document output_id:@json_document decision:s decided_by:@app_user? requested_at:t decided_at:t? applied_at:t?',check=["(decision = 'Pending' AND decided_by IS NULL AND decided_at IS NULL AND applied_at IS NULL) OR (decision IN ('Accepted','Edited','Rejected') AND decided_by IS NOT NULL AND decided_at IS NOT NULL)","applied_at IS NULL OR decision IN ('Accepted','Edited')"])
table('ai_context_ref','Konteks AI terhubung melalui FK, bukan daftar ID dalam teks','suggestion_id:@ai_suggestion cpl_id:@cpl? cpmk_id:@cpmk? assessment_id:@assessment? rps_id:@rps? cqi_id:@cqi?',check=['(CASE WHEN cpl_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cpmk_id IS NULL THEN 0 ELSE 1 END + CASE WHEN assessment_id IS NULL THEN 0 ELSE 1 END + CASE WHEN rps_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cqi_id IS NULL THEN 0 ELSE 1 END) = 1'])
table('ai_usage','Pemakaian simulasi; bukan tarif provider aktual','suggestion_id:@ai_suggestion input_tokens:i output_tokens:i cost_usd:n status:s',check=['input_tokens >= 0 AND output_tokens >= 0 AND cost_usd >= 0'])
table('audit_log','Peristiwa domain dengan before/after JSON terpisah','actor_id:@app_user action:s curriculum_id:@curriculum? rps_id:@rps? score_id:@score? cqi_id:@cqi? ai_suggestion_id:@ai_suggestion? formula_id:@formula_policy? snapshot_id:@json_document timestamp:t',check=['(CASE WHEN curriculum_id IS NULL THEN 0 ELSE 1 END + CASE WHEN rps_id IS NULL THEN 0 ELSE 1 END + CASE WHEN score_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cqi_id IS NULL THEN 0 ELSE 1 END + CASE WHEN ai_suggestion_id IS NULL THEN 0 ELSE 1 END + CASE WHEN formula_id IS NULL THEN 0 ELSE 1 END) = 1'])
table('job_run','Riwayat hasil job; bukan salinan antrean Redis','requested_by:@app_user class_id:@class_section? type:s status:s attempts:i result_run_id:@calculation_run? error_code:s? started_at:t completed_at:t?')

from datetime import date,timedelta
# Deterministic synthetic snapshot; no real personal or institutional records.
SNAPSHOT=date(2026,9,15)
for folder in ['csv','json','evidence','docs']:
    for p in (ROOT/folder).glob('*'):
        if p.is_file():p.unlink()
def stamp(d):return str(d)+'T09:00:00Z'
add('program','PRG01','IF','Informatika — Simulasi OBE 25 SKS')
for i,name in enumerate(['Kaprodi Demo','Dosen Demo','GPM Demo','Dosen Wali Demo'],1):add('app_user',f'U0{i}',name,f'u{i}@example.invalid','Active')
for i,name in enumerate(['Kaprodi','Dosen Pengampu','GPM','Dosen Wali','Mahasiswa'],1):add('role',f'ROLE{i}',name.upper().replace(' ','_'),name)
for i in range(1,5):add('user_role',f'UR{i}',f'U0{i}',f'ROLE{i}','PRG01')
add('session','SES01','U02',H('DUMMY-REVOKED-TOKEN'),'2020-08-01T00:00:00Z','2020-07-31T00:00:00Z')
for y in range(2020,2027):
    for sem in (1,2):
        start=date(y,8,1) if sem==1 else date(y+1,2,1)
        end=date(y+1,1,31) if sem==1 else date(y+1,7,31)
        add('period',f'P{(y-2020)*2+sem}',f'{y}/{y+1} '+('GANJIL' if sem==1 else 'GENAP'),str(start),str(end),stamp(end) if end<SNAPSHOT else None)
for c,y in [(1,2020),(2,2024)]:
    cur=f'CUR{c}';add('curriculum',cur,'PRG01',f'KUR-{y}',1,'Approved','U01',f'{y}-07-01T09:00:00Z')
    for j,txt in enumerate(['Pengembang sistem komputasi','Analis data dan solusi digital'],1):add('graduate_profile',f'PL{(c-1)*2+j}',cur,f'PL-{j:02}',txt)
    for j,txt in enumerate(['Menganalisis kebutuhan dan data','Mengevaluasi solusi berdasarkan bukti','Merancang solusi komputasi yang bertanggung jawab'],1):
        n=(c-1)*3+j;add('cpl',f'CPL{n}',cur,f'CPL-{j:02}',txt,1,'Active','U01')
        add('cpl_profile_map',f'PLMAP{n}',f'CPL{n}',f'PL{(c-1)*2+(2 if j==2 else 1)}','Kompetensi terukur profil lulusan')
    for j,txt in enumerate(['Dasar komputasi','Rekayasa sistem','Data dan kecerdasan buatan'],1):add('knowledge_area',f'BK{(c-1)*3+j}',cur,f'BK-{j:02}',txt)
    add('approval',f'APCUR{c}',curriculum_id=cur,submitted_by='U02',reviewer_id='U01',from_status='Submitted',to_status='Approved',comment='Kurikulum simulasi 25 SKS disetujui',decided_at=f'{y}-07-01T09:00:00Z')
names=['Pemrograman','Struktur Data','Basis Data','Rekayasa Perangkat Lunak','Pembelajaran Mesin','Jaringan Komputer','Internet of Things','Visualisasi Data','Etika Profesi','Proyek Integrasi']
# Profil nilai sintetis dibuat deterministik, tetapi tidak seragam. Variasi ini
# sengaja datang dari empat dimensi yang memang ada pada data OBE: mahasiswa,
# mata kuliah, angkatan, dan jenis CPMK. Dengan begitu radar dapat dipakai untuk
# menguji filter dan agregasi, bukan selalu membentuk 80/80/80.
analysis_course_bias=[0,3,-2,2,-3,1,-1,4,-2,0]
project_course_bias=[2,-3,4,-1,0,-2,3,-4,1,2]
analysis_cohort_trend=[-3,-1,1,0,3,5,2]
project_cohort_trend=[0,9,2,4,1,5,3]
# Setiap CPL menerima total bobot CPMK tepat 1. CPL-01 lebih menekankan
# analisis, CPL-02 menyeimbangkan analisis/proyek, dan CPL-03 menekankan proyek.
cpl_cpmk_weights={1:(.9,.1),2:(.55,.45),3:(.1,.9)}
for m,name in enumerate(names,1):
    add('course',f'MK{m}','PRG01',f'IF{m:03}',name,3 if m<=5 else 2)
    for j in (1,2):add('cpmk',f'CP{m}-{j}',f'MK{m}',f'CPMK-{j}',('Menganalisis prinsip ' if j==1 else 'Menghasilkan dan mengevaluasi solusi ')+name,'Cognitive',4 if j==1 else 6,1,'Active')
    for c in (1,2):
        cc=f'CC{c}-{m}';add('curriculum_course',cc,f'CUR{c}',f'MK{m}',1 if m<=5 else 2)
        add('course_knowledge_map',f'CK{c}-{m}',cc,f'BK{(c-1)*3+(m-1)%3+1}')
        for j in (1,2,3):add('course_cpl_map',f'MKCPL{c}-{m}-{j}',cc,f'CPL{(c-1)*3+j}',.1,1,'Approved','Sepuluh MK berkontribusi sama pada CPL; bobot dinormalisasi pada capaian kelas')
for y in range(2020,2027):
    c=1 if y<=2023 else 2;co=f'COH{y-2019}'
    add('cohort',co,'PRG01',f'CUR{c}',y,'Completed' if y<2026 else 'Active')
    for j in range(1,11):
        n=(y-2020)*10+j;sid=f'S{n:03}';uid=f'US{n:03}'
        add('app_user',uid,f'Mahasiswa Demo {y}-{j:02}',f'mhs{y}{j:02}@example.invalid','Active')
        add('user_role',f'URS{n}',uid,'ROLE5','PRG01')
        add('student',sid,uid,co,f'{y}IF{j:03}','Graduated' if y<2026 else 'Active')
        add('student_advisor',f'ADV{n}',sid,'U04',f'{y}-08-01',f'{y+1}-07-31' if y<2026 else None)
payloads={'formula':{},'ai_input':{},'ai_output':{},'audit':{}}
def document(id,kind,body):
    payloads[kind][id]=body;add('json_document',id,kind,f'json/{kind}.json',id,H(J(body)));return id
fp=document('JSONF1','formula',{'threshold':70,'target_percent':75,'missing_score_rule':'ExcludeIncompleteStudentOutcome','draft_rule':'ExcludeDraft','graduation_min_score':60,'graduation_credits':25,'score_normalization':'100 * raw_score / max_score','cpmk':'Weighted mean of mapped assessments; normalize course_weight * mapping_weight','cpl':'Weighted mean of mapped CPMK; normalize course_cpl_contribution * cpmk_cpl_contribution','class':'100 * students meeting threshold / valid students','validity':'All mapped assessments must have latest attempt Released; otherwise exclude entire student-outcome','note':'Synthetic two-semester curriculum; not a statutory degree requirement.'})
add('formula_policy','F1','PRG01','WEIGHTED-ATTAINMENT',1,70,75,'ExcludeIncompleteStudentOutcome','ExcludeDraft',fp,'2020-07-01')
def evidence(id,path,body,when,**kw):
    content=(body+'\n').encode();(ROOT/path).write_bytes(content)
    add('evidence',id,storage_key=path,filename=Path(path).name,mime_type='text/plain',sha256=H(content),size_bytes=len(content),uploaded_by='U02',uploaded_at=when,visibility='Internal',**kw)
for y in range(2020,2027):
    c=1 if y<=2023 else 2
    for sem in (1,2):
        p=f'P{(y-2020)*2+sem}';start=date.fromisoformat(obj('period',p)['starts_on'])
        for j in (1,2,3):add('outcome_target',f'T{p}CPL{(c-1)*3+j}',p,f'CPL{(c-1)*3+j}',None,'F1',75,70,'U01',stamp(min(start-timedelta(days=10),SNAPSHOT-timedelta(days=1))))
        for m in (range(1,6) if sem==1 else range(6,11)):
            for j in (1,2):add('outcome_target',f'T{p}CP{m}-{j}',p,None,f'CP{m}-{j}','F1',75,70,'U01',stamp(min(start-timedelta(days=10),SNAPSHOT-timedelta(days=1))))
    for m,name in enumerate(names,1):
        k=(y-2020)*10+m;cl=f'K{k}';rps=f'RPS{k}';sem=1 if m<=5 else 2;p=f'P{(y-2020)*2+sem}'
        start=date.fromisoformat(obj('period',p)['starts_on']);end=date.fromisoformat(obj('period',p)['ends_on']);future=start>SNAPSHOT;done=end<SNAPSHOT
        add('class_section',cl,f'CC{c}-{m}',f'COH{y-2019}',p,f'{y}-IF{m:03}-A','Regular','Completed' if done else ('Planned' if future else 'Active'))
        add('teaching_assignment',f'TA{k}',cl,'U02','Coordinator')
        add('rps',rps,cl,1,f'RPS {name} {y}/{y+1}','Draft' if future else 'Verified','U02',None if future else stamp(start-timedelta(days=8)),None if future else 'U03',None if future else stamp(start-timedelta(days=5)))
        if not future:
            evidence(f'EV-RPS{k}',f'evidence/rps_{k}.txt',f'Bukti RPS sintetis {rps}: {name}; 16 pertemuan; bobot 0.2/0.2/0.6.',stamp(start-timedelta(days=4)),rps_id=rps)
            add('approval',f'APRPS{k}',rps_id=rps,submitted_by='U02',reviewer_id='U03',from_status='Submitted',to_status='Verified',comment='Mapping, asesmen dan rubrik diperiksa',decided_at=stamp(start-timedelta(days=5)))
        for j in (1,2):
            rc=f'RC{k}-{j}';add('rps_cpmk',rc,rps,f'CP{m}-{j}')
            for z in (1,2):add('sub_cpmk',f'SUB{k}-{j}-{z}',rc,f'SUB-{j}-{z}',f'{name}: '+('menjelaskan konsep' if z==1 else 'menerapkan pada kasus'),'Cognitive',3+z)
        for cpl_no,(analysis_weight,project_weight) in cpl_cpmk_weights.items():
            for rc,weight in ((1,analysis_weight),(2,project_weight)):
                add('cpmk_cpl_map',f'CM{k}-{cpl_no}-{rc}',f'RC{k}-{rc}',f'MKCPL{c}-{m}-{cpl_no}',weight,'Pemetaan kompetensi per RPS; total bobot CPMK ke CPL = 1','Approved')
        for week in range(1,17):
            mid=f'ME{k}-{week}';add('rps_meeting',mid,rps,week,f'{name}: tahap {week}', 'Praktik dan diskusi',150 if m<=5 else 100)
            add('meeting_sub_cpmk',f'MS{k}-{week}',mid,f'SUB{k}-{1 if week<=8 else 2}-{1 if (week-1)%8<4 else 2}')
            add('learning_material',f'LM{k}-{week}',mid,f'Modul {name} {week}','Materi sintetis internal untuk demonstrasi')
        for a,w,week,label in [(1,.2,4,'Tugas'),(2,.2,8,'UTS'),(3,.6,16,'Proyek/UAS')]:
            ass=f'AS{k}-{a}';rub=f'RUB{k}-{a}';due=stamp(start+timedelta(weeks=week-1))
            add('assessment',ass,rps,f'A{a}',f'{label} {name}','Project' if a==3 else 'Test',w,100,'Draft' if future else 'Published',due)
            add('assessment_cpmk_map',f'AM{k}-{a}',ass,f'RC{k}-{1 if a<3 else 2}',1)
            add('meeting_assessment',f'MA{k}-{a}',f'ME{k}-{week}',ass)
            add('rubric',rub,ass,1,f'Rubrik {label}','Draft' if future else 'Published')
            for z,maxp in [(1,60),(2,40)]:
                ri=f'RI{k}-{a}-{z}';add('rubric_item',ri,rub,'Ketepatan' if z==1 else 'Penalaran',maxp)
                for lev,low,high,desc in [(1,0,.49,'Perlu perbaikan'),(2,.5,.69,'Dasar'),(3,.7,.84,'Baik'),(4,.85,1,'Sangat baik')]:add('rubric_level',f'RL{k}-{a}-{z}-{lev}',ri,lev,desc,[0,round(maxp*.5,2),round(maxp*.7,2),round(maxp*.85,2)][lev-1],[round(maxp*.5-.01,2),round(maxp*.7-.01,2),round(maxp*.85-.01,2),maxp][lev-1])
        for j in range(1,11):
            n=(y-2020)*10+j;sid=f'S{n:03}';en=f'EN{k}-{sid}';add('enrollment',en,cl,sid,'Completed' if done else 'Enrolled')
            cohort_index=y-2020
            # Minimum 60 menjaga seluruh mahasiswa berstatus Graduated tetap
            # lulus MK, sambil tetap menyediakan nilai di bawah threshold OBE 70.
            analysis_score=max(60,min(96,100-j*4+analysis_cohort_trend[cohort_index]+analysis_course_bias[m-1]))
            project_score=max(60,min(96,92-j*4+project_cohort_trend[cohort_index]+project_course_bias[m-1]))
            for a in ((1,2,3) if done else (() if future else (1,))):
                # A1 dan A2 sama-sama mengukur CPMK analisis; reratanya tepat
                # analysis_score. A3 mengukur CPMK proyek/desain.
                value=analysis_score+1 if a==1 else analysis_score-1 if a==2 else project_score
                sc=f'SC{k}-{sid}-{a}';add('score',sc,en,f'AS{k}-{a}',1,value,value,'Released' if done else 'Draft','U02',stamp(start+timedelta(weeks=(4 if a==1 else 8 if a==2 else 16))) if done else None)
                for z,ratio in [(1,.6),(2,.4)]:add('rubric_score',f'RS{k}-{sid}-{a}-{z}',sc,f'RI{k}-{a}-{z}',round(value*ratio,2),'Penilaian dummy sesuai rubrik')
        if done:
            run=f'RUN{k}';when=stamp(end-timedelta(days=1));released=[s for s in tables['score'] if s['assessment_id'] in [f'AS{k}-{a}' for a in (1,2,3)]]
            add('calculation_run',run,cl,'F1',when,when,'Completed',H(J(released)))
            targets=[
                (f'CP{m}-1',[(1,None,.5),(2,None,.5)]),
                (f'CP{m}-2',[(3,None,1)]),
            ]
            for cpl_no,(analysis_weight,project_weight) in cpl_cpmk_weights.items():
                targets.append((f'CPL{(c-1)*3+cpl_no}',[
                    (1,f'CM{k}-{cpl_no}-1',analysis_weight/2),
                    (2,f'CM{k}-{cpl_no}-1',analysis_weight/2),
                    (3,f'CM{k}-{cpl_no}-2',project_weight),
                ]))
            for targetkey,source_specs in targets:
                target=f'T{p}{targetkey}';members=[]
                for j in range(1,11):
                    sid=f'S{(y-2020)*10+j:03}';aid=f'ACH{k}{targetkey}{sid}'
                    sources=[(a,obj('score',f'SC{k}-{sid}-{a}'),cm,coefficient) for a,cm,coefficient in source_specs]
                    value=sum(score['raw_score']*coefficient for _,score,_,coefficient in sources)
                    add('achievement',aid,run,target,'Student',sid,value,70,'score_0_100',1,int(value>=70),'Achieved' if value>=70 else 'Not Achieved');members.append(aid)
                    for a,score,cm,coefficient in sources:add('achievement_source',f'SRC{aid}-{a}',aid,score['id'],f'AM{k}-{a}',cm,coefficient,score['raw_score'])
                count=sum(obj('achievement',id)['value']>=70 for id in members);aid=f'ACH{k}{targetkey}CLASS'
                add('achievement',aid,run,target,'Class',None,count*10,75,'percent_students',10,count,'Achieved' if count>=8 else 'Not Achieved')
                for j,id in enumerate(members,1):add('achievement_member',f'MEM{aid}-{j}',aid,id)
            add('job_run',f'JOB{k}','U02',cl,'CalculateAchievement','Completed',1,run,None,when,when)
for i,key in [(1,'CPL3'),(2,'CP1-2')]:
    add('cqi',f'CQI{i}',f'ACH1{key}CLASS',f'CQI-2020-{i}',f'Capaian {key} 60% di bawah target 75%','Latihan proyek belum memadai','Improve','U02','2021-08-01','Closed','2021-02-01T09:00:00Z','2022-02-05T09:00:00Z')
    add('cqi_action',f'ACT{i}',f'CQI{i}','Menambahkan latihan bertahap dan umpan balik proyek','U02','2021-08-01','Completed','Catatan implementasi dan perbandingan capaian','2021-07-20T09:00:00Z')
    evidence(f'EV-ACT{i}',f'evidence/cqi_action_{i}.txt','Bukti dummy: latihan diterapkan Juli 2021. Capaian kelas angkatan 2020:60%; angkatan 2021:80%. Perbandingan antarangkatan bukan bukti kausal atau pelacakan mahasiswa yang sama.','2022-02-02T09:00:00Z',cqi_action_id=f'ACT{i}')
    add('cqi_verification',f'VER{i}',f'CQI{i}',f'ACH11{key}CLASS',f'EV-ACT{i}','U03','Effective','Target tercapai pada kelas periode berikut; perbandingan antarangkatan','2022-02-04T09:00:00Z')
    add('approval',f'APCQI{i}',cqi_id=f'CQI{i}',submitted_by='U02',reviewer_id='U03',from_status='Open',to_status='Closed',comment='Bukti dan capaian tindak lanjut diverifikasi',decided_at='2022-02-05T09:00:00Z')
# Setiap gap kelas lain diberi finding CQI Open. Ini menjaga traceability tanpa
# mengarang bukti efektivitas atau menutup tindak lanjut yang belum diverifikasi.
covered_gap_ids={row['achievement_id'] for row in tables['cqi']}
for achievement in [row for row in tables['achievement'] if row['scope']=='Class' and row['status']=='Not Achieved']:
    if achievement['id'] in covered_gap_ids:continue
    run=obj('calculation_run',achievement['run_id']);target=obj('outcome_target',achievement['target_id'])
    outcome_id=target['cpl_id'] or target['cpmk_id']
    suffix=achievement['id'].replace('ACH','',1)
    add('cqi',f'CQI-GAP-{suffix}',achievement['id'],f'GAP-{suffix}',f'Capaian {outcome_id} {achievement["value"]:.0f}% di bawah target {achievement["target"]:.0f}%','Perlu analisis dosen dan GPM berdasarkan bukti asesmen','Improve','U02',str(date.fromisoformat(obj('period',target['period_id'])['ends_on'])+timedelta(days=90)),'Open',run['completed_at'],None)
add('ai_prompt','PROMPT1','RPSReview',1,'Tinjau keselarasan RPS; hasil adalah usulan yang wajib ditinjau manusia.')
for i,decision in enumerate(['Accepted','Edited','Rejected','Pending'],1):
    inp=document(f'AIN{i}','ai_input',{'rps_id':'RPS61','task':'Review keselarasan RPS','synthetic':True})
    out=document(f'AOUT{i}','ai_output',{'recommendations':[{'text':'Tambahkan contoh kasus dan kriteria evaluasi terukur.','rationale':'Meningkatkan keselarasan tugas dengan CPMK.'}],'synthetic':True})
    add('ai_suggestion',f'AI{i}','PROMPT1','U02','Dummy','offline-simulation',inp,out,decision,None if decision=='Pending' else 'U02','2026-07-20T09:00:00Z',None if decision=='Pending' else '2026-07-21T09:00:00Z',None)
    add('ai_context_ref',f'AIC{i}',suggestion_id=f'AI{i}',rps_id='RPS61');add('ai_usage',f'AIUSE{i}',f'AI{i}',120,80,0,'Completed')
    snap=document(f'AUDJSON{i}','audit',{'before':{'decision':'Pending'},'after':{'decision':decision},'note':'Simulasi review; belum diterapkan otomatis'})
    add('audit_log',f'AUD{i}',actor_id='U02',action='RequestAI' if decision=='Pending' else 'ReviewAI',ai_suggestion_id=f'AI{i}',snapshot_id=snap,timestamp='2026-07-20T09:00:00Z' if decision=='Pending' else '2026-07-21T09:00:00Z')
for kind,body in payloads.items():writejson(f'json/{kind}.json',body)
# Cache lookups for comprehensive validation.
indexes={t:{r['id']:r for r in rows} for t,rows in tables.items()}
def obj(t,id):return indexes[t][id]

# Order the graph, including self references (parents occur before members where needed).
order=[]
while len(order)<len(meta):
    ready=[t for t in meta if t not in order and all(ref is None or ref==t or ref in order for _,_,_,ref in meta[t])]
    assert ready,'Cycle in table graph';order.extend(ready)
def ddl(t,pg=True):
    lines=[]
    for col,typ,nullable,ref in meta[t]:
        s=f'"{col}" {typ}'+(' PRIMARY KEY' if col=='id' else ('' if nullable else ' NOT NULL'))
        if ref:s+=f' REFERENCES "{ref}"("id") ON DELETE RESTRICT'
        lines.append(s)
    if t=='json_document' and pg:lines.append('"body" JSONB')
    lines += ['UNIQUE ('+', '.join('"'+c+'"' for c in cs)+')' for cs in uniques[t]]
    lines += ['CHECK ('+c+')' for c in checks[t]]
    return 'CREATE TABLE "'+t+'" (\n  '+',\n  '.join(lines)+'\n);'
schema='-- PostgreSQL logical prototype schema, isolated obe_dummy namespace.\nCREATE SCHEMA IF NOT EXISTS obe_dummy;\nSET search_path TO obe_dummy;\n\n'+'\n\n'.join(ddl(t) for t in order)+'\n'
for t in order:
    for col,_,_,ref in meta[t]:
        if ref:schema+=f'CREATE INDEX "ix_{t}_{col}" ON "{t}"("{col}");\n'
(ROOT/'sql/schema.sql').write_text(schema)
for t in order:
    with (ROOT/'csv'/f'{t}.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=[x[0] for x in meta[t]],lineterminator='\n');w.writeheader();w.writerows(tables[t])
def lit(v):
    if v is None:return 'NULL'
    if isinstance(v,(float,int)):return str(v)
    return "'"+str(v).replace("'","''")+"'"
seed=['-- Generated equivalent of all CSV rows, excludes JSON bodies (next script).','SET search_path TO obe_dummy;']
for t in order:
    cols=[x[0] for x in meta[t]]
    seed.append('INSERT INTO "'+t+'" ('+','.join('"'+c+'"' for c in cols)+') VALUES\n'+',\n'.join('('+','.join(lit(r[c]) for c in cols)+')' for r in tables[t])+';')
(ROOT/'sql/seed.sql').write_text('\n'.join(seed)+'\n')
json_sql=['SET search_path TO obe_dummy;']
for r in tables['json_document']:json_sql.append('UPDATE json_document SET body = '+lit(J(payloads[r['kind']][r['json_key']]))+'::jsonb WHERE id = '+lit(r['id'])+';')
json_sql.append('ALTER TABLE json_document ALTER COLUMN body SET NOT NULL;')
(ROOT/'sql/load_json.sql').write_text('\n'.join(json_sql)+'\n')
copy=['\\set ON_ERROR_STOP on','BEGIN;','\\i sql/schema.sql']
for t in order:copy.append('\\copy obe_dummy."'+t+'" ('+','.join('"'+c[0]+'"' for c in meta[t])+') FROM '+"'csv/"+t+".csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8', NULL '')")
copy+=['\\i sql/load_json.sql','COMMIT;']
(ROOT/'import_csv.psql').write_text('\n'.join(copy)+'\n')
(ROOT/'import_seed.psql').write_text('\\set ON_ERROR_STOP on\nBEGIN;\n\\i sql/schema.sql\n\\i sql/seed.sql\n\\i sql/load_json.sql\nCOMMIT;\n')

manifest=[]; dictionary=[]; relationships=[]
for i,t in enumerate(order,1):
    manifest.append({'import_order':i,'table':t,'file':f'csv/{t}.csv','rows':len(tables[t]),'description':descriptions[t]})
    for col,typ,nullable,ref in meta[t]:
        dictionary.append({'table':t,'column':col,'sql_type':typ,'nullable':str(nullable).lower(),'primary_key':str(col=='id').lower(),'references':ref+'.id' if ref else '', 'meaning':('ID stabil '+t if col=='id' else ('Referensi '+ref if ref else col.replace('_',' ')))})
        if ref:relationships.append({'parent_table':ref,'parent_key':'id','child_table':t,'child_key':col,'cardinality':'1:N','optional':str(nullable).lower(),'on_delete':'RESTRICT'})
for file,rows in [('table_manifest',manifest),('data_dictionary',dictionary),('relationships',relationships)]:
    with (ROOT/'docs'/f'{file}.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
writejson('docs/schema_metadata.json',{'tables':meta,'checks':checks,'uniques':uniques,'import_order':order})

# Verify actual exported CSVs against relational constraints, then business rules.
db=sqlite3.connect(':memory:');db.execute('PRAGMA foreign_keys=ON')
data={}
for t in order:
    db.execute(ddl(t,False))
    with (ROOT/'csv'/f'{t}.csv').open() as f:data[t]=list(csv.DictReader(f))
    for r in data[t]:
        vals=[None if r[c]=='' else r[c] for c,_,_,_ in meta[t]]
        db.execute('INSERT INTO "'+t+'" VALUES ('+','.join('?' for _ in vals)+')',vals)
assert db.execute('PRAGMA foreign_key_check').fetchall()==[]
report=[]
def test(name,condition):assert condition,name;report.append({'check':name,'status':'PASS'})
test('CSV round-trip: PK, FK, NOT NULL, UNIQUE dan CHECK',True)
test('Bobot assessment per RPS = 1',all(abs(sum(a['course_weight'] for a in tables['assessment'] if a['rps_id']==r['id'])-1)<1e-9 for r in tables['rps']))
test('16 pertemuan per RPS',all(sum(m['rps_id']==r['id'] for m in tables['rps_meeting'])==16 for r in tables['rps']))
for rc in tables['rps_cpmk']:
    assert any(m['rps_cpmk_id']==rc['id'] for m in tables['cpmk_cpl_map'])
    assert any(m['rps_cpmk_id']==rc['id'] for m in tables['assessment_cpmk_map'])
for ass in tables['assessment']:
    assert abs(sum(m['weight'] for m in tables['assessment_cpmk_map'] if m['assessment_id']==ass['id'])-1)<1e-9
    rub=next(r for r in tables['rubric'] if r['assessment_id']==ass['id'])
    assert sum(i['max_score'] for i in tables['rubric_item'] if i['rubric_id']==rub['id'])==ass['max_score']
test('RPS Verified memiliki rantai mapping, assessment dan rubrik lengkap',True)
for ach in tables['achievement']:
    if ach['scope']!='Student':continue
    target=obj('outcome_target',ach['target_id']);cl=obj('calculation_run',ach['run_id'])['class_id']
    rps=next(r for r in tables['rps'] if r['class_id']==cl)
    source=[r for r in tables['achievement_source'] if r['achievement_id']==ach['id']]
    expected={}
    cms=[m for m in tables['cpmk_cpl_map'] if obj('rps_cpmk',m['rps_cpmk_id'])['rps_id']==rps['id'] and obj('course_cpl_map',m['course_cpl_map_id'])['cpl_id']==target['cpl_id']] if target['cpl_id'] else []
    paths=[(m['rps_cpmk_id'],m['contribution']*obj('course_cpl_map',m['course_cpl_map_id'])['contribution']) for m in cms] if cms else [(next(rc['id'] for rc in tables['rps_cpmk'] if rc['rps_id']==rps['id'] and rc['cpmk_id']==target['cpmk_id']),1)]
    path_total=sum(w for _,w in paths)
    for rcid,contrib in paths:
        maps=[m for m in tables['assessment_cpmk_map'] if m['rps_cpmk_id']==rcid]
        total=sum(obj('assessment',m['assessment_id'])['course_weight']*m['weight'] for m in maps)
        for m in maps:expected[m['id']]=obj('assessment',m['assessment_id'])['course_weight']*m['weight']/total*contrib/path_total
    assert {s['assessment_map_id'] for s in source}==set(expected)
    assert all(abs(s['coefficient']-expected[s['assessment_map_id']])<1e-9 for s in source)
test('Koefisien source direkonstruksi independen dari bobot assessment dan kontribusi CPL',True)
for sc in tables['score']:
    en=obj('enrollment',sc['enrollment_id']);a=obj('assessment',sc['assessment_id']);rps=obj('rps',a['rps_id'])
    assert en['class_id']==rps['class_id']
    assert abs(sum(r['points'] for r in tables['rubric_score'] if r['score_id']==sc['id'])-sc['raw_score'])<1e-9
    assert 0<=sc['raw_score']<=a['max_score']
test('Nilai, rubrik, enrollment dan kelas konsisten',True)
for r in tables['rubric_score']:
    item=obj('rubric_item',r['rubric_item_id']); rub=obj('rubric',item['rubric_id'])
    assert rub['assessment_id']==obj('score',r['score_id'])['assessment_id'] and r['points']<=item['max_score']
test('Rubric score mengacu pada rubric assessment yang benar',True)
for ach in tables['achievement']:
    target=obj('outcome_target',ach['target_id']);run=obj('calculation_run',ach['run_id']);cl=obj('class_section',run['class_id'])
    assert target['period_id']==cl['period_id']
    assert target['set_at']<run['started_at']
    if ach['scope']=='Student':
        src=[r for r in tables['achievement_source'] if r['achievement_id']==ach['id']]
        assert src and abs(sum(x['coefficient'] for x in src)-1)<1e-9
        recalc=0
        for sr in src:
            sc=obj('score',sr['score_id']);en=obj('enrollment',sc['enrollment_id']);ass=obj('assessment',sc['assessment_id']);am=obj('assessment_cpmk_map',sr['assessment_map_id']);rc=obj('rps_cpmk',am['rps_cpmk_id'])
            assert sc['status']=='Released' and en['student_id']==ach['student_id'] and en['class_id']==run['class_id']
            assert am['assessment_id']==ass['id'] and rc['rps_id']==ass['rps_id']
            if target['cpl_id']:
                cm=obj('cpmk_cpl_map',sr['cpmk_cpl_map_id']);mc=obj('course_cpl_map',cm['course_cpl_map_id'])
                assert cm['rps_cpmk_id']==rc['id'] and mc['cpl_id']==target['cpl_id']
            else:assert rc['cpmk_id']==target['cpmk_id'] and sr['cpmk_cpl_map_id'] is None
            recalc+=100*sc['raw_score']/ass['max_score']*sr['coefficient']
        assert abs(recalc-ach['value'])<1e-9
    else:
        members=[obj('achievement',m['member_id']) for m in tables['achievement_member'] if m['achievement_id']==ach['id']]
        assert len({m['student_id'] for m in members})==len(members)==10
        assert all(m['run_id']==ach['run_id'] and m['target_id']==ach['target_id'] and m['scope']=='Student' for m in members)
        count=sum(m['value']>=target['threshold'] for m in members)
        assert count==ach['attained_count'] and 100*count/len(members)==ach['value']
    assert ach['status']==('Achieved' if ach['value']>=ach['target'] else 'Not Achieved')
test('Seluruh capaian dihitung ulang dari score dan mapping serta cohort tanpa double-count',True)
test('CPL-03: 60% kemudian 80%, masing-masing 10 mahasiswa',obj('achievement','ACH1CPL3CLASS')['value']==60 and obj('achievement','ACH11CPL3CLASS')['value']==80)
test('Nilai draft angkatan 2026 dikecualikan',not any(obj('enrollment',obj('score',r['score_id'])['enrollment_id'])['student_id']in {f'S{i:03}' for i in range(61,71)} for r in tables['achievement_source']))
for e in tables['evidence']:assert H((ROOT/e['storage_key']).read_bytes())==e['sha256']
test('Seluruh file evidence hadir dengan checksum sesuai',True)
for j in tables['json_document']:assert H(J(json.loads((ROOT/j['json_file']).read_text())[j['json_key']]))==j['sha256']
test('Seluruh referensi JSON dan hash valid',True)
for c in tables['cqi']:
    if c['status']=='Closed':
        v=next(v for v in tables['cqi_verification'] if v['cqi_id']==c['id'])
        assert v['result']=='Effective' and v['verifier_id']!=c['owner_id'] and v['verified_at']<=c['closed_at']
        assert obj('achievement',v['followup_achievement_id'])['status']=='Achieved'
        assert obj('evidence',v['evidence_id'])['uploaded_at']<v['verified_at']
test('CQI Closed memiliki bukti implementasi dan verifikasi independen',True)
test('Setiap gap capaian kelas memiliki disposition CQI',all(any(c['achievement_id']==a['id'] for c in tables['cqi']) for a in tables['achievement'] if a['scope']=='Class' and a['status']=='Not Achieved'))
test('Keputusan AI Pending/Accepted/Edited/Rejected tersedia',set(a['decision'] for a in tables['ai_suggestion'])=={'Pending','Accepted','Edited','Rejected'})


expected={'program':1,'period':14,'curriculum':2,'course':10,'cohort':7,'graduate_profile':4,'cpl':6,'knowledge_area':6,'student':70}
for t,n in expected.items():test(f'Jumlah {t} = {n}',len(tables[t])==n)
for cur in tables['curriculum']:
    cid=cur['id']
    for t,n in [('graduate_profile',2),('cpl',3),('knowledge_area',3)]:test(f"{cid}: {n} {t}",sum(r['curriculum_id']==cid for r in tables[t])==n)
    test(f'{cid}: 10 MK, 25 SKS',len([r for r in tables['curriculum_course'] if r['curriculum_id']==cid])==10 and sum(obj('course',r['course_id'])['credits'] for r in tables['curriculum_course'] if r['curriculum_id']==cid)==25)
for co in tables['cohort']:test(co['id']+': 10 mahasiswa',sum(r['cohort_id']==co['id'] for r in tables['student'])==10)
for e in tables['enrollment']:
    cl=obj('class_section',e['class_id']);st=obj('student',e['student_id']);co=obj('cohort',st['cohort_id']);cc=obj('curriculum_course',cl['curriculum_course_id'])
    assert cl['cohort_id']==st['cohort_id'] and cc['curriculum_id']==co['curriculum_id']
for cm in tables['course_cpl_map']:assert obj('curriculum_course',cm['curriculum_course_id'])['curriculum_id']==obj('cpl',cm['cpl_id'])['curriculum_id']
for cm in tables['course_knowledge_map']:assert obj('curriculum_course',cm['curriculum_course_id'])['curriculum_id']==obj('knowledge_area',cm['knowledge_area_id'])['curriculum_id']
test('Enrollment dan pemetaan tidak lintas kurikulum',True)
credits=[]
for st in tables['student']:
    passed=[]
    for en in tables['enrollment']:
        if en['student_id']!=st['id']:continue
        scores=[r for r in tables['score'] if r['enrollment_id']==en['id'] and r['status']=='Released']
        if len(scores)==3 and sum(r['raw_score']*obj('assessment',r['assessment_id'])['course_weight'] for r in scores)>=60:
            passed.append(obj('curriculum_course',obj('class_section',en['class_id'])['curriculum_course_id'])['course_id'])
    total=sum(obj('course',m)['credits'] for m in set(passed))
    assert total==(25 if st['status']=='Graduated' else 0)
    credits.append({'student_id':st['id'],'cohort':obj('cohort',st['cohort_id'])['entry_year'],'curriculum_id':obj('cohort',st['cohort_id'])['curriculum_id'],'status':st['status'],'passed_courses':len(set(passed)),'earned_credits':total,'required_credits':25})
with (ROOT/'docs/student_credit_summary.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(credits[0]));w.writeheader();w.writerows(credits)
test('60 lulusan masing-masing 25 SKS; 10 mahasiswa aktif belum punya nilai Released',True)
writejson('docs/validation_report.json',{'status':'PASS','snapshot':'2026-09-15','table_count':len(tables),'csv_data_rows':sum(map(len,tables.values())),'foreign_key_relations':len(relationships),'checks':report,'engine':'SQLite FK/constraints + independent Python calculations; PostgreSQL not executed'})
(ROOT/'docs/validation_report.md').write_text('# Validasi data\n\n'+'\n'.join('- PASS: '+r['check'] for r in report)+'\n')
(ROOT/'docs/model_notes.md').write_text('# Asumsi simulasi\n\nKurikulum 2020: angkatan 2020–2023. Kurikulum 2024: angkatan 2024–2026. Tiap kurikulum memiliki 2 PL, 3 CPL, 3 bahan kajian; 10 MK katalog bersama ditempatkan pada kedua kurikulum.\n\nProgram mini 25 SKS diselesaikan dalam dua semester: 5 MK x 3 SKS ganjil, 5 MK x 2 SKS genap. Ini kebutuhan simulasi, bukan persyaratan gelar S1 sebenarnya. Batas lulus MK 60; threshold capaian OBE 70 dan target kelas 75%, sehingga lulus MK tidak otomatis mencapai semua outcome.\n\nSnapshot 15 September 2026: 60 kelas selesai, 5 berjalan, 5 rencana; 60 mahasiswa lulus, 10 aktif. Nilai draft pada tugas pertama kelas berjalan tidak masuk capaian. Periode genap 2026/2027 belum memiliki nilai.\n\nCQI membandingkan MK1 angkatan 2020 (60%) dengan angkatan 2021 (80%): kelas berbeda, bukan klaim sebab-akibat. Semua identitas, bukti dan keluaran AI adalah dummy.\n')
(ROOT/'README.md').write_text('# Data dummy OBE\n\n55 CSV domain dengan PK/FK, payload JSON terpisah, SQL PostgreSQL, metadata dan bukti lokal. Lihat docs/table_manifest.csv untuk jumlah setiap tabel, docs/relationships.csv untuk FK, docs/model_notes.md untuk asumsi.\n\nRegenerasi deterministik: `python data/generate_dummy.py` dari root proyek. Generator juga memvalidasi CSV hasil ekspor. Django: ikuti TUTORIAL.md pada root proyek. PostgreSQL alternatif: jalankan import_csv.psql dari direktori data pada database kosong (schema obe_dummy).\n')
(ROOT/'docs/example_queries.sql').write_text('SELECT c.code, COUNT(cc.id) AS courses, SUM(m.credits) AS credits FROM curriculum c JOIN curriculum_course cc ON cc.curriculum_id=c.id JOIN course m ON m.id=cc.course_id GROUP BY c.code;\nSELECT co.entry_year, COUNT(s.id) AS students FROM cohort co JOIN student s ON s.cohort_id=co.id GROUP BY co.entry_year ORDER BY co.entry_year;\n')
print('PASS:',len(tables),'tables;',sum(map(len,tables.values())),'rows;',len(report),'checks')

(ROOT/"docs/ERD.md").write_text('# Relasi inti\n\n## Struktur dan RPS\n\n```mermaid\nerDiagram\n  curriculum ||--o{ cpl : defines\n  curriculum ||--o{ curriculum_course : includes\n  course ||--o{ curriculum_course : offered\n  curriculum_course ||--o{ class_section : opens\n  class_section ||--o{ rps : versions\n  rps ||--o{ rps_cpmk : selects\n  cpmk ||--o{ rps_cpmk : reused\n  rps_cpmk ||--o{ cpmk_cpl_map : maps\n  course_cpl_map ||--o{ cpmk_cpl_map : contributes\n  cpl ||--o{ course_cpl_map : measured\n```\n\n## Pengukuran dan tindak lanjut\n\n```mermaid\nerDiagram\n  enrollment ||--o{ score : receives\n  assessment ||--o{ score : measures\n  score ||--o{ achievement_source : evidence\n  achievement ||--o{ achievement_source : traces\n  achievement ||--o{ achievement_member : aggregates\n  achievement ||--o{ cqi : finds\n  cqi ||--o{ cqi_action : acts\n  cqi_action ||--o{ evidence : proves\n  cqi ||--o{ cqi_verification : verifies\n  achievement ||--o{ cqi_verification : follows_up\n```\n\nDaftar FK lengkap dan sifat nullable terdapat pada relationships.csv. Relasi achievement_member memiliki dua FK ke achievement: parent kelas dan member individu.\n',encoding="utf-8")
