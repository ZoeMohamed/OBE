-- Jalankan setelah import, schema eksplisit.
SET search_path TO obe_dummy;

-- Angka utama CPL-03 per periode.
SELECT p.code AS period, c.code AS cpl, a.value, a.target,
       a.attained_count, a.valid_count, a.status
FROM achievement a JOIN outcome_target t ON t.id=a.target_id
JOIN cpl c ON c.id=t.cpl_id JOIN period p ON p.id=t.period_id
WHERE a.scope='Class' AND c.code='CPL-03' ORDER BY p.starts_on;

-- Backward trace: CQI -> kelas -> individu -> score -> assessment -> CPMK -> CPL.
SELECT q.code AS cqi, agg.id AS aggregate_id, ind.student_id,
       c.code AS cpl, cp.code AS cpmk, ass.name AS assessment,
       sc.raw_score, src.coefficient, ind.value AS student_outcome
FROM cqi q JOIN achievement agg ON agg.id=q.achievement_id
JOIN achievement_member mem ON mem.achievement_id=agg.id
JOIN achievement ind ON ind.id=mem.member_id
JOIN achievement_source src ON src.achievement_id=ind.id
JOIN score sc ON sc.id=src.score_id
JOIN assessment ass ON ass.id=sc.assessment_id
JOIN assessment_cpmk_map am ON am.id=src.assessment_map_id
JOIN rps_cpmk rc ON rc.id=am.rps_cpmk_id
JOIN cpmk cp ON cp.id=rc.cpmk_id
LEFT JOIN cpmk_cpl_map cm ON cm.id=src.cpmk_cpl_map_id
LEFT JOIN course_cpl_map mc ON mc.id=cm.course_cpl_map_id
LEFT JOIN cpl c ON c.id=mc.cpl_id
WHERE q.id='CQI1' ORDER BY ind.student_id;

-- Recompute cohort from individual score sources (not stored aggregate value).
WITH individual AS (
 SELECT a.id,a.target_id,a.run_id,
        SUM(100.0*s.raw_score/x.max_score*z.coefficient) AS value
 FROM achievement a JOIN achievement_source z ON z.achievement_id=a.id
 JOIN score s ON s.id=z.score_id JOIN assessment x ON x.id=s.assessment_id
 WHERE a.scope='Student' AND s.status='Released'
 GROUP BY a.id,a.target_id,a.run_id
)
SELECT i.target_id,i.run_id,COUNT(*) AS valid_students,
       100.0*SUM(CASE WHEN i.value>=t.threshold THEN 1 ELSE 0 END)/COUNT(*) AS attained_pct
FROM individual i JOIN outcome_target t ON t.id=i.target_id
GROUP BY i.target_id,i.run_id ORDER BY i.run_id,i.target_id;

-- Contoh akses dosen wali: scope dari penugasan dan hanya nilai released.
SELECT s.nim,a.id,a.value,a.status FROM student_advisor sa
JOIN student s ON s.id=sa.student_id
JOIN achievement a ON a.student_id=s.id
WHERE sa.advisor_id='U04' AND sa.starts_on <= DATE '2026-07-25'
AND (sa.ends_on IS NULL OR sa.ends_on >= DATE '2026-07-25');

-- Hasil AI JSONB; tidak mengubah domain.
SELECT a.id,a.decision,j.body FROM ai_suggestion a
JOIN json_document j ON j.id=a.output_id;
