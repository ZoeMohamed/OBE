-- PostgreSQL logical prototype schema, isolated obe_dummy namespace.
CREATE SCHEMA IF NOT EXISTS obe_dummy;
SET search_path TO obe_dummy;

CREATE TABLE "program" (
  "id" TEXT PRIMARY KEY,
  "code" TEXT NOT NULL,
  "name" TEXT NOT NULL,
  UNIQUE ("code")
);

CREATE TABLE "app_user" (
  "id" TEXT PRIMARY KEY,
  "name" TEXT NOT NULL,
  "email" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  UNIQUE ("email")
);

CREATE TABLE "role" (
  "id" TEXT PRIMARY KEY,
  "code" TEXT NOT NULL,
  "name" TEXT NOT NULL,
  UNIQUE ("code")
);

CREATE TABLE "period" (
  "id" TEXT PRIMARY KEY,
  "code" TEXT NOT NULL,
  "starts_on" DATE NOT NULL,
  "ends_on" DATE NOT NULL,
  "closed_at" TIMESTAMPTZ,
  UNIQUE ("code")
);

CREATE TABLE "json_document" (
  "id" TEXT PRIMARY KEY,
  "kind" TEXT NOT NULL,
  "json_file" TEXT NOT NULL,
  "json_key" TEXT NOT NULL,
  "sha256" TEXT NOT NULL,
  "body" JSONB,
  UNIQUE ("json_file", "json_key")
);

CREATE TABLE "ai_prompt" (
  "id" TEXT PRIMARY KEY,
  "feature" TEXT NOT NULL,
  "version" INTEGER NOT NULL,
  "instruction" TEXT NOT NULL,
  UNIQUE ("feature", "version")
);

CREATE TABLE "user_role" (
  "id" TEXT PRIMARY KEY,
  "user_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "role_id" TEXT NOT NULL REFERENCES "role"("id") ON DELETE RESTRICT,
  "program_id" TEXT NOT NULL REFERENCES "program"("id") ON DELETE RESTRICT,
  UNIQUE ("user_id", "role_id", "program_id")
);

CREATE TABLE "session" (
  "id" TEXT PRIMARY KEY,
  "user_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "token_hash" TEXT NOT NULL,
  "expires_at" TIMESTAMPTZ NOT NULL,
  "revoked_at" TIMESTAMPTZ,
  UNIQUE ("token_hash")
);

CREATE TABLE "curriculum" (
  "id" TEXT PRIMARY KEY,
  "program_id" TEXT NOT NULL REFERENCES "program"("id") ON DELETE RESTRICT,
  "code" TEXT NOT NULL,
  "version" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  "owner_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "approved_at" TIMESTAMPTZ,
  UNIQUE ("program_id", "code", "version")
);

CREATE TABLE "course" (
  "id" TEXT PRIMARY KEY,
  "program_id" TEXT NOT NULL REFERENCES "program"("id") ON DELETE RESTRICT,
  "code" TEXT NOT NULL,
  "name" TEXT NOT NULL,
  "credits" INTEGER NOT NULL,
  UNIQUE ("program_id", "code"),
  CHECK (credits > 0)
);

CREATE TABLE "formula_policy" (
  "id" TEXT PRIMARY KEY,
  "program_id" TEXT NOT NULL REFERENCES "program"("id") ON DELETE RESTRICT,
  "code" TEXT NOT NULL,
  "version" INTEGER NOT NULL,
  "threshold" NUMERIC NOT NULL,
  "target_percent" NUMERIC NOT NULL,
  "missing_score_rule" TEXT NOT NULL,
  "draft_rule" TEXT NOT NULL,
  "parameters_id" TEXT NOT NULL REFERENCES "json_document"("id") ON DELETE RESTRICT,
  "effective_from" DATE NOT NULL,
  UNIQUE ("program_id", "code", "version"),
  CHECK (threshold BETWEEN 0 AND 100),
  CHECK (target_percent BETWEEN 0 AND 100)
);

CREATE TABLE "ai_suggestion" (
  "id" TEXT PRIMARY KEY,
  "prompt_id" TEXT NOT NULL REFERENCES "ai_prompt"("id") ON DELETE RESTRICT,
  "requested_by" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "provider" TEXT NOT NULL,
  "model_id" TEXT NOT NULL,
  "input_id" TEXT NOT NULL REFERENCES "json_document"("id") ON DELETE RESTRICT,
  "output_id" TEXT NOT NULL REFERENCES "json_document"("id") ON DELETE RESTRICT,
  "decision" TEXT NOT NULL,
  "decided_by" TEXT REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "requested_at" TIMESTAMPTZ NOT NULL,
  "decided_at" TIMESTAMPTZ,
  "applied_at" TIMESTAMPTZ,
  CHECK ((decision = 'Pending' AND decided_by IS NULL AND decided_at IS NULL AND applied_at IS NULL) OR (decision IN ('Accepted','Edited','Rejected') AND decided_by IS NOT NULL AND decided_at IS NOT NULL)),
  CHECK (applied_at IS NULL OR decision IN ('Accepted','Edited'))
);

