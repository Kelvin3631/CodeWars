"""Idempotent database seed: `python -m app.seed`.

Creates the six languages, their three level-courses, all lessons, and graded exercises with test cases.
Existing languages (matched by slug) are left untouched so admin edits are never overwritten.
Creates a bootstrap admin only when ADMIN_EMAIL and ADMIN_PASSWORD are set in the environment.
"""
from sqlalchemy import select

from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.models import Course, Exercise, Lesson, ProgrammingLanguage, TestCase, User
from app.seed_curriculum import DEBUG_STARTERS, LANGUAGES, LEVELS, SNIPPETS, STARTERS, TOPICS
from app.seed_problems import PROBLEMS, build_cases
from app.services.authentication import hash_password


def seed_language(db, spec: dict) -> bool:
    if db.scalar(select(ProgrammingLanguage).where(ProgrammingLanguage.slug == spec["slug"])):
        return False
    lang = ProgrammingLanguage(**spec)
    db.add(lang)
    db.flush()
    rt = spec["runtime_identifier"]
    courses = {}
    for level, order, label, desc in LEVELS:
        c = Course(language_id=lang.id, title=f"{spec['name']} {label}", description=desc, level=level, level_order=order)
        db.add(c)
        courses[level] = c
    db.flush()
    counters = {lvl: 0 for lvl in courses}
    for level, topic, problem_keys, objectives, explanation in TOPICS:
        counters[level] += 1
        snip = SNIPPETS.get(rt, {}).get(topic)
        lesson = Lesson(
            course_id=courses[level].id, title=topic, topic=topic, lesson_order=counters[level],
            content=explanation, learning_objectives="\n".join(objectives),
            syntax_example=snip[0] if snip else "", code_example=snip[1] if snip else "",
            expected_output=snip[2] if snip else "", code_explanation=snip[3] if snip else "",
        )
        db.add(lesson)
        db.flush()
        for key in problem_keys:
            p = PROBLEMS[key]
            starter = DEBUG_STARTERS[rt] if p["kind"] == "debugging" else STARTERS[rt]
            ex = Exercise(
                lesson_id=lesson.id, title=p["title"], kind=p["kind"], description=p["description"],
                instructions="Write your solution in the editor. Use **Run Code** with your own input, then **Submit Answer** to be graded.",
                starter_code=starter, difficulty={"beginner": "easy", "intermediate": "medium", "advanced": "hard"}[level],
                time_limit=5.0, memory_limit=128000, passing_score=100,
            )
            ex.test_cases = [TestCase(**c) for c in build_cases(key)]
            db.add(ex)
    return True


def main() -> None:
    from app import models as _models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    s = get_settings()
    with SessionLocal() as db:
        added = [spec["name"] for spec in LANGUAGES if seed_language(db, spec)]
        if s.admin_email and s.admin_password:
            email = s.admin_email.lower()
            if not db.scalar(select(User).where(User.email == email)):
                db.add(User(full_name="Administrator", username="admin", email=email,
                            password_hash=hash_password(s.admin_password), role="admin"))
                print("Created bootstrap admin:", email)
        db.commit()
    print("Seeded languages:", ", ".join(added) if added else "none (already present)")


if __name__ == "__main__":
    main()
