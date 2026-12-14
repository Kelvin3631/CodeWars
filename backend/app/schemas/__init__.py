import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------- auth / users ----------
class RegisterIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    username: str = Field(min_length=3, max_length=40)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str

    @field_validator("username")
    @classmethod
    def username_chars(cls, v: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", v):
            raise ValueError("Username may contain only letters, numbers, dot, dash and underscore")
        return v

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not (re.search(r"[A-Za-z]", v) and re.search(r"\d", v)):
            raise ValueError("Password must contain letters and numbers")
        return v

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


class LoginIn(BaseModel):
    identifier: str = Field(min_length=1, max_length=255)  # username or email
    password: str = Field(min_length=1, max_length=128)


class UserOut(ORM):
    id: int
    full_name: str
    username: str
    email: EmailStr
    role: str
    account_status: str
    created_at: datetime


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProfileUpdateIn(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    email: EmailStr | None = None


class PasswordChangeIn(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def strength(cls, v: str) -> str:
        if not (re.search(r"[A-Za-z]", v) and re.search(r"\d", v)):
            raise ValueError("Password must contain letters and numbers")
        return v


# ---------- curriculum ----------
class LanguageOut(ORM):
    id: int
    name: str
    slug: str
    description: str
    icon: str
    difficulty: str
    monaco_language: str
    runtime_version: str
    is_active: bool


class LessonSummary(BaseModel):
    id: int
    title: str
    topic: str
    lesson_order: int
    is_required: bool
    status: str  # locked | available | in_progress | completed


class CourseOut(BaseModel):
    id: int
    language_id: int
    title: str
    description: str
    level: str
    is_locked: bool
    progress_percentage: float
    completed_lessons: int
    total_lessons: int
    lessons: list[LessonSummary] = []


class ExerciseOut(BaseModel):
    """Student-facing exercise. Hidden test cases and expected hidden output are never included."""
    id: int
    lesson_id: int
    title: str
    kind: str
    description: str
    instructions: str
    starter_code: str
    difficulty: str
    time_limit: float
    memory_limit: int
    passing_score: int
    is_mandatory: bool
    sample_tests: list[dict]
    hidden_test_count: int
    passed: bool
    best_score: int
    attempts: int


class LessonOut(BaseModel):
    id: int
    course_id: int
    language: LanguageOut
    title: str
    topic: str
    content: str
    learning_objectives: list[str]
    syntax_example: str
    code_example: str
    expected_output: str
    code_explanation: str
    lesson_order: int
    is_required: bool
    status: str
    exercises: list[ExerciseOut]
    prev_lesson_id: int | None
    next_lesson_id: int | None
    can_complete: bool


# ---------- execution / submissions ----------
class RunIn(BaseModel):
    source_code: str = Field(min_length=1, max_length=50_000)
    stdin: str = Field(default="", max_length=10_000)


class RunOut(BaseModel):
    status: str
    stdout: str
    stderr: str
    compile_output: str
    time: float | None
    memory: int | None


class SubmitIn(BaseModel):
    source_code: str = Field(min_length=1, max_length=50_000)


class TestResultOut(BaseModel):
    index: int
    hidden: bool
    passed: bool
    status: str
    # Only populated for visible (sample) tests; always None for hidden tests
    input: str | None = None
    expected: str | None = None
    actual: str | None = None


class SubmissionOut(BaseModel):
    id: int
    status: str
    score: int
    passed_tests: int
    total_tests: int
    passing_score: int
    exercise_passed: bool
    message: str
    compile_output: str = ""
    error_output: str = ""
    results: list[TestResultOut] = []
    lesson_completed: bool = False
    submitted_at: datetime


class AIFeedbackIn(BaseModel):
    submission_id: int = Field(gt=0)


class AIFeedbackOut(BaseModel):
    feedback: str
    provider: str = "AI Tutor"


class SubmissionHistoryItem(ORM):
    id: int
    status: str
    score: int
    passed_tests: int
    total_tests: int
    submitted_at: datetime


# ---------- admin payloads ----------
class LanguageIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    slug: str = Field(min_length=1, max_length=50, pattern=r"^[a-z0-9-]+$")
    description: str = ""
    icon: str = "code"
    difficulty: str = "Beginner friendly"
    runtime_identifier: str
    monaco_language: str
    runtime_version: str = ""
    is_active: bool = True


class LanguageUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    icon: str | None = None
    difficulty: str | None = None
    runtime_identifier: str | None = None
    monaco_language: str | None = None
    runtime_version: str | None = None
    is_active: bool | None = None


class CourseIn(BaseModel):
    language_id: int
    title: str = Field(min_length=1, max_length=150)
    description: str = ""
    level: str = Field(pattern=r"^(beginner|intermediate|advanced)$")
    is_published: bool = True


class LessonIn(BaseModel):
    course_id: int
    title: str = Field(min_length=1, max_length=200)
    topic: str = ""
    content: str = ""
    learning_objectives: str = ""
    syntax_example: str = ""
    code_example: str = ""
    expected_output: str = ""
    code_explanation: str = ""
    lesson_order: int | None = None
    is_required: bool = True
    is_published: bool = True


class TestCaseIn(BaseModel):
    __test__ = False
    input_data: str = ""
    expected_output: str
    is_hidden: bool = False
    points: int = Field(default=1, ge=1, le=100)


class ExerciseIn(BaseModel):
    lesson_id: int
    title: str = Field(min_length=1, max_length=200)
    kind: str = Field(default="write_program", pattern=r"^(write_program|complete_code|debugging|output_based|practical)$")
    description: str = ""
    instructions: str = ""
    starter_code: str = ""
    difficulty: str = "easy"
    time_limit: float = Field(default=5.0, gt=0, le=10)
    memory_limit: int = Field(default=128000, ge=16000, le=512000)
    passing_score: int = Field(default=100, ge=1, le=100)
    is_mandatory: bool = True
    test_cases: list[TestCaseIn] = Field(min_length=1)


class ReorderIn(BaseModel):
    lesson_ids: list[int]