CREATE TABLE "cohort" (
  "id" TEXT PRIMARY KEY,
  "program_id" TEXT NOT NULL REFERENCES "program"("id") ON DELETE RESTRICT,
  "curriculum_id" TEXT NOT NULL REFERENCES "curriculum"("id") ON DELETE RESTRICT,
  "entry_year" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  UNIQUE ("program_id", "entry_year")
);

CREATE TABLE "graduate_profile" (
  "id" TEXT PRIMARY KEY,
  "curriculum_id" TEXT NOT NULL REFERENCES "curriculum"("id") ON DELETE RESTRICT,
  "code" TEXT NOT NULL,
  "statement" TEXT NOT NULL,
  UNIQUE ("curriculum_id", "code")
);

CREATE TABLE "cpl" (
  "id" TEXT PRIMARY KEY,
  "curriculum_id" TEXT NOT NULL REFERENCES "curriculum"("id") ON DELETE RESTRICT,
  "code" TEXT NOT NULL,
  "statement" TEXT NOT NULL,
  "version" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  "owner_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  UNIQUE ("curriculum_id", "code", "version")
);

CREATE TABLE "knowledge_area" (
  "id" TEXT PRIMARY KEY,
  "curriculum_id" TEXT NOT NULL REFERENCES "curriculum"("id") ON DELETE RESTRICT,
  "code" TEXT NOT NULL,
  "name" TEXT NOT NULL,
  UNIQUE ("curriculum_id", "code")
);

CREATE TABLE "curriculum_course" (
  "id" TEXT PRIMARY KEY,
  "curriculum_id" TEXT NOT NULL REFERENCES "curriculum"("id") ON DELETE RESTRICT,
  "course_id" TEXT NOT NULL REFERENCES "course"("id") ON DELETE RESTRICT,
  "semester" INTEGER NOT NULL,
  UNIQUE ("curriculum_id", "course_id")
);

CREATE TABLE "cpmk" (
  "id" TEXT PRIMARY KEY,
  "course_id" TEXT NOT NULL REFERENCES "course"("id") ON DELETE RESTRICT,
  "code" TEXT NOT NULL,
  "statement" TEXT NOT NULL,
  "bloom_domain" TEXT NOT NULL,
  "bloom_level" INTEGER NOT NULL,
  "version" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  UNIQUE ("course_id", "code", "version")
);

CREATE TABLE "ai_usage" (
  "id" TEXT PRIMARY KEY,
  "suggestion_id" TEXT NOT NULL REFERENCES "ai_suggestion"("id") ON DELETE RESTRICT,
  "input_tokens" INTEGER NOT NULL,
  "output_tokens" INTEGER NOT NULL,
  "cost_usd" NUMERIC NOT NULL,
  "status" TEXT NOT NULL,
  CHECK (input_tokens >= 0 AND output_tokens >= 0 AND cost_usd >= 0)
);

CREATE TABLE "cpl_profile_map" (
  "id" TEXT PRIMARY KEY,
  "cpl_id" TEXT NOT NULL REFERENCES "cpl"("id") ON DELETE RESTRICT,
  "profile_id" TEXT NOT NULL REFERENCES "graduate_profile"("id") ON DELETE RESTRICT,
  "rationale" TEXT NOT NULL,
  UNIQUE ("cpl_id", "profile_id")
);

CREATE TABLE "course_knowledge_map" (
  "id" TEXT PRIMARY KEY,
  "curriculum_course_id" TEXT NOT NULL REFERENCES "curriculum_course"("id") ON DELETE RESTRICT,
  "knowledge_area_id" TEXT NOT NULL REFERENCES "knowledge_area"("id") ON DELETE RESTRICT,
  UNIQUE ("curriculum_course_id", "knowledge_area_id")
);

CREATE TABLE "course_cpl_map" (
  "id" TEXT PRIMARY KEY,
  "curriculum_course_id" TEXT NOT NULL REFERENCES "curriculum_course"("id") ON DELETE RESTRICT,
  "cpl_id" TEXT NOT NULL REFERENCES "cpl"("id") ON DELETE RESTRICT,
  "contribution" NUMERIC NOT NULL,
  "version" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  "rationale" TEXT NOT NULL,
  UNIQUE ("curriculum_course_id", "cpl_id", "version"),
  CHECK (contribution > 0 AND contribution <= 1)
);

CREATE TABLE "class_section" (
  "id" TEXT PRIMARY KEY,
  "curriculum_course_id" TEXT NOT NULL REFERENCES "curriculum_course"("id") ON DELETE RESTRICT,
  "cohort_id" TEXT NOT NULL REFERENCES "cohort"("id") ON DELETE RESTRICT,
  "period_id" TEXT NOT NULL REFERENCES "period"("id") ON DELETE RESTRICT,
  "code" TEXT NOT NULL,
  "delivery_type" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  UNIQUE ("curriculum_course_id", "period_id", "code")
);

CREATE TABLE "student" (
  "id" TEXT PRIMARY KEY,
  "user_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "cohort_id" TEXT NOT NULL REFERENCES "cohort"("id") ON DELETE RESTRICT,
  "nim" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  UNIQUE ("user_id"),
  UNIQUE ("nim")
);

