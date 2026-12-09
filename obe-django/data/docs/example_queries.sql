SELECT c.code, COUNT(cc.id) AS courses, SUM(m.credits) AS credits FROM curriculum c JOIN curriculum_course cc ON cc.curriculum_id=c.id JOIN course m ON m.id=cc.course_id GROUP BY c.code;
SELECT co.entry_year, COUNT(s.id) AS students FROM cohort co JOIN student s ON s.cohort_id=co.id GROUP BY co.entry_year ORDER BY co.entry_year;
