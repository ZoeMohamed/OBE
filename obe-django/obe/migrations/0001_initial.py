import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Assessment',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('name', models.TextField()),
                ('type', models.TextField()),
                ('course_weight', models.DecimalField(decimal_places=8, max_digits=20)),
                ('max_score', models.DecimalField(decimal_places=8, max_digits=20)),
                ('status', models.TextField()),
                ('due_at', models.DateTimeField()),
            ],
            options={
                'verbose_name': 'assessment',
                'verbose_name_plural': 'assessment',
                'db_table': 'obe_assessment',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='CalculationRun',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('started_at', models.DateTimeField()),
                ('completed_at', models.DateTimeField()),
                ('status', models.TextField()),
                ('input_sha256', models.TextField()),
            ],
            options={
                'verbose_name': 'calculation_run',
                'verbose_name_plural': 'calculation_run',
                'db_table': 'obe_calculation_run',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='ClassSection',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('delivery_type', models.TextField()),
                ('status', models.TextField()),
            ],
            options={
                'verbose_name': 'class_section',
                'verbose_name_plural': 'class_section',
                'db_table': 'obe_class_section',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Cohort',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('entry_year', models.IntegerField()),
                ('status', models.TextField()),
            ],
            options={
                'verbose_name': 'cohort',
                'verbose_name_plural': 'cohort',
                'db_table': 'obe_cohort',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Course',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('name', models.TextField()),
                ('credits', models.IntegerField()),
            ],
            options={
                'verbose_name': 'course',
                'verbose_name_plural': 'course',
                'db_table': 'obe_course',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='FormulaPolicy',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('version', models.IntegerField()),
                ('threshold', models.DecimalField(decimal_places=8, max_digits=20)),
                ('target_percent', models.DecimalField(decimal_places=8, max_digits=20)),
                ('missing_score_rule', models.TextField()),
                ('draft_rule', models.TextField()),
                ('effective_from', models.DateField()),
            ],
            options={
                'verbose_name': 'formula_policy',
                'verbose_name_plural': 'formula_policy',
                'db_table': 'obe_formula_policy',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='AiPrompt',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('feature', models.TextField()),
                ('version', models.IntegerField()),
                ('instruction', models.TextField()),
            ],
            options={
                'verbose_name': 'ai_prompt',
                'verbose_name_plural': 'ai_prompt',
                'db_table': 'obe_ai_prompt',
                'ordering': ['id'],
                'unique_together': {('feature', 'version')},
            },
        ),
        migrations.CreateModel(
            name='AiSuggestion',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('provider', models.TextField()),
                ('model_id', models.TextField()),
                ('decision', models.TextField()),
                ('requested_at', models.DateTimeField()),
                ('decided_at', models.DateTimeField(blank=True, null=True)),
                ('applied_at', models.DateTimeField(blank=True, null=True)),
                ('prompt', models.ForeignKey(db_column='prompt_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.aiprompt')),
            ],
            options={
                'verbose_name': 'ai_suggestion',
                'verbose_name_plural': 'ai_suggestion',
                'db_table': 'obe_ai_suggestion',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='AiUsage',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('input_tokens', models.IntegerField()),
                ('output_tokens', models.IntegerField()),
                ('cost_usd', models.DecimalField(decimal_places=8, max_digits=20)),
                ('status', models.TextField()),
                ('suggestion', models.ForeignKey(db_column='suggestion_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.aisuggestion')),
            ],
            options={
                'verbose_name': 'ai_usage',
                'verbose_name_plural': 'ai_usage',
                'db_table': 'obe_ai_usage',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='AppUser',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('name', models.TextField()),
                ('email', models.TextField()),
                ('status', models.TextField()),
            ],
            options={
                'verbose_name': 'app_user',
                'verbose_name_plural': 'app_user',
                'db_table': 'obe_app_user',
                'ordering': ['id'],
                'unique_together': {('email',)},
            },
        ),
        migrations.AddField(
            model_name='aisuggestion',
            name='decided_by',
            field=models.ForeignKey(blank=True, db_column='decided_by', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser'),
        ),
        migrations.AddField(
            model_name='aisuggestion',
            name='requested_by',
            field=models.ForeignKey(db_column='requested_by', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser'),
        ),
        migrations.CreateModel(
            name='Achievement',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('scope', models.TextField()),
                ('value', models.DecimalField(decimal_places=8, max_digits=20)),
                ('target', models.DecimalField(decimal_places=8, max_digits=20)),
                ('unit', models.TextField()),
                ('valid_count', models.IntegerField()),
                ('attained_count', models.IntegerField()),
                ('status', models.TextField()),
                ('run', models.ForeignKey(db_column='run_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.calculationrun')),
            ],
            options={
                'verbose_name': 'achievement',
                'verbose_name_plural': 'achievement',
                'db_table': 'obe_achievement',
                'ordering': ['id'],
            },
        ),
        migrations.AddField(
            model_name='calculationrun',
            name='class_ref',
            field=models.ForeignKey(db_column='class_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.classsection'),
        ),
        migrations.AddField(
            model_name='classsection',
            name='cohort',
            field=models.ForeignKey(db_column='cohort_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cohort'),
        ),
        migrations.CreateModel(
            name='Cpmk',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('statement', models.TextField()),
                ('bloom_domain', models.TextField()),
                ('bloom_level', models.IntegerField()),
                ('version', models.IntegerField()),
                ('status', models.TextField()),
                ('course', models.ForeignKey(db_column='course_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.course')),
            ],
            options={
                'verbose_name': 'cpmk',
                'verbose_name_plural': 'cpmk',
                'db_table': 'obe_cpmk',
                'ordering': ['id'],
                'unique_together': {('course', 'code', 'version')},
            },
        ),
        migrations.CreateModel(
            name='Cqi',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('finding', models.TextField()),
                ('root_cause', models.TextField()),
                ('disposition', models.TextField()),
                ('due_on', models.DateField()),
                ('status', models.TextField()),
                ('created_at', models.DateTimeField()),
                ('closed_at', models.DateTimeField(blank=True, null=True)),
                ('achievement', models.ForeignKey(db_column='achievement_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.achievement')),
                ('owner', models.ForeignKey(db_column='owner_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
            ],
            options={
                'verbose_name': 'cqi',
                'verbose_name_plural': 'cqi',
                'db_table': 'obe_cqi',
                'ordering': ['id'],
                'unique_together': {('code',)},
            },
        ),
        migrations.CreateModel(
            name='CqiAction',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('action', models.TextField()),
                ('due_on', models.DateField()),
                ('status', models.TextField()),
                ('expected_evidence', models.TextField()),
                ('completed_at', models.DateTimeField(blank=True, null=True)),
                ('cqi', models.ForeignKey(db_column='cqi_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cqi')),
                ('owner', models.ForeignKey(db_column='owner_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
            ],
            options={
                'verbose_name': 'cqi_action',
                'verbose_name_plural': 'cqi_action',
                'db_table': 'obe_cqi_action',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Curriculum',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('version', models.IntegerField()),
                ('status', models.TextField()),
                ('approved_at', models.DateTimeField(blank=True, null=True)),
                ('owner', models.ForeignKey(db_column='owner_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
            ],
            options={
                'verbose_name': 'curriculum',
                'verbose_name_plural': 'curriculum',
                'db_table': 'obe_curriculum',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Cpl',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('statement', models.TextField()),
                ('version', models.IntegerField()),
                ('status', models.TextField()),
                ('owner', models.ForeignKey(db_column='owner_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
                ('curriculum', models.ForeignKey(db_column='curriculum_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.curriculum')),
            ],
            options={
                'verbose_name': 'cpl',
                'verbose_name_plural': 'cpl',
                'db_table': 'obe_cpl',
                'ordering': ['id'],
                'unique_together': {('curriculum', 'code', 'version')},
            },
        ),
        migrations.AddField(
            model_name='cohort',
            name='curriculum',
            field=models.ForeignKey(db_column='curriculum_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.curriculum'),
        ),
        migrations.CreateModel(
            name='CurriculumCourse',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('semester', models.IntegerField()),
                ('course', models.ForeignKey(db_column='course_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.course')),
                ('curriculum', models.ForeignKey(db_column='curriculum_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.curriculum')),
            ],
            options={
                'verbose_name': 'curriculum_course',
                'verbose_name_plural': 'curriculum_course',
                'db_table': 'obe_curriculum_course',
                'ordering': ['id'],
                'unique_together': {('curriculum', 'course')},
            },
        ),
        migrations.CreateModel(
            name='CourseCplMap',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('contribution', models.DecimalField(decimal_places=8, max_digits=20)),
                ('version', models.IntegerField()),
                ('status', models.TextField()),
                ('rationale', models.TextField()),
                ('cpl', models.ForeignKey(db_column='cpl_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cpl')),
                ('curriculum_course', models.ForeignKey(db_column='curriculum_course_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.curriculumcourse')),
            ],
            options={
                'verbose_name': 'course_cpl_map',
                'verbose_name_plural': 'course_cpl_map',
                'db_table': 'obe_course_cpl_map',
                'ordering': ['id'],
            },
        ),
        migrations.AddField(
            model_name='classsection',
            name='curriculum_course',
            field=models.ForeignKey(db_column='curriculum_course_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.curriculumcourse'),
        ),
        migrations.CreateModel(
            name='Enrollment',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('status', models.TextField()),
                ('class_ref', models.ForeignKey(db_column='class_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.classsection')),
            ],
            options={
                'verbose_name': 'enrollment',
                'verbose_name_plural': 'enrollment',
                'db_table': 'obe_enrollment',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Evidence',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('storage_key', models.TextField()),
                ('filename', models.TextField()),
                ('mime_type', models.TextField()),
                ('sha256', models.TextField()),
                ('size_bytes', models.IntegerField()),
                ('uploaded_at', models.DateTimeField()),
                ('visibility', models.TextField()),
                ('assessment', models.ForeignKey(blank=True, db_column='assessment_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.assessment')),
                ('cqi_action', models.ForeignKey(blank=True, db_column='cqi_action_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cqiaction')),
                ('uploaded_by', models.ForeignKey(db_column='uploaded_by', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
            ],
            options={
                'verbose_name': 'evidence',
                'verbose_name_plural': 'evidence',
                'db_table': 'obe_evidence',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='CqiVerification',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('result', models.TextField()),
                ('note', models.TextField()),
                ('verified_at', models.DateTimeField()),
                ('cqi', models.ForeignKey(db_column='cqi_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cqi')),
                ('followup_achievement', models.ForeignKey(db_column='followup_achievement_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.achievement')),
                ('verifier', models.ForeignKey(db_column='verifier_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
                ('evidence', models.ForeignKey(db_column='evidence_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.evidence')),
            ],
            options={
                'verbose_name': 'cqi_verification',
                'verbose_name_plural': 'cqi_verification',
                'db_table': 'obe_cqi_verification',
                'ordering': ['id'],
            },
        ),
        migrations.AddField(
            model_name='calculationrun',
            name='formula',
            field=models.ForeignKey(db_column='formula_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.formulapolicy'),
        ),
        migrations.CreateModel(
            name='GraduateProfile',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('statement', models.TextField()),
                ('curriculum', models.ForeignKey(db_column='curriculum_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.curriculum')),
            ],
            options={
                'verbose_name': 'graduate_profile',
                'verbose_name_plural': 'graduate_profile',
                'db_table': 'obe_graduate_profile',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='CplProfileMap',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('rationale', models.TextField()),
                ('cpl', models.ForeignKey(db_column='cpl_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cpl')),
                ('profile', models.ForeignKey(db_column='profile_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.graduateprofile')),
            ],
            options={
                'verbose_name': 'cpl_profile_map',
                'verbose_name_plural': 'cpl_profile_map',
                'db_table': 'obe_cpl_profile_map',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='JobRun',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('type', models.TextField()),
                ('status', models.TextField()),
                ('attempts', models.IntegerField()),
                ('error_code', models.TextField(blank=True, null=True)),
                ('started_at', models.DateTimeField()),
                ('completed_at', models.DateTimeField(blank=True, null=True)),
                ('class_ref', models.ForeignKey(blank=True, db_column='class_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.classsection')),
                ('requested_by', models.ForeignKey(db_column='requested_by', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
                ('result_run', models.ForeignKey(blank=True, db_column='result_run_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.calculationrun')),
            ],
            options={
                'verbose_name': 'job_run',
                'verbose_name_plural': 'job_run',
                'db_table': 'obe_job_run',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='JsonDocument',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('kind', models.TextField()),
                ('json_file', models.TextField()),
                ('json_key', models.TextField()),
                ('sha256', models.TextField()),
                ('body', models.JSONField(default=dict)),
            ],
            options={
                'verbose_name': 'json_document',
                'verbose_name_plural': 'json_document',
                'db_table': 'obe_json_document',
                'ordering': ['id'],
                'unique_together': {('json_file', 'json_key')},
            },
        ),
        migrations.AddField(
            model_name='formulapolicy',
            name='parameters',
            field=models.ForeignKey(db_column='parameters_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.jsondocument'),
        ),
        migrations.AddField(
            model_name='aisuggestion',
            name='input',
            field=models.ForeignKey(db_column='input_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.jsondocument'),
        ),
        migrations.AddField(
            model_name='aisuggestion',
            name='output',
            field=models.ForeignKey(db_column='output_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.jsondocument'),
        ),
        migrations.CreateModel(
            name='KnowledgeArea',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('name', models.TextField()),
                ('curriculum', models.ForeignKey(db_column='curriculum_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.curriculum')),
            ],
            options={
                'verbose_name': 'knowledge_area',
                'verbose_name_plural': 'knowledge_area',
                'db_table': 'obe_knowledge_area',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='CourseKnowledgeMap',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('curriculum_course', models.ForeignKey(db_column='curriculum_course_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.curriculumcourse')),
                ('knowledge_area', models.ForeignKey(db_column='knowledge_area_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.knowledgearea')),
            ],
            options={
                'verbose_name': 'course_knowledge_map',
                'verbose_name_plural': 'course_knowledge_map',
                'db_table': 'obe_course_knowledge_map',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='LoginProfile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('domain_user', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='obe.appuser')),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='OutcomeTarget',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('target_percent', models.DecimalField(decimal_places=8, max_digits=20)),
                ('threshold', models.DecimalField(decimal_places=8, max_digits=20)),
                ('set_at', models.DateTimeField()),
                ('cpl', models.ForeignKey(blank=True, db_column='cpl_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cpl')),
                ('cpmk', models.ForeignKey(blank=True, db_column='cpmk_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cpmk')),
                ('formula', models.ForeignKey(db_column='formula_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.formulapolicy')),
                ('set_by', models.ForeignKey(db_column='set_by', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
            ],
            options={
                'verbose_name': 'outcome_target',
                'verbose_name_plural': 'outcome_target',
                'db_table': 'obe_outcome_target',
                'ordering': ['id'],
            },
        ),
        migrations.AddField(
            model_name='achievement',
            name='target_ref',
            field=models.ForeignKey(db_column='target_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.outcometarget'),
        ),
        migrations.CreateModel(
            name='Period',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('starts_on', models.DateField()),
                ('ends_on', models.DateField()),
                ('closed_at', models.DateTimeField(blank=True, null=True)),
            ],
            options={
                'verbose_name': 'period',
                'verbose_name_plural': 'period',
                'db_table': 'obe_period',
                'ordering': ['id'],
                'unique_together': {('code',)},
            },
        ),
        migrations.AddField(
            model_name='outcometarget',
            name='period',
            field=models.ForeignKey(db_column='period_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.period'),
        ),
        migrations.AddField(
            model_name='classsection',
            name='period',
            field=models.ForeignKey(db_column='period_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.period'),
        ),
        migrations.CreateModel(
            name='Program',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('name', models.TextField()),
            ],
            options={
                'verbose_name': 'program',
                'verbose_name_plural': 'program',
                'db_table': 'obe_program',
                'ordering': ['id'],
                'unique_together': {('code',)},
            },
        ),
        migrations.AddField(
            model_name='formulapolicy',
            name='program',
            field=models.ForeignKey(db_column='program_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.program'),
        ),
        migrations.AddField(
            model_name='curriculum',
            name='program',
            field=models.ForeignKey(db_column='program_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.program'),
        ),
        migrations.AddField(
            model_name='course',
            name='program',
            field=models.ForeignKey(db_column='program_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.program'),
        ),
        migrations.AddField(
            model_name='cohort',
            name='program',
            field=models.ForeignKey(db_column='program_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.program'),
        ),
        migrations.CreateModel(
            name='Role',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('name', models.TextField()),
            ],
            options={
                'verbose_name': 'role',
                'verbose_name_plural': 'role',
                'db_table': 'obe_role',
                'ordering': ['id'],
                'unique_together': {('code',)},
            },
        ),
        migrations.CreateModel(
            name='Rps',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('version', models.IntegerField()),
                ('title', models.TextField()),
                ('status', models.TextField()),
                ('submitted_at', models.DateTimeField(blank=True, null=True)),
                ('verified_at', models.DateTimeField(blank=True, null=True)),
                ('author', models.ForeignKey(db_column='author_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
                ('class_ref', models.ForeignKey(db_column='class_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.classsection')),
                ('verified_by', models.ForeignKey(blank=True, db_column='verified_by', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
            ],
            options={
                'verbose_name': 'rps',
                'verbose_name_plural': 'rps',
                'db_table': 'obe_rps',
                'ordering': ['id'],
            },
        ),
        migrations.AddField(
            model_name='evidence',
            name='rps',
            field=models.ForeignKey(blank=True, db_column='rps_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rps'),
        ),
        migrations.AddField(
            model_name='assessment',
            name='rps',
            field=models.ForeignKey(db_column='rps_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rps'),
        ),
        migrations.CreateModel(
            name='Approval',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('from_status', models.TextField()),
                ('to_status', models.TextField()),
                ('comment', models.TextField()),
                ('decided_at', models.DateTimeField()),
                ('reviewer', models.ForeignKey(db_column='reviewer_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
                ('submitted_by', models.ForeignKey(db_column='submitted_by', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
                ('cqi', models.ForeignKey(blank=True, db_column='cqi_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cqi')),
                ('curriculum', models.ForeignKey(blank=True, db_column='curriculum_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.curriculum')),
                ('rps', models.ForeignKey(blank=True, db_column='rps_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rps')),
            ],
            options={
                'verbose_name': 'approval',
                'verbose_name_plural': 'approval',
                'db_table': 'obe_approval',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='AiContextRef',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('suggestion', models.ForeignKey(db_column='suggestion_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.aisuggestion')),
                ('assessment', models.ForeignKey(blank=True, db_column='assessment_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.assessment')),
                ('cpl', models.ForeignKey(blank=True, db_column='cpl_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cpl')),
                ('cpmk', models.ForeignKey(blank=True, db_column='cpmk_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cpmk')),
                ('cqi', models.ForeignKey(blank=True, db_column='cqi_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cqi')),
                ('rps', models.ForeignKey(blank=True, db_column='rps_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rps')),
            ],
            options={
                'verbose_name': 'ai_context_ref',
                'verbose_name_plural': 'ai_context_ref',
                'db_table': 'obe_ai_context_ref',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='RpsCpmk',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('cpmk', models.ForeignKey(db_column='cpmk_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cpmk')),
                ('rps', models.ForeignKey(db_column='rps_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rps')),
            ],
            options={
                'verbose_name': 'rps_cpmk',
                'verbose_name_plural': 'rps_cpmk',
                'db_table': 'obe_rps_cpmk',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='CpmkCplMap',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('contribution', models.DecimalField(decimal_places=8, max_digits=20)),
                ('rationale', models.TextField()),
                ('status', models.TextField()),
                ('course_cpl_map', models.ForeignKey(db_column='course_cpl_map_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.coursecplmap')),
                ('rps_cpmk', models.ForeignKey(db_column='rps_cpmk_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rpscpmk')),
            ],
            options={
                'verbose_name': 'cpmk_cpl_map',
                'verbose_name_plural': 'cpmk_cpl_map',
                'db_table': 'obe_cpmk_cpl_map',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='AssessmentCpmkMap',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('weight', models.DecimalField(decimal_places=8, max_digits=20)),
                ('assessment', models.ForeignKey(db_column='assessment_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.assessment')),
                ('rps_cpmk', models.ForeignKey(db_column='rps_cpmk_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rpscpmk')),
            ],
            options={
                'verbose_name': 'assessment_cpmk_map',
                'verbose_name_plural': 'assessment_cpmk_map',
                'db_table': 'obe_assessment_cpmk_map',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='RpsMeeting',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('week', models.IntegerField()),
                ('topic', models.TextField()),
                ('method', models.TextField()),
                ('minutes', models.IntegerField()),
                ('rps', models.ForeignKey(db_column='rps_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rps')),
            ],
            options={
                'verbose_name': 'rps_meeting',
                'verbose_name_plural': 'rps_meeting',
                'db_table': 'obe_rps_meeting',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='MeetingAssessment',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('assessment', models.ForeignKey(db_column='assessment_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.assessment')),
                ('meeting', models.ForeignKey(db_column='meeting_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rpsmeeting')),
            ],
            options={
                'verbose_name': 'meeting_assessment',
                'verbose_name_plural': 'meeting_assessment',
                'db_table': 'obe_meeting_assessment',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='LearningMaterial',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('title', models.TextField()),
                ('reference_text', models.TextField()),
                ('meeting', models.ForeignKey(db_column='meeting_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rpsmeeting')),
            ],
            options={
                'verbose_name': 'learning_material',
                'verbose_name_plural': 'learning_material',
                'db_table': 'obe_learning_material',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Rubric',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('version', models.IntegerField()),
                ('name', models.TextField()),
                ('status', models.TextField()),
                ('assessment', models.ForeignKey(db_column='assessment_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.assessment')),
            ],
            options={
                'verbose_name': 'rubric',
                'verbose_name_plural': 'rubric',
                'db_table': 'obe_rubric',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='RubricItem',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('criterion', models.TextField()),
                ('max_score', models.DecimalField(decimal_places=8, max_digits=20)),
                ('rubric', models.ForeignKey(db_column='rubric_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rubric')),
            ],
            options={
                'verbose_name': 'rubric_item',
                'verbose_name_plural': 'rubric_item',
                'db_table': 'obe_rubric_item',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='RubricLevel',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('level', models.IntegerField()),
                ('descriptor', models.TextField()),
                ('min_points', models.DecimalField(decimal_places=8, max_digits=20)),
                ('max_points', models.DecimalField(decimal_places=8, max_digits=20)),
                ('rubric_item', models.ForeignKey(db_column='rubric_item_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rubricitem')),
            ],
            options={
                'verbose_name': 'rubric_level',
                'verbose_name_plural': 'rubric_level',
                'db_table': 'obe_rubric_level',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Score',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('attempt', models.IntegerField()),
                ('raw_score', models.DecimalField(decimal_places=8, max_digits=20)),
                ('rubric_score_total', models.DecimalField(decimal_places=8, max_digits=20)),
                ('status', models.TextField()),
                ('released_at', models.DateTimeField(blank=True, null=True)),
                ('assessment', models.ForeignKey(db_column='assessment_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.assessment')),
                ('enrollment', models.ForeignKey(db_column='enrollment_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.enrollment')),
                ('graded_by', models.ForeignKey(db_column='graded_by', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
            ],
            options={
                'verbose_name': 'score',
                'verbose_name_plural': 'score',
                'db_table': 'obe_score',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='RubricScore',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('points', models.DecimalField(decimal_places=8, max_digits=20)),
                ('feedback', models.TextField()),
                ('rubric_item', models.ForeignKey(db_column='rubric_item_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rubricitem')),
                ('score', models.ForeignKey(db_column='score_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.score')),
            ],
            options={
                'verbose_name': 'rubric_score',
                'verbose_name_plural': 'rubric_score',
                'db_table': 'obe_rubric_score',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='AuditLog',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('action', models.TextField()),
                ('timestamp', models.DateTimeField()),
                ('actor', models.ForeignKey(db_column='actor_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
                ('ai_suggestion', models.ForeignKey(blank=True, db_column='ai_suggestion_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.aisuggestion')),
                ('cqi', models.ForeignKey(blank=True, db_column='cqi_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cqi')),
                ('curriculum', models.ForeignKey(blank=True, db_column='curriculum_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.curriculum')),
                ('formula', models.ForeignKey(blank=True, db_column='formula_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.formulapolicy')),
                ('snapshot', models.ForeignKey(db_column='snapshot_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.jsondocument')),
                ('rps', models.ForeignKey(blank=True, db_column='rps_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rps')),
                ('score', models.ForeignKey(blank=True, db_column='score_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.score')),
            ],
            options={
                'verbose_name': 'audit_log',
                'verbose_name_plural': 'audit_log',
                'db_table': 'obe_audit_log',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='AchievementSource',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('coefficient', models.DecimalField(decimal_places=8, max_digits=20)),
                ('standardized_score', models.DecimalField(decimal_places=8, max_digits=20)),
                ('achievement', models.ForeignKey(db_column='achievement_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.achievement')),
                ('assessment_map', models.ForeignKey(db_column='assessment_map_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.assessmentcpmkmap')),
                ('cpmk_cpl_map', models.ForeignKey(blank=True, db_column='cpmk_cpl_map_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cpmkcplmap')),
                ('score', models.ForeignKey(db_column='score_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.score')),
            ],
            options={
                'verbose_name': 'achievement_source',
                'verbose_name_plural': 'achievement_source',
                'db_table': 'obe_achievement_source',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Session',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('token_hash', models.TextField()),
                ('expires_at', models.DateTimeField()),
                ('revoked_at', models.DateTimeField(blank=True, null=True)),
                ('user', models.ForeignKey(db_column='user_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
            ],
            options={
                'verbose_name': 'session',
                'verbose_name_plural': 'session',
                'db_table': 'obe_session',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Student',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('nim', models.TextField()),
                ('status', models.TextField()),
                ('cohort', models.ForeignKey(db_column='cohort_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.cohort')),
                ('user', models.ForeignKey(db_column='user_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
            ],
            options={
                'verbose_name': 'student',
                'verbose_name_plural': 'student',
                'db_table': 'obe_student',
                'ordering': ['id'],
            },
        ),
        migrations.AddField(
            model_name='enrollment',
            name='student',
            field=models.ForeignKey(db_column='student_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.student'),
        ),
        migrations.AddField(
            model_name='achievement',
            name='student',
            field=models.ForeignKey(blank=True, db_column='student_id', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.student'),
        ),
        migrations.CreateModel(
            name='StudentAdvisor',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('starts_on', models.DateField()),
                ('ends_on', models.DateField(blank=True, null=True)),
                ('advisor', models.ForeignKey(db_column='advisor_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
                ('student', models.ForeignKey(db_column='student_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.student')),
            ],
            options={
                'verbose_name': 'student_advisor',
                'verbose_name_plural': 'student_advisor',
                'db_table': 'obe_student_advisor',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='SubCpmk',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('code', models.TextField()),
                ('statement', models.TextField()),
                ('bloom_domain', models.TextField()),
                ('bloom_level', models.IntegerField()),
                ('rps_cpmk', models.ForeignKey(db_column='rps_cpmk_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rpscpmk')),
            ],
            options={
                'verbose_name': 'sub_cpmk',
                'verbose_name_plural': 'sub_cpmk',
                'db_table': 'obe_sub_cpmk',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='MeetingSubCpmk',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('meeting', models.ForeignKey(db_column='meeting_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.rpsmeeting')),
                ('sub_cpmk', models.ForeignKey(db_column='sub_cpmk_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.subcpmk')),
            ],
            options={
                'verbose_name': 'meeting_sub_cpmk',
                'verbose_name_plural': 'meeting_sub_cpmk',
                'db_table': 'obe_meeting_sub_cpmk',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='TeachingAssignment',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('responsibility', models.TextField()),
                ('class_ref', models.ForeignKey(db_column='class_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.classsection')),
                ('user', models.ForeignKey(db_column='user_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
            ],
            options={
                'verbose_name': 'teaching_assignment',
                'verbose_name_plural': 'teaching_assignment',
                'db_table': 'obe_teaching_assignment',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='UserRole',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('program', models.ForeignKey(db_column='program_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.program')),
                ('role', models.ForeignKey(db_column='role_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.role')),
                ('user', models.ForeignKey(db_column='user_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.appuser')),
            ],
            options={
                'verbose_name': 'user_role',
                'verbose_name_plural': 'user_role',
                'db_table': 'obe_user_role',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='AchievementMember',
            fields=[
                ('id', models.CharField(default=uuid.uuid4, editable=False, max_length=64, primary_key=True, serialize=False)),
                ('achievement', models.ForeignKey(db_column='achievement_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.achievement')),
                ('member', models.ForeignKey(db_column='member_id', on_delete=django.db.models.deletion.PROTECT, related_name='+', to='obe.achievement')),
            ],
            options={
                'verbose_name': 'achievement_member',
                'verbose_name_plural': 'achievement_member',
                'db_table': 'obe_achievement_member',
                'ordering': ['id'],
                'unique_together': {('achievement', 'member')},
            },
        ),
        migrations.AddConstraint(
            model_name='coursecplmap',
            constraint=models.CheckConstraint(condition=models.Q(('contribution__gt', 0), ('contribution__lte', 1)), name='course_cpl_map_check_0'),
        ),
        migrations.AlterUniqueTogether(
            name='coursecplmap',
            unique_together={('curriculum_course', 'cpl', 'version')},
        ),
        migrations.AlterUniqueTogether(
            name='graduateprofile',
            unique_together={('curriculum', 'code')},
        ),
        migrations.AlterUniqueTogether(
            name='cplprofilemap',
            unique_together={('cpl', 'profile')},
        ),
        migrations.AddConstraint(
            model_name='aisuggestion',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('applied_at__isnull', True), ('decided_at__isnull', True), ('decided_by__isnull', True), ('decision', 'Pending')), models.Q(('decided_at__isnull', False), ('decided_by__isnull', False), ('decision__in', ['Accepted', 'Edited', 'Rejected'])), _connector='OR'), name='ai_suggestion_check_0'),
        ),
        migrations.AddConstraint(
            model_name='aisuggestion',
            constraint=models.CheckConstraint(condition=models.Q(('applied_at__isnull', True), ('decision__in', ['Accepted', 'Edited']), _connector='OR'), name='ai_suggestion_check_1'),
        ),
        migrations.AlterUniqueTogether(
            name='knowledgearea',
            unique_together={('curriculum', 'code')},
        ),
        migrations.AlterUniqueTogether(
            name='courseknowledgemap',
            unique_together={('curriculum_course', 'knowledge_area')},
        ),
        migrations.AddConstraint(
            model_name='outcometarget',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('cpl_id__isnull', False), ('cpmk_id__isnull', True)), models.Q(('cpl_id__isnull', True), ('cpmk_id__isnull', False)), _connector='OR'), name='outcome_target_check_0'),
        ),
        migrations.AlterUniqueTogether(
            name='classsection',
            unique_together={('curriculum_course', 'period', 'code')},
        ),
        migrations.AlterUniqueTogether(
            name='formulapolicy',
            unique_together={('program', 'code', 'version')},
        ),
        migrations.AlterUniqueTogether(
            name='curriculum',
            unique_together={('program', 'code', 'version')},
        ),
        migrations.AlterUniqueTogether(
            name='course',
            unique_together={('program', 'code')},
        ),
        migrations.AlterUniqueTogether(
            name='cohort',
            unique_together={('program', 'entry_year')},
        ),
        migrations.AddConstraint(
            model_name='rps',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('status', 'Verified'), _negated=True), models.Q(('verified_at__isnull', False), ('verified_by__isnull', False), models.Q(('author', models.F('verified_by')), _negated=True)), _connector='OR'), name='rps_check_0'),
        ),
        migrations.AlterUniqueTogether(
            name='rps',
            unique_together={('class_ref', 'version')},
        ),
        migrations.AddConstraint(
            model_name='evidence',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('assessment_id__isnull', True), ('cqi_action_id__isnull', True), ('rps_id__isnull', False)), models.Q(('assessment_id__isnull', False), ('cqi_action_id__isnull', True), ('rps_id__isnull', True)), models.Q(('assessment_id__isnull', True), ('cqi_action_id__isnull', False), ('rps_id__isnull', True)), _connector='OR'), name='evidence_check_0'),
        ),
        migrations.AlterUniqueTogether(
            name='evidence',
            unique_together={('storage_key',)},
        ),
        migrations.AddConstraint(
            model_name='assessment',
            constraint=models.CheckConstraint(condition=models.Q(('course_weight__gt', 0), ('course_weight__lte', 1)), name='assessment_check_0'),
        ),
        migrations.AddConstraint(
            model_name='assessment',
            constraint=models.CheckConstraint(condition=models.Q(('max_score__gt', 0)), name='assessment_check_1'),
        ),
        migrations.AlterUniqueTogether(
            name='assessment',
            unique_together={('rps', 'code')},
        ),
        migrations.AddConstraint(
            model_name='approval',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('cqi_id__isnull', True), ('curriculum_id__isnull', False), ('rps_id__isnull', True)), models.Q(('cqi_id__isnull', True), ('curriculum_id__isnull', True), ('rps_id__isnull', False)), models.Q(('cqi_id__isnull', False), ('curriculum_id__isnull', True), ('rps_id__isnull', True)), _connector='OR'), name='approval_check_0'),
        ),
        migrations.AddConstraint(
            model_name='approval',
            constraint=models.CheckConstraint(condition=models.Q(('submitted_by', models.F('reviewer')), _negated=True), name='approval_check_1'),
        ),
        migrations.AddConstraint(
            model_name='aicontextref',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('assessment_id__isnull', True), ('cpl_id__isnull', False), ('cpmk_id__isnull', True), ('cqi_id__isnull', True), ('rps_id__isnull', True)), models.Q(('assessment_id__isnull', True), ('cpl_id__isnull', True), ('cpmk_id__isnull', False), ('cqi_id__isnull', True), ('rps_id__isnull', True)), models.Q(('assessment_id__isnull', False), ('cpl_id__isnull', True), ('cpmk_id__isnull', True), ('cqi_id__isnull', True), ('rps_id__isnull', True)), models.Q(('assessment_id__isnull', True), ('cpl_id__isnull', True), ('cpmk_id__isnull', True), ('cqi_id__isnull', True), ('rps_id__isnull', False)), models.Q(('assessment_id__isnull', True), ('cpl_id__isnull', True), ('cpmk_id__isnull', True), ('cqi_id__isnull', False), ('rps_id__isnull', True)), _connector='OR'), name='ai_context_ref_check_0'),
        ),
        migrations.AlterUniqueTogether(
            name='rpscpmk',
            unique_together={('rps', 'cpmk')},
        ),
        migrations.AddConstraint(
            model_name='cpmkcplmap',
            constraint=models.CheckConstraint(condition=models.Q(('contribution__gt', 0), ('contribution__lte', 1)), name='cpmk_cpl_map_check_0'),
        ),
        migrations.AlterUniqueTogether(
            name='cpmkcplmap',
            unique_together={('rps_cpmk', 'course_cpl_map')},
        ),
        migrations.AddConstraint(
            model_name='assessmentcpmkmap',
            constraint=models.CheckConstraint(condition=models.Q(('weight__gt', 0), ('weight__lte', 1)), name='assessment_cpmk_m_check_0'),
        ),
        migrations.AlterUniqueTogether(
            name='assessmentcpmkmap',
            unique_together={('assessment', 'rps_cpmk')},
        ),
        migrations.AddConstraint(
            model_name='rpsmeeting',
            constraint=models.CheckConstraint(condition=models.Q(('week__gte', 1), ('week__lte', 16)), name='rps_meeting_check_0'),
        ),
        migrations.AlterUniqueTogether(
            name='rpsmeeting',
            unique_together={('rps', 'week')},
        ),
        migrations.AlterUniqueTogether(
            name='meetingassessment',
            unique_together={('meeting', 'assessment')},
        ),
        migrations.AlterUniqueTogether(
            name='rubric',
            unique_together={('assessment', 'version')},
        ),
        migrations.AddConstraint(
            model_name='rubricitem',
            constraint=models.CheckConstraint(condition=models.Q(('max_score__gt', 0)), name='rubric_item_check_0'),
        ),
        migrations.AlterUniqueTogether(
            name='rubriclevel',
            unique_together={('rubric_item', 'level')},
        ),
        migrations.AddConstraint(
            model_name='score',
            constraint=models.CheckConstraint(condition=models.Q(('raw_score__gte', 0)), name='score_check_0'),
        ),
        migrations.AddConstraint(
            model_name='score',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('status', 'Released'), _negated=True), ('released_at__isnull', False), _connector='OR'), name='score_check_1'),
        ),
        migrations.AlterUniqueTogether(
            name='score',
            unique_together={('enrollment', 'assessment', 'attempt')},
        ),
        migrations.AlterUniqueTogether(
            name='rubricscore',
            unique_together={('score', 'rubric_item')},
        ),
        migrations.AddConstraint(
            model_name='auditlog',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('ai_suggestion_id__isnull', True), ('cqi_id__isnull', True), ('curriculum_id__isnull', False), ('formula_id__isnull', True), ('rps_id__isnull', True), ('score_id__isnull', True)), models.Q(('ai_suggestion_id__isnull', True), ('cqi_id__isnull', True), ('curriculum_id__isnull', True), ('formula_id__isnull', True), ('rps_id__isnull', False), ('score_id__isnull', True)), models.Q(('ai_suggestion_id__isnull', True), ('cqi_id__isnull', True), ('curriculum_id__isnull', True), ('formula_id__isnull', True), ('rps_id__isnull', True), ('score_id__isnull', False)), models.Q(('ai_suggestion_id__isnull', True), ('cqi_id__isnull', False), ('curriculum_id__isnull', True), ('formula_id__isnull', True), ('rps_id__isnull', True), ('score_id__isnull', True)), models.Q(('ai_suggestion_id__isnull', False), ('cqi_id__isnull', True), ('curriculum_id__isnull', True), ('formula_id__isnull', True), ('rps_id__isnull', True), ('score_id__isnull', True)), models.Q(('ai_suggestion_id__isnull', True), ('cqi_id__isnull', True), ('curriculum_id__isnull', True), ('formula_id__isnull', False), ('rps_id__isnull', True), ('score_id__isnull', True)), _connector='OR'), name='audit_log_check_0'),
        ),
        migrations.AddConstraint(
            model_name='achievementsource',
            constraint=models.CheckConstraint(condition=models.Q(('coefficient__gt', 0), ('coefficient__lte', 1)), name='achievement_sourc_check_0'),
        ),
        migrations.AlterUniqueTogether(
            name='achievementsource',
            unique_together={('achievement', 'score', 'assessment_map', 'cpmk_cpl_map')},
        ),
        migrations.AlterUniqueTogether(
            name='session',
            unique_together={('token_hash',)},
        ),
        migrations.AlterUniqueTogether(
            name='student',
            unique_together={('nim',), ('user',)},
        ),
        migrations.AlterUniqueTogether(
            name='enrollment',
            unique_together={('class_ref', 'student')},
        ),
        migrations.AddConstraint(
            model_name='achievement',
            constraint=models.CheckConstraint(condition=models.Q(('value__gte', 0), ('value__lte', 100)), name='achievement_check_0'),
        ),
        migrations.AddConstraint(
            model_name='achievement',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('scope', 'Student'), ('student__isnull', False), ('unit', 'score_0_100')), models.Q(('scope', 'Class'), ('student__isnull', True), ('unit', 'percent_students')), _connector='OR'), name='achievement_check_1'),
        ),
        migrations.AlterUniqueTogether(
            name='studentadvisor',
            unique_together={('student', 'starts_on')},
        ),
        migrations.AlterUniqueTogether(
            name='subcpmk',
            unique_together={('rps_cpmk', 'code')},
        ),
        migrations.AlterUniqueTogether(
            name='meetingsubcpmk',
            unique_together={('meeting', 'sub_cpmk')},
        ),
        migrations.AlterUniqueTogether(
            name='teachingassignment',
            unique_together={('class_ref', 'user')},
        ),
        migrations.AlterUniqueTogether(
            name='userrole',
            unique_together={('user', 'role', 'program')},
        ),
    ]