CREATE TABLE "outcome_target" (
  "id" TEXT PRIMARY KEY,
  "period_id" TEXT NOT NULL REFERENCES "period"("id") ON DELETE RESTRICT,
  "cpl_id" TEXT REFERENCES "cpl"("id") ON DELETE RESTRICT,
  "cpmk_id" TEXT REFERENCES "cpmk"("id") ON DELETE RESTRICT,
  "formula_id" TEXT NOT NULL REFERENCES "formula_policy"("id") ON DELETE RESTRICT,
  "target_percent" NUMERIC NOT NULL,
  "threshold" NUMERIC NOT NULL,
  "set_by" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "set_at" TIMESTAMPTZ NOT NULL,
  CHECK ((CASE WHEN cpl_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cpmk_id IS NULL THEN 0 ELSE 1 END) = 1)
);

CREATE TABLE "teaching_assignment" (
  "id" TEXT PRIMARY KEY,
  "class_id" TEXT NOT NULL REFERENCES "class_section"("id") ON DELETE RESTRICT,
  "user_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "responsibility" TEXT NOT NULL,
  UNIQUE ("class_id", "user_id")
);

CREATE TABLE "student_advisor" (
  "id" TEXT PRIMARY KEY,
  "student_id" TEXT NOT NULL REFERENCES "student"("id") ON DELETE RESTRICT,
  "advisor_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "starts_on" DATE NOT NULL,
  "ends_on" DATE,
  UNIQUE ("student_id", "starts_on")
);

CREATE TABLE "enrollment" (
  "id" TEXT PRIMARY KEY,
  "class_id" TEXT NOT NULL REFERENCES "class_section"("id") ON DELETE RESTRICT,
  "student_id" TEXT NOT NULL REFERENCES "student"("id") ON DELETE RESTRICT,
  "status" TEXT NOT NULL,
  UNIQUE ("class_id", "student_id")
);

CREATE TABLE "rps" (
  "id" TEXT PRIMARY KEY,
  "class_id" TEXT NOT NULL REFERENCES "class_section"("id") ON DELETE RESTRICT,
  "version" INTEGER NOT NULL,
  "title" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "author_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "submitted_at" TIMESTAMPTZ,
  "verified_by" TEXT REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "verified_at" TIMESTAMPTZ,
  UNIQUE ("class_id", "version"),
  CHECK (status != 'Verified' OR (verified_by IS NOT NULL AND verified_at IS NOT NULL AND verified_by != author_id))
);

CREATE TABLE "calculation_run" (
  "id" TEXT PRIMARY KEY,
  "class_id" TEXT NOT NULL REFERENCES "class_section"("id") ON DELETE RESTRICT,
  "formula_id" TEXT NOT NULL REFERENCES "formula_policy"("id") ON DELETE RESTRICT,
  "started_at" TIMESTAMPTZ NOT NULL,
  "completed_at" TIMESTAMPTZ NOT NULL,
  "status" TEXT NOT NULL,
  "input_sha256" TEXT NOT NULL
);

CREATE TABLE "rps_cpmk" (
  "id" TEXT PRIMARY KEY,
  "rps_id" TEXT NOT NULL REFERENCES "rps"("id") ON DELETE RESTRICT,
  "cpmk_id" TEXT NOT NULL REFERENCES "cpmk"("id") ON DELETE RESTRICT,
  UNIQUE ("rps_id", "cpmk_id")
);

CREATE TABLE "rps_meeting" (
  "id" TEXT PRIMARY KEY,
  "rps_id" TEXT NOT NULL REFERENCES "rps"("id") ON DELETE RESTRICT,
  "week" INTEGER NOT NULL,
  "topic" TEXT NOT NULL,
  "method" TEXT NOT NULL,
  "minutes" INTEGER NOT NULL,
  UNIQUE ("rps_id", "week"),
  CHECK (week BETWEEN 1 AND 16)
);

CREATE TABLE "assessment" (
  "id" TEXT PRIMARY KEY,
  "rps_id" TEXT NOT NULL REFERENCES "rps"("id") ON DELETE RESTRICT,
  "code" TEXT NOT NULL,
  "name" TEXT NOT NULL,
  "type" TEXT NOT NULL,
  "course_weight" NUMERIC NOT NULL,
  "max_score" NUMERIC NOT NULL,
  "status" TEXT NOT NULL,
  "due_at" TIMESTAMPTZ NOT NULL,
  UNIQUE ("rps_id", "code"),
  CHECK (course_weight > 0 AND course_weight <= 1),
  CHECK (max_score > 0)
);

