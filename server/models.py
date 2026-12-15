import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import validates

db = SQLAlchemy()

ALLOWED_CATEGORIES = {
    "strength",
    "cardio",
    "flexibility",
    "mobility",
    "balance",
    "hiit",
    "endurance",
    "core",
    "yoga",
    "stretching",
    "other",
}


class Exercise(db.Model):
    __tablename__ = "exercises"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    category = db.Column(db.String, nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)

    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="exercise",
        cascade="all, delete-orphan",
    )
    workouts = association_proxy("workout_exercises", "workout")

    @validates("name")
    def validate_name(self, key, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Exercise name cannot be blank.")
        return value.strip()

    @validates("category")
    def validate_category(self, key, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Exercise category cannot be blank.")
        normalized = value.strip().lower()
        if normalized not in ALLOWED_CATEGORIES:
            raise ValueError(
                f"Category must be one of: {', '.join(sorted(ALLOWED_CATEGORIES))}."
            )
        return normalized

    def __repr__(self):
        return f"<Exercise {self.id}: {self.name}>"


class Workout(db.Model):
    __tablename__ = "workouts"
    __table_args__ = (
        db.CheckConstraint(
            "duration_minutes > 0",
            name="check_duration_minutes_positive",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)

    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
    )
    exercises = association_proxy("workout_exercises", "exercise")

    @validates("duration_minutes")
    def validate_duration_minutes(self, key, value):
        if isinstance(value, bool) or isinstance(value, float) or value is None:
            raise ValueError("Duration must be a positive whole number.")
        try:
            minutes = int(value)
        except (TypeError, ValueError):
            raise ValueError("Duration must be a positive whole number.")
        if minutes <= 0:
            raise ValueError("Duration must be greater than 0.")
        return minutes

    @validates("date")
    def validate_date(self, key, value):
        if isinstance(value, datetime.datetime):
            parsed_date = value.date()
        elif isinstance(value, datetime.date):
            parsed_date = value
        elif isinstance(value, str):
            try:
                parsed_date = datetime.date.fromisoformat(value.strip())
            except ValueError:
                raise ValueError("Date must be a valid YYYY-MM-DD date.")
        else:
            raise ValueError("Date must be a valid date.")

        if parsed_date > datetime.date.today():
            raise ValueError("Workout date cannot be in the future.")
        return parsed_date

    def __repr__(self):
        return f"<Workout {self.id}: {self.date} ({self.duration_minutes} mins)>"


class WorkoutExercise(db.Model):
    __tablename__ = "workout_exercises"
    __table_args__ = (
        db.CheckConstraint("reps IS NULL OR reps >= 0", name="check_reps_non_negative"),
        db.CheckConstraint("sets IS NULL OR sets >= 0", name="check_sets_non_negative"),
        db.CheckConstraint(
            "duration_seconds IS NULL OR duration_seconds >= 0",
            name="check_duration_seconds_non_negative",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.id"), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id"), nullable=False)
    reps = db.Column(db.Integer)
    sets = db.Column(db.Integer)
    duration_seconds = db.Column(db.Integer)

    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    @validates("reps", "sets", "duration_seconds")
    def validate_non_negative_metrics(self, key, value):
        if value is None or value == "":
            return None
        if isinstance(value, bool) or isinstance(value, float):
            raise ValueError(f"{key} must be a non-negative whole number.")
        try:
            int_val = int(value)
        except (TypeError, ValueError):
            raise ValueError(f"{key} must be a non-negative whole number.")
        if int_val < 0:
            raise ValueError(f"{key} cannot be negative.")
        return int_val

    def __repr__(self):
        return (
            f"<WorkoutExercise {self.id}: workout_id={self.workout_id}, "
            f"exercise_id={self.exercise_id}>"
        )