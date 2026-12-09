import uuid
from django.conf import settings
from django.db import models
from django.db.models import Q, F

class DomainModel(models.Model):
    class Meta:
        abstract = True
    def __str__(self):
        return str(getattr(self,'code',None) or getattr(self,'name',None) or getattr(self,'title',None) or self.pk)

class Program(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    code = models.TextField(null=False, blank=False)
    name = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_program"
        verbose_name = "program"
        verbose_name_plural = "program"
        ordering = ["id"]
        unique_together = (('code',),)

class AppUser(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    name = models.TextField(null=False, blank=False)
    email = models.TextField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_app_user"
        verbose_name = "app_user"
        verbose_name_plural = "app_user"
        ordering = ["id"]
        unique_together = (('email',),)

class Role(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    code = models.TextField(null=False, blank=False)
    name = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_role"
        verbose_name = "role"
        verbose_name_plural = "role"
        ordering = ["id"]
        unique_together = (('code',),)

class UserRole(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="user_id", null=False, blank=False)
    role = models.ForeignKey("Role", on_delete=models.PROTECT, related_name="+", db_column="role_id", null=False, blank=False)
    program = models.ForeignKey("Program", on_delete=models.PROTECT, related_name="+", db_column="program_id", null=False, blank=False)
    class Meta:
        db_table = "obe_user_role"
        verbose_name = "user_role"
        verbose_name_plural = "user_role"
        ordering = ["id"]
        unique_together = (('user', 'role', 'program'),)

class Session(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="user_id", null=False, blank=False)
    token_hash = models.TextField(null=False, blank=False)
    expires_at = models.DateTimeField(null=False, blank=False)
    revoked_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "obe_session"
        verbose_name = "session"
        verbose_name_plural = "session"
        ordering = ["id"]
        unique_together = (('token_hash',),)

class Period(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    code = models.TextField(null=False, blank=False)
    starts_on = models.DateField(null=False, blank=False)
    ends_on = models.DateField(null=False, blank=False)
    closed_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "obe_period"
        verbose_name = "period"
        verbose_name_plural = "period"
        ordering = ["id"]
        unique_together = (('code',),)

class Curriculum(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    program = models.ForeignKey("Program", on_delete=models.PROTECT, related_name="+", db_column="program_id", null=False, blank=False)
    code = models.TextField(null=False, blank=False)
    version = models.IntegerField(null=False, blank=False)
    # Anggaran poin kurikulum: jumlah SKS minimum kelulusan. Dibagi ke CPL
    # proporsional SKS mata kuliah yang memetakannya.
    total_points = models.DecimalField(max_digits=20, decimal_places=8, default=144)
    status = models.TextField(null=False, blank=False)
    owner = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="owner_id", null=False, blank=False)
    approved_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "obe_curriculum"
        verbose_name = "curriculum"
        verbose_name_plural = "curriculum"
        ordering = ["id"]
        unique_together = (('program', 'code', 'version'),)

class Cohort(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    program = models.ForeignKey("Program", on_delete=models.PROTECT, related_name="+", db_column="program_id", null=False, blank=False)
    curriculum = models.ForeignKey("Curriculum", on_delete=models.PROTECT, related_name="+", db_column="curriculum_id", null=False, blank=False)
    entry_year = models.IntegerField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_cohort"
        verbose_name = "cohort"
        verbose_name_plural = "cohort"
        ordering = ["id"]
        unique_together = (('program', 'entry_year'),)

class GraduateProfile(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    curriculum = models.ForeignKey("Curriculum", on_delete=models.PROTECT, related_name="+", db_column="curriculum_id", null=False, blank=False)
    code = models.TextField(null=False, blank=False)
    statement = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_graduate_profile"
        verbose_name = "graduate_profile"
        verbose_name_plural = "graduate_profile"
        ordering = ["id"]
        unique_together = (('curriculum', 'code'),)

class Cpl(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    curriculum = models.ForeignKey("Curriculum", on_delete=models.PROTECT, related_name="+", db_column="curriculum_id", null=False, blank=False)
    code = models.TextField(null=False, blank=False)
    statement = models.TextField(null=False, blank=False)
    version = models.IntegerField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    owner = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="owner_id", null=False, blank=False)
    class Meta:
        db_table = "obe_cpl"
        verbose_name = "cpl"
        verbose_name_plural = "cpl"
        ordering = ["id"]
        unique_together = (('curriculum', 'code', 'version'),)

class CplProfileMap(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    cpl = models.ForeignKey("Cpl", on_delete=models.PROTECT, related_name="+", db_column="cpl_id", null=False, blank=False)
    profile = models.ForeignKey("GraduateProfile", on_delete=models.PROTECT, related_name="+", db_column="profile_id", null=False, blank=False)
    rationale = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_cpl_profile_map"
        verbose_name = "cpl_profile_map"
        verbose_name_plural = "cpl_profile_map"
        ordering = ["id"]
        unique_together = (('cpl', 'profile'),)

class KnowledgeArea(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    curriculum = models.ForeignKey("Curriculum", on_delete=models.PROTECT, related_name="+", db_column="curriculum_id", null=False, blank=False)
    code = models.TextField(null=False, blank=False)
    name = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_knowledge_area"
        verbose_name = "knowledge_area"
        verbose_name_plural = "knowledge_area"
        ordering = ["id"]
        unique_together = (('curriculum', 'code'),)

class Course(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    program = models.ForeignKey("Program", on_delete=models.PROTECT, related_name="+", db_column="program_id", null=False, blank=False)
    code = models.TextField(null=False, blank=False)
    name = models.TextField(null=False, blank=False)
    credits = models.IntegerField(null=False, blank=False)
    class Meta:
        db_table = "obe_course"
        verbose_name = "course"
        verbose_name_plural = "course"
        ordering = ["id"]
        unique_together = (('program', 'code'),)

class CurriculumCourse(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    curriculum = models.ForeignKey("Curriculum", on_delete=models.PROTECT, related_name="+", db_column="curriculum_id", null=False, blank=False)
    course = models.ForeignKey("Course", on_delete=models.PROTECT, related_name="+", db_column="course_id", null=False, blank=False)
    semester = models.IntegerField(null=False, blank=False)
    class Meta:
        db_table = "obe_curriculum_course"
        verbose_name = "curriculum_course"
        verbose_name_plural = "curriculum_course"
        ordering = ["id"]
        unique_together = (('curriculum', 'course'),)

class CourseKnowledgeMap(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    curriculum_course = models.ForeignKey("CurriculumCourse", on_delete=models.PROTECT, related_name="+", db_column="curriculum_course_id", null=False, blank=False)
    knowledge_area = models.ForeignKey("KnowledgeArea", on_delete=models.PROTECT, related_name="+", db_column="knowledge_area_id", null=False, blank=False)
    class Meta:
        db_table = "obe_course_knowledge_map"
        verbose_name = "course_knowledge_map"
        verbose_name_plural = "course_knowledge_map"
        ordering = ["id"]
        unique_together = (('curriculum_course', 'knowledge_area'),)

class CourseCplMap(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    curriculum_course = models.ForeignKey("CurriculumCourse", on_delete=models.PROTECT, related_name="+", db_column="curriculum_course_id", null=False, blank=False)
    cpl = models.ForeignKey("Cpl", on_delete=models.PROTECT, related_name="+", db_column="cpl_id", null=False, blank=False)
    contribution = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    version = models.IntegerField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    rationale = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_course_cpl_map"
        verbose_name = "course_cpl_map"
        verbose_name_plural = "course_cpl_map"
        ordering = ["id"]
        unique_together = (('curriculum_course', 'cpl', 'version'),)
        constraints = [
            models.CheckConstraint(condition=(Q(contribution__gt=0)), name="course_cpl_map_check_0"),
        ]

class ClassSection(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    curriculum_course = models.ForeignKey("CurriculumCourse", on_delete=models.PROTECT, related_name="+", db_column="curriculum_course_id", null=False, blank=False)
    cohort = models.ForeignKey("Cohort", on_delete=models.PROTECT, related_name="+", db_column="cohort_id", null=False, blank=False)
    period = models.ForeignKey("Period", on_delete=models.PROTECT, related_name="+", db_column="period_id", null=False, blank=False)
    code = models.TextField(null=False, blank=False)
    delivery_type = models.TextField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_class_section"
        verbose_name = "class_section"
        verbose_name_plural = "class_section"
        ordering = ["id"]
        unique_together = (('curriculum_course', 'period', 'code'),)

class TeachingAssignment(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    class_ref = models.ForeignKey("ClassSection", on_delete=models.PROTECT, related_name="+", db_column="class_id", null=False, blank=False)
    user = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="user_id", null=False, blank=False)
    responsibility = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_teaching_assignment"
        verbose_name = "teaching_assignment"
        verbose_name_plural = "teaching_assignment"
        ordering = ["id"]
        unique_together = (('class_ref', 'user'),)

class Student(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="user_id", null=False, blank=False)
    cohort = models.ForeignKey("Cohort", on_delete=models.PROTECT, related_name="+", db_column="cohort_id", null=False, blank=False)
    nim = models.TextField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_student"
        verbose_name = "student"
        verbose_name_plural = "student"
        ordering = ["id"]
        unique_together = (('user',), ('nim',))

class StudentAdvisor(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    student = models.ForeignKey("Student", on_delete=models.PROTECT, related_name="+", db_column="student_id", null=False, blank=False)
    advisor = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="advisor_id", null=False, blank=False)
    starts_on = models.DateField(null=False, blank=False)
    ends_on = models.DateField(null=True, blank=True)
    class Meta:
        db_table = "obe_student_advisor"
        verbose_name = "student_advisor"
        verbose_name_plural = "student_advisor"
        ordering = ["id"]
        unique_together = (('student', 'starts_on'),)

class Enrollment(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    class_ref = models.ForeignKey("ClassSection", on_delete=models.PROTECT, related_name="+", db_column="class_id", null=False, blank=False)
    student = models.ForeignKey("Student", on_delete=models.PROTECT, related_name="+", db_column="student_id", null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_enrollment"
        verbose_name = "enrollment"
        verbose_name_plural = "enrollment"
        ordering = ["id"]
        unique_together = (('class_ref', 'student'),)

class Rps(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    class_ref = models.ForeignKey("ClassSection", on_delete=models.PROTECT, related_name="+", db_column="class_id", null=False, blank=False)
    version = models.IntegerField(null=False, blank=False)
    title = models.TextField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    author = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="author_id", null=False, blank=False)
    submitted_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="verified_by", null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "obe_rps"
        verbose_name = "rps"
        verbose_name_plural = "rps"
        ordering = ["id"]
        unique_together = (('class_ref', 'version'),)
        constraints = [
            models.CheckConstraint(condition=(~Q(status="Verified") | (Q(verified_by__isnull=False, verified_at__isnull=False) & ~Q(author=F("verified_by")))), name="rps_check_0"),
        ]

class Cpmk(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    course = models.ForeignKey("Course", on_delete=models.PROTECT, related_name="+", db_column="course_id", null=False, blank=False)
    code = models.TextField(null=False, blank=False)
    statement = models.TextField(null=False, blank=False)
    bloom_domain = models.TextField(null=False, blank=False)
    bloom_level = models.IntegerField(null=False, blank=False)
    version = models.IntegerField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_cpmk"
        verbose_name = "cpmk"
        verbose_name_plural = "cpmk"
        ordering = ["id"]
        unique_together = (('course', 'code', 'version'),)

class RpsCpmk(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    rps = models.ForeignKey("Rps", on_delete=models.PROTECT, related_name="+", db_column="rps_id", null=False, blank=False)
    cpmk = models.ForeignKey("Cpmk", on_delete=models.PROTECT, related_name="+", db_column="cpmk_id", null=False, blank=False)
    class Meta:
        db_table = "obe_rps_cpmk"
        verbose_name = "rps_cpmk"
        verbose_name_plural = "rps_cpmk"
        ordering = ["id"]
        unique_together = (('rps', 'cpmk'),)

class CpmkCplMap(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    rps_cpmk = models.ForeignKey("RpsCpmk", on_delete=models.PROTECT, related_name="+", db_column="rps_cpmk_id", null=False, blank=False)
    course_cpl_map = models.ForeignKey("CourseCplMap", on_delete=models.PROTECT, related_name="+", db_column="course_cpl_map_id", null=False, blank=False)
    contribution = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    rationale = models.TextField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_cpmk_cpl_map"
        verbose_name = "cpmk_cpl_map"
        verbose_name_plural = "cpmk_cpl_map"
        ordering = ["id"]
        unique_together = (('rps_cpmk', 'course_cpl_map'),)
        constraints = [
            models.CheckConstraint(condition=(Q(contribution__gt=0)), name="cpmk_cpl_map_check_0"),
        ]

class SubCpmk(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    rps_cpmk = models.ForeignKey("RpsCpmk", on_delete=models.PROTECT, related_name="+", db_column="rps_cpmk_id", null=False, blank=False)
    code = models.TextField(null=False, blank=False)
    statement = models.TextField(null=False, blank=False)
    bloom_domain = models.TextField(null=False, blank=False)
    bloom_level = models.IntegerField(null=False, blank=False)
    class Meta:
        db_table = "obe_sub_cpmk"
        verbose_name = "sub_cpmk"
        verbose_name_plural = "sub_cpmk"
        ordering = ["id"]
        unique_together = (('rps_cpmk', 'code'),)

class RpsMeeting(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    rps = models.ForeignKey("Rps", on_delete=models.PROTECT, related_name="+", db_column="rps_id", null=False, blank=False)
    week = models.IntegerField(null=False, blank=False)
    topic = models.TextField(null=False, blank=False)
    method = models.TextField(null=False, blank=False)
    minutes = models.IntegerField(null=False, blank=False)
    class Meta:
        db_table = "obe_rps_meeting"
        verbose_name = "rps_meeting"
        verbose_name_plural = "rps_meeting"
        ordering = ["id"]
        unique_together = (('rps', 'week'),)
        constraints = [
            models.CheckConstraint(condition=(Q(week__gte=1,week__lte=16)), name="rps_meeting_check_0"),
        ]

class MeetingSubCpmk(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    meeting = models.ForeignKey("RpsMeeting", on_delete=models.PROTECT, related_name="+", db_column="meeting_id", null=False, blank=False)
    sub_cpmk = models.ForeignKey("SubCpmk", on_delete=models.PROTECT, related_name="+", db_column="sub_cpmk_id", null=False, blank=False)
    class Meta:
        db_table = "obe_meeting_sub_cpmk"
        verbose_name = "meeting_sub_cpmk"
        verbose_name_plural = "meeting_sub_cpmk"
        ordering = ["id"]
        unique_together = (('meeting', 'sub_cpmk'),)

class LearningMaterial(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    meeting = models.ForeignKey("RpsMeeting", on_delete=models.PROTECT, related_name="+", db_column="meeting_id", null=False, blank=False)
    title = models.TextField(null=False, blank=False)
    reference_text = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_learning_material"
        verbose_name = "learning_material"
        verbose_name_plural = "learning_material"
        ordering = ["id"]

class Assessment(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    rps = models.ForeignKey("Rps", on_delete=models.PROTECT, related_name="+", db_column="rps_id", null=False, blank=False)
    code = models.TextField(null=False, blank=False)
    name = models.TextField(null=False, blank=False)
    type = models.TextField(null=False, blank=False)
    course_weight = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    max_score = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    due_at = models.DateTimeField(null=False, blank=False)
    class Meta:
        db_table = "obe_assessment"
        verbose_name = "assessment"
        verbose_name_plural = "assessment"
        ordering = ["id"]
        unique_together = (('rps', 'code'),)
        constraints = [
            models.CheckConstraint(condition=(Q(course_weight__gt=0, course_weight__lte=1)), name="assessment_check_0"),
            models.CheckConstraint(condition=(Q(max_score__gt=0)), name="assessment_check_1"),
        ]

class AssessmentCpmkMap(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    assessment = models.ForeignKey("Assessment", on_delete=models.PROTECT, related_name="+", db_column="assessment_id", null=False, blank=False)
    rps_cpmk = models.ForeignKey("RpsCpmk", on_delete=models.PROTECT, related_name="+", db_column="rps_cpmk_id", null=False, blank=False)
    weight = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    class Meta:
        db_table = "obe_assessment_cpmk_map"
        verbose_name = "assessment_cpmk_map"
        verbose_name_plural = "assessment_cpmk_map"
        ordering = ["id"]
        unique_together = (('assessment', 'rps_cpmk'),)
        constraints = [
            models.CheckConstraint(condition=(Q(weight__gt=0, weight__lte=1)), name="assessment_cpmk_m_check_0"),
        ]

class MeetingAssessment(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    meeting = models.ForeignKey("RpsMeeting", on_delete=models.PROTECT, related_name="+", db_column="meeting_id", null=False, blank=False)
    assessment = models.ForeignKey("Assessment", on_delete=models.PROTECT, related_name="+", db_column="assessment_id", null=False, blank=False)
    class Meta:
        db_table = "obe_meeting_assessment"
        verbose_name = "meeting_assessment"
        verbose_name_plural = "meeting_assessment"
        ordering = ["id"]
        unique_together = (('meeting', 'assessment'),)

class Rubric(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    assessment = models.ForeignKey("Assessment", on_delete=models.PROTECT, related_name="+", db_column="assessment_id", null=False, blank=False)
    version = models.IntegerField(null=False, blank=False)
    name = models.TextField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_rubric"
        verbose_name = "rubric"
        verbose_name_plural = "rubric"
        ordering = ["id"]
        unique_together = (('assessment', 'version'),)

class RubricItem(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    rubric = models.ForeignKey("Rubric", on_delete=models.PROTECT, related_name="+", db_column="rubric_id", null=False, blank=False)
    criterion = models.TextField(null=False, blank=False)
    max_score = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    class Meta:
        db_table = "obe_rubric_item"
        verbose_name = "rubric_item"
        verbose_name_plural = "rubric_item"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=(Q(max_score__gt=0)), name="rubric_item_check_0"),
        ]

class RubricLevel(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    rubric_item = models.ForeignKey("RubricItem", on_delete=models.PROTECT, related_name="+", db_column="rubric_item_id", null=False, blank=False)
    level = models.IntegerField(null=False, blank=False)
    descriptor = models.TextField(null=False, blank=False)
    min_points = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    max_points = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    class Meta:
        db_table = "obe_rubric_level"
        verbose_name = "rubric_level"
        verbose_name_plural = "rubric_level"
        ordering = ["id"]
        unique_together = (('rubric_item', 'level'),)

class Score(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    enrollment = models.ForeignKey("Enrollment", on_delete=models.PROTECT, related_name="+", db_column="enrollment_id", null=False, blank=False)
    assessment = models.ForeignKey("Assessment", on_delete=models.PROTECT, related_name="+", db_column="assessment_id", null=False, blank=False)
    attempt = models.IntegerField(null=False, blank=False)
    raw_score = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    rubric_score_total = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    graded_by = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="graded_by", null=False, blank=False)
    released_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "obe_score"
        verbose_name = "score"
        verbose_name_plural = "score"
        ordering = ["id"]
        unique_together = (('enrollment', 'assessment', 'attempt'),)
        constraints = [
            models.CheckConstraint(condition=(Q(raw_score__gte=0)), name="score_check_0"),
            models.CheckConstraint(condition=(~Q(status="Released") | Q(released_at__isnull=False)), name="score_check_1"),
        ]

class RubricScore(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    score = models.ForeignKey("Score", on_delete=models.PROTECT, related_name="+", db_column="score_id", null=False, blank=False)
    rubric_item = models.ForeignKey("RubricItem", on_delete=models.PROTECT, related_name="+", db_column="rubric_item_id", null=False, blank=False)
    points = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    feedback = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_rubric_score"
        verbose_name = "rubric_score"
        verbose_name_plural = "rubric_score"
        ordering = ["id"]
        unique_together = (('score', 'rubric_item'),)

class JsonDocument(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    kind = models.TextField(null=False, blank=False)
    json_file = models.TextField(null=False, blank=False)
    json_key = models.TextField(null=False, blank=False)
    sha256 = models.TextField(null=False, blank=False)
    body = models.JSONField(default=dict)
    class Meta:
        db_table = "obe_json_document"
        verbose_name = "json_document"
        verbose_name_plural = "json_document"
        ordering = ["id"]
        unique_together = (('json_file', 'json_key'),)


class ImportedDataset(DomainModel):
    """One immutable, auditable import of a historical CPL workbook.

    Historical workbooks contain final course marks and MK-to-CPL weights, but
    not the assessment/CPMK/rubric chain required by ``CalculationRun``.  They
    therefore live in a separate factual layer instead of being disguised as
    assessment-native data.
    """
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    curriculum = models.ForeignKey("Curriculum", on_delete=models.PROTECT, related_name="+", db_column="curriculum_id", null=False, blank=False)
    cohort = models.ForeignKey("Cohort", on_delete=models.PROTECT, related_name="+", db_column="cohort_id", null=False, blank=False)
    source_name = models.TextField(null=False, blank=False)
    source_sha256 = models.CharField(max_length=64, null=False, blank=False, unique=True)
    imported_at = models.DateTimeField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    threshold = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    target_percent = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    notes = models.TextField(null=False, blank=True)
    class Meta:
        db_table = "obe_imported_dataset"
        verbose_name = "imported_dataset"
        verbose_name_plural = "imported_dataset"
        ordering = ["-imported_at", "id"]
        constraints = [
            models.CheckConstraint(condition=Q(threshold__gte=0, threshold__lte=100), name="imported_dataset_threshold_0_100"),
            models.CheckConstraint(condition=Q(target_percent__isnull=True) | Q(target_percent__gte=0, target_percent__lte=100), name="imported_dataset_target_0_100"),
        ]


class ImportedCourseCplMap(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    dataset = models.ForeignKey("ImportedDataset", on_delete=models.PROTECT, related_name="+", db_column="dataset_id", null=False, blank=False)
    class_ref = models.ForeignKey("ClassSection", on_delete=models.PROTECT, related_name="+", db_column="class_id", null=False, blank=False)
    cpl = models.ForeignKey("Cpl", on_delete=models.PROTECT, related_name="+", db_column="cpl_id", null=False, blank=False)
    raw_weight = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    source_sheet = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_imported_course_cpl_map"
        verbose_name = "imported_course_cpl_map"
        verbose_name_plural = "imported_course_cpl_map"
        ordering = ["id"]
        unique_together = (('dataset', 'class_ref', 'cpl'),)
        constraints = [
            models.CheckConstraint(condition=Q(raw_weight__gt=0), name="imported_course_cpl_weight_gt_0"),
        ]


class ImportedCourseResult(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    dataset = models.ForeignKey("ImportedDataset", on_delete=models.PROTECT, related_name="+", db_column="dataset_id", null=False, blank=False)
    class_ref = models.ForeignKey("ClassSection", on_delete=models.PROTECT, related_name="+", db_column="class_id", null=False, blank=False)
    student = models.ForeignKey("Student", on_delete=models.PROTECT, related_name="+", db_column="student_id", null=False, blank=False)
    final_score = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    source_sheet = models.TextField(null=False, blank=False)
    source_row = models.IntegerField(null=False, blank=False)
    class Meta:
        db_table = "obe_imported_course_result"
        verbose_name = "imported_course_result"
        verbose_name_plural = "imported_course_result"
        ordering = ["id"]
        unique_together = (('dataset', 'class_ref', 'student'),)
        constraints = [
            models.CheckConstraint(condition=Q(final_score__gte=0, final_score__lte=100), name="imported_course_result_score_0_100"),
            models.CheckConstraint(condition=Q(source_row__gte=1), name="imported_course_result_row_gt_0"),
        ]


class ImportedCplMeasurement(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    dataset = models.ForeignKey("ImportedDataset", on_delete=models.PROTECT, related_name="+", db_column="dataset_id", null=False, blank=False)
    period = models.ForeignKey("Period", on_delete=models.PROTECT, related_name="+", db_column="period_id", null=False, blank=False)
    student = models.ForeignKey("Student", on_delete=models.PROTECT, related_name="+", db_column="student_id", null=False, blank=False)
    cpl = models.ForeignKey("Cpl", on_delete=models.PROTECT, related_name="+", db_column="cpl_id", null=False, blank=False)
    value = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    weighted_points = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    measured_weight = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    expected_weight = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    coverage_percent = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    threshold = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_imported_cpl_measurement"
        verbose_name = "imported_cpl_measurement"
        verbose_name_plural = "imported_cpl_measurement"
        ordering = ["id"]
        unique_together = (('dataset', 'period', 'student', 'cpl'),)
        constraints = [
            models.CheckConstraint(condition=Q(value__gte=0, value__lte=100), name="imported_cpl_value_0_100"),
            models.CheckConstraint(condition=Q(weighted_points__gte=0), name="imported_cpl_points_gte_0"),
            models.CheckConstraint(condition=Q(measured_weight__gt=0), name="imported_cpl_measured_gt_0"),
            models.CheckConstraint(condition=Q(expected_weight__gt=0), name="imported_cpl_expected_gt_0"),
            models.CheckConstraint(condition=Q(coverage_percent__gte=0, coverage_percent__lte=100), name="imported_cpl_coverage_0_100"),
        ]


class ImportedCplSource(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    measurement = models.ForeignKey("ImportedCplMeasurement", on_delete=models.PROTECT, related_name="+", db_column="measurement_id", null=False, blank=False)
    course_result = models.ForeignKey("ImportedCourseResult", on_delete=models.PROTECT, related_name="+", db_column="course_result_id", null=False, blank=False)
    course_map = models.ForeignKey("ImportedCourseCplMap", on_delete=models.PROTECT, related_name="+", db_column="course_map_id", null=False, blank=False)
    coefficient = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    contribution = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    class Meta:
        db_table = "obe_imported_cpl_source"
        verbose_name = "imported_cpl_source"
        verbose_name_plural = "imported_cpl_source"
        ordering = ["id"]
        unique_together = (('measurement', 'course_result', 'course_map'),)
        constraints = [
            models.CheckConstraint(condition=Q(coefficient__gt=0, coefficient__lte=1), name="imported_cpl_source_coefficient_0_1"),
            models.CheckConstraint(condition=Q(contribution__gte=0, contribution__lte=100), name="imported_cpl_source_contribution_0_100"),
        ]

class FormulaPolicy(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    program = models.ForeignKey("Program", on_delete=models.PROTECT, related_name="+", db_column="program_id", null=False, blank=False)
    code = models.TextField(null=False, blank=False)
    version = models.IntegerField(null=False, blank=False)
    threshold = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    target_percent = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    missing_score_rule = models.TextField(null=False, blank=False)
    draft_rule = models.TextField(null=False, blank=False)
    parameters = models.ForeignKey("JsonDocument", on_delete=models.PROTECT, related_name="+", db_column="parameters_id", null=False, blank=False)
    effective_from = models.DateField(null=False, blank=False)
    class Meta:
        db_table = "obe_formula_policy"
        verbose_name = "formula_policy"
        verbose_name_plural = "formula_policy"
        ordering = ["id"]
        unique_together = (('program', 'code', 'version'),)

class OutcomeTarget(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    period = models.ForeignKey("Period", on_delete=models.PROTECT, related_name="+", db_column="period_id", null=False, blank=False)
    cpl = models.ForeignKey("Cpl", on_delete=models.PROTECT, related_name="+", db_column="cpl_id", null=True, blank=True)
    cpmk = models.ForeignKey("Cpmk", on_delete=models.PROTECT, related_name="+", db_column="cpmk_id", null=True, blank=True)
    formula = models.ForeignKey("FormulaPolicy", on_delete=models.PROTECT, related_name="+", db_column="formula_id", null=False, blank=False)
    target_percent = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    threshold = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    set_by = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="set_by", null=False, blank=False)
    set_at = models.DateTimeField(null=False, blank=False)
    class Meta:
        db_table = "obe_outcome_target"
        verbose_name = "outcome_target"
        verbose_name_plural = "outcome_target"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=(Q(cpl_id__isnull=False, cpmk_id__isnull=True) | Q(cpl_id__isnull=True, cpmk_id__isnull=False)), name="outcome_target_check_0"),
        ]

class CalculationRun(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    class_ref = models.ForeignKey("ClassSection", on_delete=models.PROTECT, related_name="+", db_column="class_id", null=False, blank=False)
    formula = models.ForeignKey("FormulaPolicy", on_delete=models.PROTECT, related_name="+", db_column="formula_id", null=False, blank=False)
    started_at = models.DateTimeField(null=False, blank=False)
    completed_at = models.DateTimeField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    input_sha256 = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_calculation_run"
        verbose_name = "calculation_run"
        verbose_name_plural = "calculation_run"
        ordering = ["id"]

class Achievement(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    run = models.ForeignKey("CalculationRun", on_delete=models.PROTECT, related_name="+", db_column="run_id", null=False, blank=False)
    target_ref = models.ForeignKey("OutcomeTarget", on_delete=models.PROTECT, related_name="+", db_column="target_id", null=False, blank=False)
    scope = models.TextField(null=False, blank=False)
    student = models.ForeignKey("Student", on_delete=models.PROTECT, related_name="+", db_column="student_id", null=True, blank=True)
    value = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    target = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    unit = models.TextField(null=False, blank=False)
    valid_count = models.IntegerField(null=False, blank=False)
    attained_count = models.IntegerField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_achievement"
        verbose_name = "achievement"
        verbose_name_plural = "achievement"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=(Q(value__gte=0,value__lte=100)), name="achievement_check_0"),
            models.CheckConstraint(condition=(Q(scope="Student",student__isnull=False,unit="score_0_100") | Q(scope="Class",student__isnull=True,unit="percent_students")), name="achievement_check_1"),
        ]

class AchievementSource(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    achievement = models.ForeignKey("Achievement", on_delete=models.PROTECT, related_name="+", db_column="achievement_id", null=False, blank=False)
    score = models.ForeignKey("Score", on_delete=models.PROTECT, related_name="+", db_column="score_id", null=False, blank=False)
    assessment_map = models.ForeignKey("AssessmentCpmkMap", on_delete=models.PROTECT, related_name="+", db_column="assessment_map_id", null=False, blank=False)
    cpmk_cpl_map = models.ForeignKey("CpmkCplMap", on_delete=models.PROTECT, related_name="+", db_column="cpmk_cpl_map_id", null=True, blank=True)
    coefficient = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    standardized_score = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    class Meta:
        db_table = "obe_achievement_source"
        verbose_name = "achievement_source"
        verbose_name_plural = "achievement_source"
        ordering = ["id"]
        unique_together = (('achievement', 'score', 'assessment_map', 'cpmk_cpl_map'),)
        constraints = [
            models.CheckConstraint(condition=(Q(coefficient__gt=0, coefficient__lte=1)), name="achievement_sourc_check_0"),
        ]

class AchievementMember(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    achievement = models.ForeignKey("Achievement", on_delete=models.PROTECT, related_name="+", db_column="achievement_id", null=False, blank=False)
    member = models.ForeignKey("Achievement", on_delete=models.PROTECT, related_name="+", db_column="member_id", null=False, blank=False)
    class Meta:
        db_table = "obe_achievement_member"
        verbose_name = "achievement_member"
        verbose_name_plural = "achievement_member"
        ordering = ["id"]
        unique_together = (('achievement', 'member'),)

class Cqi(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    achievement = models.ForeignKey("Achievement", on_delete=models.PROTECT, related_name="+", db_column="achievement_id", null=False, blank=False)
    code = models.TextField(null=False, blank=False)
    finding = models.TextField(null=False, blank=False)
    root_cause = models.TextField(null=False, blank=False)
    disposition = models.TextField(null=False, blank=False)
    owner = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="owner_id", null=False, blank=False)
    due_on = models.DateField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    created_at = models.DateTimeField(null=False, blank=False)
    closed_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "obe_cqi"
        verbose_name = "cqi"
        verbose_name_plural = "cqi"
        ordering = ["id"]
        unique_together = (('code',),)

class CqiAction(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    cqi = models.ForeignKey("Cqi", on_delete=models.PROTECT, related_name="+", db_column="cqi_id", null=False, blank=False)
    action = models.TextField(null=False, blank=False)
    owner = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="owner_id", null=False, blank=False)
    due_on = models.DateField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    expected_evidence = models.TextField(null=False, blank=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "obe_cqi_action"
        verbose_name = "cqi_action"
        verbose_name_plural = "cqi_action"
        ordering = ["id"]

class Evidence(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    rps = models.ForeignKey("Rps", on_delete=models.PROTECT, related_name="+", db_column="rps_id", null=True, blank=True)
    assessment = models.ForeignKey("Assessment", on_delete=models.PROTECT, related_name="+", db_column="assessment_id", null=True, blank=True)
    cqi_action = models.ForeignKey("CqiAction", on_delete=models.PROTECT, related_name="+", db_column="cqi_action_id", null=True, blank=True)
    storage_key = models.TextField(null=False, blank=False)
    filename = models.TextField(null=False, blank=False)
    mime_type = models.TextField(null=False, blank=False)
    sha256 = models.TextField(null=False, blank=False)
    size_bytes = models.IntegerField(null=False, blank=False)
    uploaded_by = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="uploaded_by", null=False, blank=False)
    uploaded_at = models.DateTimeField(null=False, blank=False)
    visibility = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_evidence"
        verbose_name = "evidence"
        verbose_name_plural = "evidence"
        ordering = ["id"]
        unique_together = (('storage_key',),)
        constraints = [
            models.CheckConstraint(condition=(Q(rps_id__isnull=False, assessment_id__isnull=True, cqi_action_id__isnull=True) | Q(rps_id__isnull=True, assessment_id__isnull=False, cqi_action_id__isnull=True) | Q(rps_id__isnull=True, assessment_id__isnull=True, cqi_action_id__isnull=False)), name="evidence_check_0"),
        ]

class CqiVerification(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    cqi = models.ForeignKey("Cqi", on_delete=models.PROTECT, related_name="+", db_column="cqi_id", null=False, blank=False)
    followup_achievement = models.ForeignKey("Achievement", on_delete=models.PROTECT, related_name="+", db_column="followup_achievement_id", null=False, blank=False)
    evidence = models.ForeignKey("Evidence", on_delete=models.PROTECT, related_name="+", db_column="evidence_id", null=False, blank=False)
    verifier = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="verifier_id", null=False, blank=False)
    result = models.TextField(null=False, blank=False)
    note = models.TextField(null=False, blank=False)
    verified_at = models.DateTimeField(null=False, blank=False)
    class Meta:
        db_table = "obe_cqi_verification"
        verbose_name = "cqi_verification"
        verbose_name_plural = "cqi_verification"
        ordering = ["id"]

class Approval(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    curriculum = models.ForeignKey("Curriculum", on_delete=models.PROTECT, related_name="+", db_column="curriculum_id", null=True, blank=True)
    rps = models.ForeignKey("Rps", on_delete=models.PROTECT, related_name="+", db_column="rps_id", null=True, blank=True)
    cqi = models.ForeignKey("Cqi", on_delete=models.PROTECT, related_name="+", db_column="cqi_id", null=True, blank=True)
    submitted_by = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="submitted_by", null=False, blank=False)
    reviewer = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="reviewer_id", null=False, blank=False)
    from_status = models.TextField(null=False, blank=False)
    to_status = models.TextField(null=False, blank=False)
    comment = models.TextField(null=False, blank=False)
    decided_at = models.DateTimeField(null=False, blank=False)
    class Meta:
        db_table = "obe_approval"
        verbose_name = "approval"
        verbose_name_plural = "approval"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=(Q(curriculum_id__isnull=False, rps_id__isnull=True, cqi_id__isnull=True) | Q(curriculum_id__isnull=True, rps_id__isnull=False, cqi_id__isnull=True) | Q(curriculum_id__isnull=True, rps_id__isnull=True, cqi_id__isnull=False)), name="approval_check_0"),
            models.CheckConstraint(condition=(~Q(submitted_by=F("reviewer"))), name="approval_check_1"),
        ]

class AiPrompt(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    feature = models.TextField(null=False, blank=False)
    version = models.IntegerField(null=False, blank=False)
    instruction = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_ai_prompt"
        verbose_name = "ai_prompt"
        verbose_name_plural = "ai_prompt"
        ordering = ["id"]
        unique_together = (('feature', 'version'),)

class AiSuggestion(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    prompt = models.ForeignKey("AiPrompt", on_delete=models.PROTECT, related_name="+", db_column="prompt_id", null=False, blank=False)
    requested_by = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="requested_by", null=False, blank=False)
    provider = models.TextField(null=False, blank=False)
    model_id = models.TextField(null=False, blank=False)
    input = models.ForeignKey("JsonDocument", on_delete=models.PROTECT, related_name="+", db_column="input_id", null=False, blank=False)
    output = models.ForeignKey("JsonDocument", on_delete=models.PROTECT, related_name="+", db_column="output_id", null=False, blank=False)
    decision = models.TextField(null=False, blank=False)
    decided_by = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="decided_by", null=True, blank=True)
    requested_at = models.DateTimeField(null=False, blank=False)
    decided_at = models.DateTimeField(null=True, blank=True)
    applied_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "obe_ai_suggestion"
        verbose_name = "ai_suggestion"
        verbose_name_plural = "ai_suggestion"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=(Q(decision="Pending",decided_by__isnull=True,decided_at__isnull=True,applied_at__isnull=True) | Q(decision__in=["Accepted","Edited","Rejected"],decided_by__isnull=False,decided_at__isnull=False)), name="ai_suggestion_check_0"),
            models.CheckConstraint(condition=(Q(applied_at__isnull=True) | Q(decision__in=["Accepted","Edited"])), name="ai_suggestion_check_1"),
        ]

class AiContextRef(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    suggestion = models.ForeignKey("AiSuggestion", on_delete=models.PROTECT, related_name="+", db_column="suggestion_id", null=False, blank=False)
    cpl = models.ForeignKey("Cpl", on_delete=models.PROTECT, related_name="+", db_column="cpl_id", null=True, blank=True)
    cpmk = models.ForeignKey("Cpmk", on_delete=models.PROTECT, related_name="+", db_column="cpmk_id", null=True, blank=True)
    assessment = models.ForeignKey("Assessment", on_delete=models.PROTECT, related_name="+", db_column="assessment_id", null=True, blank=True)
    rps = models.ForeignKey("Rps", on_delete=models.PROTECT, related_name="+", db_column="rps_id", null=True, blank=True)
    cqi = models.ForeignKey("Cqi", on_delete=models.PROTECT, related_name="+", db_column="cqi_id", null=True, blank=True)
    class Meta:
        db_table = "obe_ai_context_ref"
        verbose_name = "ai_context_ref"
        verbose_name_plural = "ai_context_ref"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=(Q(cpl_id__isnull=False, cpmk_id__isnull=True, assessment_id__isnull=True, rps_id__isnull=True, cqi_id__isnull=True) | Q(cpl_id__isnull=True, cpmk_id__isnull=False, assessment_id__isnull=True, rps_id__isnull=True, cqi_id__isnull=True) | Q(cpl_id__isnull=True, cpmk_id__isnull=True, assessment_id__isnull=False, rps_id__isnull=True, cqi_id__isnull=True) | Q(cpl_id__isnull=True, cpmk_id__isnull=True, assessment_id__isnull=True, rps_id__isnull=False, cqi_id__isnull=True) | Q(cpl_id__isnull=True, cpmk_id__isnull=True, assessment_id__isnull=True, rps_id__isnull=True, cqi_id__isnull=False)), name="ai_context_ref_check_0"),
        ]

class AiUsage(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    suggestion = models.ForeignKey("AiSuggestion", on_delete=models.PROTECT, related_name="+", db_column="suggestion_id", null=False, blank=False)
    input_tokens = models.IntegerField(null=False, blank=False)
    output_tokens = models.IntegerField(null=False, blank=False)
    cost_usd = models.DecimalField(max_digits=20, decimal_places=8, null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    class Meta:
        db_table = "obe_ai_usage"
        verbose_name = "ai_usage"
        verbose_name_plural = "ai_usage"
        ordering = ["id"]

class AuditLog(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    actor = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="actor_id", null=False, blank=False)
    action = models.TextField(null=False, blank=False)
    curriculum = models.ForeignKey("Curriculum", on_delete=models.PROTECT, related_name="+", db_column="curriculum_id", null=True, blank=True)
    rps = models.ForeignKey("Rps", on_delete=models.PROTECT, related_name="+", db_column="rps_id", null=True, blank=True)
    score = models.ForeignKey("Score", on_delete=models.PROTECT, related_name="+", db_column="score_id", null=True, blank=True)
    cqi = models.ForeignKey("Cqi", on_delete=models.PROTECT, related_name="+", db_column="cqi_id", null=True, blank=True)
    ai_suggestion = models.ForeignKey("AiSuggestion", on_delete=models.PROTECT, related_name="+", db_column="ai_suggestion_id", null=True, blank=True)
    formula = models.ForeignKey("FormulaPolicy", on_delete=models.PROTECT, related_name="+", db_column="formula_id", null=True, blank=True)
    snapshot = models.ForeignKey("JsonDocument", on_delete=models.PROTECT, related_name="+", db_column="snapshot_id", null=False, blank=False)
    timestamp = models.DateTimeField(null=False, blank=False)
    class Meta:
        db_table = "obe_audit_log"
        verbose_name = "audit_log"
        verbose_name_plural = "audit_log"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=(Q(curriculum_id__isnull=False, rps_id__isnull=True, score_id__isnull=True, cqi_id__isnull=True, ai_suggestion_id__isnull=True, formula_id__isnull=True) | Q(curriculum_id__isnull=True, rps_id__isnull=False, score_id__isnull=True, cqi_id__isnull=True, ai_suggestion_id__isnull=True, formula_id__isnull=True) | Q(curriculum_id__isnull=True, rps_id__isnull=True, score_id__isnull=False, cqi_id__isnull=True, ai_suggestion_id__isnull=True, formula_id__isnull=True) | Q(curriculum_id__isnull=True, rps_id__isnull=True, score_id__isnull=True, cqi_id__isnull=False, ai_suggestion_id__isnull=True, formula_id__isnull=True) | Q(curriculum_id__isnull=True, rps_id__isnull=True, score_id__isnull=True, cqi_id__isnull=True, ai_suggestion_id__isnull=False, formula_id__isnull=True) | Q(curriculum_id__isnull=True, rps_id__isnull=True, score_id__isnull=True, cqi_id__isnull=True, ai_suggestion_id__isnull=True, formula_id__isnull=False)), name="audit_log_check_0"),
        ]

class JobRun(DomainModel):
    id = models.CharField(primary_key=True, max_length=64, default=uuid.uuid4, editable=False)
    requested_by = models.ForeignKey("AppUser", on_delete=models.PROTECT, related_name="+", db_column="requested_by", null=False, blank=False)
    class_ref = models.ForeignKey("ClassSection", on_delete=models.PROTECT, related_name="+", db_column="class_id", null=True, blank=True)
    type = models.TextField(null=False, blank=False)
    status = models.TextField(null=False, blank=False)
    attempts = models.IntegerField(null=False, blank=False)
    result_run = models.ForeignKey("CalculationRun", on_delete=models.PROTECT, related_name="+", db_column="result_run_id", null=True, blank=True)
    error_code = models.TextField(null=True, blank=True)
    started_at = models.DateTimeField(null=False, blank=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        db_table = "obe_job_run"
        verbose_name = "job_run"
        verbose_name_plural = "job_run"
        ordering = ["id"]

class LoginProfile(models.Model):
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    domain_user=models.ForeignKey(AppUser,on_delete=models.PROTECT)
    def __str__(self):return str(self.user)