CREATE TABLE "achievement" (
  "id" TEXT PRIMARY KEY,
  "run_id" TEXT NOT NULL REFERENCES "calculation_run"("id") ON DELETE RESTRICT,
  "target_id" TEXT NOT NULL REFERENCES "outcome_target"("id") ON DELETE RESTRICT,
  "scope" TEXT NOT NULL,
  "student_id" TEXT REFERENCES "student"("id") ON DELETE RESTRICT,
  "value" NUMERIC NOT NULL,
  "target" NUMERIC NOT NULL,
  "unit" TEXT NOT NULL,
  "valid_count" INTEGER NOT NULL,
  "attained_count" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  CHECK ((scope = 'Student' AND student_id IS NOT NULL AND unit = 'score_0_100') OR (scope = 'Class' AND student_id IS NULL AND unit = 'percent_students')),
  CHECK (value BETWEEN 0 AND 100)
);

CREATE TABLE "job_run" (
  "id" TEXT PRIMARY KEY,
  "requested_by" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "class_id" TEXT REFERENCES "class_section"("id") ON DELETE RESTRICT,
  "type" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "attempts" INTEGER NOT NULL,
  "result_run_id" TEXT REFERENCES "calculation_run"("id") ON DELETE RESTRICT,
  "error_code" TEXT,
  "started_at" TIMESTAMPTZ NOT NULL,
  "completed_at" TIMESTAMPTZ
);

CREATE TABLE "cpmk_cpl_map" (
  "id" TEXT PRIMARY KEY,
  "rps_cpmk_id" TEXT NOT NULL REFERENCES "rps_cpmk"("id") ON DELETE RESTRICT,
  "course_cpl_map_id" TEXT NOT NULL REFERENCES "course_cpl_map"("id") ON DELETE RESTRICT,
  "contribution" NUMERIC NOT NULL,
  "rationale" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  UNIQUE ("rps_cpmk_id", "course_cpl_map_id"),
  CHECK (contribution > 0 AND contribution <= 1)
);

CREATE TABLE "sub_cpmk" (
  "id" TEXT PRIMARY KEY,
  "rps_cpmk_id" TEXT NOT NULL REFERENCES "rps_cpmk"("id") ON DELETE RESTRICT,
  "code" TEXT NOT NULL,
  "statement" TEXT NOT NULL,
  "bloom_domain" TEXT NOT NULL,
  "bloom_level" INTEGER NOT NULL,
  UNIQUE ("rps_cpmk_id", "code")
);

CREATE TABLE "learning_material" (
  "id" TEXT PRIMARY KEY,
  "meeting_id" TEXT NOT NULL REFERENCES "rps_meeting"("id") ON DELETE RESTRICT,
  "title" TEXT NOT NULL,
  "reference_text" TEXT NOT NULL
);

CREATE TABLE "assessment_cpmk_map" (
  "id" TEXT PRIMARY KEY,
  "assessment_id" TEXT NOT NULL REFERENCES "assessment"("id") ON DELETE RESTRICT,
  "rps_cpmk_id" TEXT NOT NULL REFERENCES "rps_cpmk"("id") ON DELETE RESTRICT,
  "weight" NUMERIC NOT NULL,
  UNIQUE ("assessment_id", "rps_cpmk_id"),
  CHECK (weight > 0 AND weight <= 1)
);

CREATE TABLE "meeting_assessment" (
  "id" TEXT PRIMARY KEY,
  "meeting_id" TEXT NOT NULL REFERENCES "rps_meeting"("id") ON DELETE RESTRICT,
  "assessment_id" TEXT NOT NULL REFERENCES "assessment"("id") ON DELETE RESTRICT,
  UNIQUE ("meeting_id", "assessment_id")
);

CREATE TABLE "rubric" (
  "id" TEXT PRIMARY KEY,
  "assessment_id" TEXT NOT NULL REFERENCES "assessment"("id") ON DELETE RESTRICT,
  "version" INTEGER NOT NULL,
  "name" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  UNIQUE ("assessment_id", "version")
);

CREATE TABLE "score" (
  "id" TEXT PRIMARY KEY,
  "enrollment_id" TEXT NOT NULL REFERENCES "enrollment"("id") ON DELETE RESTRICT,
  "assessment_id" TEXT NOT NULL REFERENCES "assessment"("id") ON DELETE RESTRICT,
  "attempt" INTEGER NOT NULL,
  "raw_score" NUMERIC NOT NULL,
  "rubric_score_total" NUMERIC NOT NULL,
  "status" TEXT NOT NULL,
  "graded_by" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "released_at" TIMESTAMPTZ,
  UNIQUE ("enrollment_id", "assessment_id", "attempt"),
  CHECK (status != 'Released' OR released_at IS NOT NULL),
  CHECK (raw_score >= 0)
);

CREATE TABLE "achievement_member" (
  "id" TEXT PRIMARY KEY,
  "achievement_id" TEXT NOT NULL REFERENCES "achievement"("id") ON DELETE RESTRICT,
  "member_id" TEXT NOT NULL REFERENCES "achievement"("id") ON DELETE RESTRICT,
  UNIQUE ("achievement_id", "member_id")
);

CREATE TABLE "cqi" (
  "id" TEXT PRIMARY KEY,
  "achievement_id" TEXT NOT NULL REFERENCES "achievement"("id") ON DELETE RESTRICT,
  "code" TEXT NOT NULL,
  "finding" TEXT NOT NULL,
  "root_cause" TEXT NOT NULL,
  "disposition" TEXT NOT NULL,
  "owner_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "due_on" DATE NOT NULL,
  "status" TEXT NOT NULL,
  "created_at" TIMESTAMPTZ NOT NULL,
  "closed_at" TIMESTAMPTZ,
  UNIQUE ("code")
);

CREATE TABLE "meeting_sub_cpmk" (
  "id" TEXT PRIMARY KEY,
  "meeting_id" TEXT NOT NULL REFERENCES "rps_meeting"("id") ON DELETE RESTRICT,
  "sub_cpmk_id" TEXT NOT NULL REFERENCES "sub_cpmk"("id") ON DELETE RESTRICT,
  UNIQUE ("meeting_id", "sub_cpmk_id")
);

CREATE TABLE "rubric_item" (
  "id" TEXT PRIMARY KEY,
  "rubric_id" TEXT NOT NULL REFERENCES "rubric"("id") ON DELETE RESTRICT,
  "criterion" TEXT NOT NULL,
  "max_score" NUMERIC NOT NULL,
  CHECK (max_score > 0)
);

CREATE TABLE "achievement_source" (
  "id" TEXT PRIMARY KEY,
  "achievement_id" TEXT NOT NULL REFERENCES "achievement"("id") ON DELETE RESTRICT,
  "score_id" TEXT NOT NULL REFERENCES "score"("id") ON DELETE RESTRICT,
  "assessment_map_id" TEXT NOT NULL REFERENCES "assessment_cpmk_map"("id") ON DELETE RESTRICT,
  "cpmk_cpl_map_id" TEXT REFERENCES "cpmk_cpl_map"("id") ON DELETE RESTRICT,
  "coefficient" NUMERIC NOT NULL,
  "standardized_score" NUMERIC NOT NULL,
  UNIQUE ("achievement_id", "score_id", "assessment_map_id", "cpmk_cpl_map_id"),
  CHECK (coefficient > 0 AND coefficient <= 1)
);

CREATE TABLE "cqi_action" (
  "id" TEXT PRIMARY KEY,
  "cqi_id" TEXT NOT NULL REFERENCES "cqi"("id") ON DELETE RESTRICT,
  "action" TEXT NOT NULL,
  "owner_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "due_on" DATE NOT NULL,
  "status" TEXT NOT NULL,
  "expected_evidence" TEXT NOT NULL,
  "completed_at" TIMESTAMPTZ
);

CREATE TABLE "approval" (
  "id" TEXT PRIMARY KEY,
  "curriculum_id" TEXT REFERENCES "curriculum"("id") ON DELETE RESTRICT,
  "rps_id" TEXT REFERENCES "rps"("id") ON DELETE RESTRICT,
  "cqi_id" TEXT REFERENCES "cqi"("id") ON DELETE RESTRICT,
  "submitted_by" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "reviewer_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "from_status" TEXT NOT NULL,
  "to_status" TEXT NOT NULL,
  "comment" TEXT NOT NULL,
  "decided_at" TIMESTAMPTZ NOT NULL,
  CHECK (submitted_by != reviewer_id),
  CHECK ((CASE WHEN curriculum_id IS NULL THEN 0 ELSE 1 END + CASE WHEN rps_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cqi_id IS NULL THEN 0 ELSE 1 END) = 1)
);

CREATE TABLE "ai_context_ref" (
  "id" TEXT PRIMARY KEY,
  "suggestion_id" TEXT NOT NULL REFERENCES "ai_suggestion"("id") ON DELETE RESTRICT,
  "cpl_id" TEXT REFERENCES "cpl"("id") ON DELETE RESTRICT,
  "cpmk_id" TEXT REFERENCES "cpmk"("id") ON DELETE RESTRICT,
  "assessment_id" TEXT REFERENCES "assessment"("id") ON DELETE RESTRICT,
  "rps_id" TEXT REFERENCES "rps"("id") ON DELETE RESTRICT,
  "cqi_id" TEXT REFERENCES "cqi"("id") ON DELETE RESTRICT,
  CHECK ((CASE WHEN cpl_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cpmk_id IS NULL THEN 0 ELSE 1 END + CASE WHEN assessment_id IS NULL THEN 0 ELSE 1 END + CASE WHEN rps_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cqi_id IS NULL THEN 0 ELSE 1 END) = 1)
);

CREATE TABLE "audit_log" (
  "id" TEXT PRIMARY KEY,
  "actor_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "action" TEXT NOT NULL,
  "curriculum_id" TEXT REFERENCES "curriculum"("id") ON DELETE RESTRICT,
  "rps_id" TEXT REFERENCES "rps"("id") ON DELETE RESTRICT,
  "score_id" TEXT REFERENCES "score"("id") ON DELETE RESTRICT,
  "cqi_id" TEXT REFERENCES "cqi"("id") ON DELETE RESTRICT,
  "ai_suggestion_id" TEXT REFERENCES "ai_suggestion"("id") ON DELETE RESTRICT,
  "formula_id" TEXT REFERENCES "formula_policy"("id") ON DELETE RESTRICT,
  "snapshot_id" TEXT NOT NULL REFERENCES "json_document"("id") ON DELETE RESTRICT,
  "timestamp" TIMESTAMPTZ NOT NULL,
  CHECK ((CASE WHEN curriculum_id IS NULL THEN 0 ELSE 1 END + CASE WHEN rps_id IS NULL THEN 0 ELSE 1 END + CASE WHEN score_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cqi_id IS NULL THEN 0 ELSE 1 END + CASE WHEN ai_suggestion_id IS NULL THEN 0 ELSE 1 END + CASE WHEN formula_id IS NULL THEN 0 ELSE 1 END) = 1)
);

CREATE TABLE "rubric_level" (
  "id" TEXT PRIMARY KEY,
  "rubric_item_id" TEXT NOT NULL REFERENCES "rubric_item"("id") ON DELETE RESTRICT,
  "level" INTEGER NOT NULL,
  "descriptor" TEXT NOT NULL,
  "min_points" NUMERIC NOT NULL,
  "max_points" NUMERIC NOT NULL,
  UNIQUE ("rubric_item_id", "level"),
  CHECK (min_points >= 0 AND max_points >= min_points)
);

CREATE TABLE "rubric_score" (
  "id" TEXT PRIMARY KEY,
  "score_id" TEXT NOT NULL REFERENCES "score"("id") ON DELETE RESTRICT,
  "rubric_item_id" TEXT NOT NULL REFERENCES "rubric_item"("id") ON DELETE RESTRICT,
  "points" NUMERIC NOT NULL,
  "feedback" TEXT NOT NULL,
  UNIQUE ("score_id", "rubric_item_id"),
  CHECK (points >= 0)
);

CREATE TABLE "evidence" (
  "id" TEXT PRIMARY KEY,
  "rps_id" TEXT REFERENCES "rps"("id") ON DELETE RESTRICT,
  "assessment_id" TEXT REFERENCES "assessment"("id") ON DELETE RESTRICT,
  "cqi_action_id" TEXT REFERENCES "cqi_action"("id") ON DELETE RESTRICT,
  "storage_key" TEXT NOT NULL,
  "filename" TEXT NOT NULL,
  "mime_type" TEXT NOT NULL,
  "sha256" TEXT NOT NULL,
  "size_bytes" INTEGER NOT NULL,
  "uploaded_by" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "uploaded_at" TIMESTAMPTZ NOT NULL,
  "visibility" TEXT NOT NULL,
  UNIQUE ("storage_key"),
  CHECK ((CASE WHEN rps_id IS NULL THEN 0 ELSE 1 END + CASE WHEN assessment_id IS NULL THEN 0 ELSE 1 END + CASE WHEN cqi_action_id IS NULL THEN 0 ELSE 1 END) = 1)
);

CREATE TABLE "cqi_verification" (
  "id" TEXT PRIMARY KEY,
  "cqi_id" TEXT NOT NULL REFERENCES "cqi"("id") ON DELETE RESTRICT,
  "followup_achievement_id" TEXT NOT NULL REFERENCES "achievement"("id") ON DELETE RESTRICT,
  "evidence_id" TEXT NOT NULL REFERENCES "evidence"("id") ON DELETE RESTRICT,
  "verifier_id" TEXT NOT NULL REFERENCES "app_user"("id") ON DELETE RESTRICT,
  "result" TEXT NOT NULL,
  "note" TEXT NOT NULL,
  "verified_at" TIMESTAMPTZ NOT NULL
);
CREATE INDEX "ix_user_role_user_id" ON "user_role"("user_id");
CREATE INDEX "ix_user_role_role_id" ON "user_role"("role_id");
CREATE INDEX "ix_user_role_program_id" ON "user_role"("program_id");
CREATE INDEX "ix_session_user_id" ON "session"("user_id");
CREATE INDEX "ix_curriculum_program_id" ON "curriculum"("program_id");
CREATE INDEX "ix_curriculum_owner_id" ON "curriculum"("owner_id");
CREATE INDEX "ix_course_program_id" ON "course"("program_id");
CREATE INDEX "ix_formula_policy_program_id" ON "formula_policy"("program_id");
CREATE INDEX "ix_formula_policy_parameters_id" ON "formula_policy"("parameters_id");
CREATE INDEX "ix_ai_suggestion_prompt_id" ON "ai_suggestion"("prompt_id");
CREATE INDEX "ix_ai_suggestion_requested_by" ON "ai_suggestion"("requested_by");
CREATE INDEX "ix_ai_suggestion_input_id" ON "ai_suggestion"("input_id");
CREATE INDEX "ix_ai_suggestion_output_id" ON "ai_suggestion"("output_id");
CREATE INDEX "ix_ai_suggestion_decided_by" ON "ai_suggestion"("decided_by");
CREATE INDEX "ix_cohort_program_id" ON "cohort"("program_id");
CREATE INDEX "ix_cohort_curriculum_id" ON "cohort"("curriculum_id");
CREATE INDEX "ix_graduate_profile_curriculum_id" ON "graduate_profile"("curriculum_id");
CREATE INDEX "ix_cpl_curriculum_id" ON "cpl"("curriculum_id");
CREATE INDEX "ix_cpl_owner_id" ON "cpl"("owner_id");
CREATE INDEX "ix_knowledge_area_curriculum_id" ON "knowledge_area"("curriculum_id");
CREATE INDEX "ix_curriculum_course_curriculum_id" ON "curriculum_course"("curriculum_id");
CREATE INDEX "ix_curriculum_course_course_id" ON "curriculum_course"("course_id");
CREATE INDEX "ix_cpmk_course_id" ON "cpmk"("course_id");
CREATE INDEX "ix_ai_usage_suggestion_id" ON "ai_usage"("suggestion_id");
CREATE INDEX "ix_cpl_profile_map_cpl_id" ON "cpl_profile_map"("cpl_id");
CREATE INDEX "ix_cpl_profile_map_profile_id" ON "cpl_profile_map"("profile_id");
CREATE INDEX "ix_course_knowledge_map_curriculum_course_id" ON "course_knowledge_map"("curriculum_course_id");
CREATE INDEX "ix_course_knowledge_map_knowledge_area_id" ON "course_knowledge_map"("knowledge_area_id");
CREATE INDEX "ix_course_cpl_map_curriculum_course_id" ON "course_cpl_map"("curriculum_course_id");
CREATE INDEX "ix_course_cpl_map_cpl_id" ON "course_cpl_map"("cpl_id");
CREATE INDEX "ix_class_section_curriculum_course_id" ON "class_section"("curriculum_course_id");
CREATE INDEX "ix_class_section_cohort_id" ON "class_section"("cohort_id");
CREATE INDEX "ix_class_section_period_id" ON "class_section"("period_id");
CREATE INDEX "ix_student_user_id" ON "student"("user_id");
CREATE INDEX "ix_student_cohort_id" ON "student"("cohort_id");
CREATE INDEX "ix_outcome_target_period_id" ON "outcome_target"("period_id");
CREATE INDEX "ix_outcome_target_cpl_id" ON "outcome_target"("cpl_id");
CREATE INDEX "ix_outcome_target_cpmk_id" ON "outcome_target"("cpmk_id");
CREATE INDEX "ix_outcome_target_formula_id" ON "outcome_target"("formula_id");
CREATE INDEX "ix_outcome_target_set_by" ON "outcome_target"("set_by");
CREATE INDEX "ix_teaching_assignment_class_id" ON "teaching_assignment"("class_id");
CREATE INDEX "ix_teaching_assignment_user_id" ON "teaching_assignment"("user_id");
CREATE INDEX "ix_student_advisor_student_id" ON "student_advisor"("student_id");
CREATE INDEX "ix_student_advisor_advisor_id" ON "student_advisor"("advisor_id");
CREATE INDEX "ix_enrollment_class_id" ON "enrollment"("class_id");
CREATE INDEX "ix_enrollment_student_id" ON "enrollment"("student_id");
CREATE INDEX "ix_rps_class_id" ON "rps"("class_id");
CREATE INDEX "ix_rps_author_id" ON "rps"("author_id");
CREATE INDEX "ix_rps_verified_by" ON "rps"("verified_by");
CREATE INDEX "ix_calculation_run_class_id" ON "calculation_run"("class_id");
CREATE INDEX "ix_calculation_run_formula_id" ON "calculation_run"("formula_id");
CREATE INDEX "ix_rps_cpmk_rps_id" ON "rps_cpmk"("rps_id");
CREATE INDEX "ix_rps_cpmk_cpmk_id" ON "rps_cpmk"("cpmk_id");
CREATE INDEX "ix_rps_meeting_rps_id" ON "rps_meeting"("rps_id");
CREATE INDEX "ix_assessment_rps_id" ON "assessment"("rps_id");
CREATE INDEX "ix_achievement_run_id" ON "achievement"("run_id");
CREATE INDEX "ix_achievement_target_id" ON "achievement"("target_id");
CREATE INDEX "ix_achievement_student_id" ON "achievement"("student_id");
CREATE INDEX "ix_job_run_requested_by" ON "job_run"("requested_by");
CREATE INDEX "ix_job_run_class_id" ON "job_run"("class_id");
CREATE INDEX "ix_job_run_result_run_id" ON "job_run"("result_run_id");
CREATE INDEX "ix_cpmk_cpl_map_rps_cpmk_id" ON "cpmk_cpl_map"("rps_cpmk_id");
CREATE INDEX "ix_cpmk_cpl_map_course_cpl_map_id" ON "cpmk_cpl_map"("course_cpl_map_id");
CREATE INDEX "ix_sub_cpmk_rps_cpmk_id" ON "sub_cpmk"("rps_cpmk_id");
CREATE INDEX "ix_learning_material_meeting_id" ON "learning_material"("meeting_id");
CREATE INDEX "ix_assessment_cpmk_map_assessment_id" ON "assessment_cpmk_map"("assessment_id");
CREATE INDEX "ix_assessment_cpmk_map_rps_cpmk_id" ON "assessment_cpmk_map"("rps_cpmk_id");
CREATE INDEX "ix_meeting_assessment_meeting_id" ON "meeting_assessment"("meeting_id");
CREATE INDEX "ix_meeting_assessment_assessment_id" ON "meeting_assessment"("assessment_id");
CREATE INDEX "ix_rubric_assessment_id" ON "rubric"("assessment_id");
CREATE INDEX "ix_score_enrollment_id" ON "score"("enrollment_id");
CREATE INDEX "ix_score_assessment_id" ON "score"("assessment_id");
CREATE INDEX "ix_score_graded_by" ON "score"("graded_by");
CREATE INDEX "ix_achievement_member_achievement_id" ON "achievement_member"("achievement_id");
CREATE INDEX "ix_achievement_member_member_id" ON "achievement_member"("member_id");
CREATE INDEX "ix_cqi_achievement_id" ON "cqi"("achievement_id");
CREATE INDEX "ix_cqi_owner_id" ON "cqi"("owner_id");
CREATE INDEX "ix_meeting_sub_cpmk_meeting_id" ON "meeting_sub_cpmk"("meeting_id");
CREATE INDEX "ix_meeting_sub_cpmk_sub_cpmk_id" ON "meeting_sub_cpmk"("sub_cpmk_id");
CREATE INDEX "ix_rubric_item_rubric_id" ON "rubric_item"("rubric_id");
CREATE INDEX "ix_achievement_source_achievement_id" ON "achievement_source"("achievement_id");
CREATE INDEX "ix_achievement_source_score_id" ON "achievement_source"("score_id");
CREATE INDEX "ix_achievement_source_assessment_map_id" ON "achievement_source"("assessment_map_id");
CREATE INDEX "ix_achievement_source_cpmk_cpl_map_id" ON "achievement_source"("cpmk_cpl_map_id");
CREATE INDEX "ix_cqi_action_cqi_id" ON "cqi_action"("cqi_id");
CREATE INDEX "ix_cqi_action_owner_id" ON "cqi_action"("owner_id");
CREATE INDEX "ix_approval_curriculum_id" ON "approval"("curriculum_id");
CREATE INDEX "ix_approval_rps_id" ON "approval"("rps_id");
CREATE INDEX "ix_approval_cqi_id" ON "approval"("cqi_id");
CREATE INDEX "ix_approval_submitted_by" ON "approval"("submitted_by");
CREATE INDEX "ix_approval_reviewer_id" ON "approval"("reviewer_id");
CREATE INDEX "ix_ai_context_ref_suggestion_id" ON "ai_context_ref"("suggestion_id");
CREATE INDEX "ix_ai_context_ref_cpl_id" ON "ai_context_ref"("cpl_id");
CREATE INDEX "ix_ai_context_ref_cpmk_id" ON "ai_context_ref"("cpmk_id");
CREATE INDEX "ix_ai_context_ref_assessment_id" ON "ai_context_ref"("assessment_id");
CREATE INDEX "ix_ai_context_ref_rps_id" ON "ai_context_ref"("rps_id");
CREATE INDEX "ix_ai_context_ref_cqi_id" ON "ai_context_ref"("cqi_id");
CREATE INDEX "ix_audit_log_actor_id" ON "audit_log"("actor_id");
CREATE INDEX "ix_audit_log_curriculum_id" ON "audit_log"("curriculum_id");
CREATE INDEX "ix_audit_log_rps_id" ON "audit_log"("rps_id");
CREATE INDEX "ix_audit_log_score_id" ON "audit_log"("score_id");
CREATE INDEX "ix_audit_log_cqi_id" ON "audit_log"("cqi_id");
CREATE INDEX "ix_audit_log_ai_suggestion_id" ON "audit_log"("ai_suggestion_id");
CREATE INDEX "ix_audit_log_formula_id" ON "audit_log"("formula_id");
CREATE INDEX "ix_audit_log_snapshot_id" ON "audit_log"("snapshot_id");
CREATE INDEX "ix_rubric_level_rubric_item_id" ON "rubric_level"("rubric_item_id");
CREATE INDEX "ix_rubric_score_score_id" ON "rubric_score"("score_id");
CREATE INDEX "ix_rubric_score_rubric_item_id" ON "rubric_score"("rubric_item_id");
CREATE INDEX "ix_evidence_rps_id" ON "evidence"("rps_id");
CREATE INDEX "ix_evidence_assessment_id" ON "evidence"("assessment_id");
CREATE INDEX "ix_evidence_cqi_action_id" ON "evidence"("cqi_action_id");
CREATE INDEX "ix_evidence_uploaded_by" ON "evidence"("uploaded_by");
CREATE INDEX "ix_cqi_verification_cqi_id" ON "cqi_verification"("cqi_id");
CREATE INDEX "ix_cqi_verification_followup_achievement_id" ON "cqi_verification"("followup_achievement_id");
CREATE INDEX "ix_cqi_verification_evidence_id" ON "cqi_verification"("evidence_id");
CREATE INDEX "ix_cqi_verification_verifier_id" ON "cqi_verification"("verifier_id");
