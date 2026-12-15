from marshmallow import (
    EXCLUDE,
    Schema,
    ValidationError,
    fields,
    pre_load,
    validate,
    validates_schema,
)


class ExerciseSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    category = fields.Str(required=True)
    equipment_needed = fields.Bool(load_default=False)

    workout_exercises = fields.List(
        fields.Nested(lambda: WorkoutExerciseSchema(exclude=("exercise",))),
        dump_only=True,
    )


class WorkoutSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True, validate=validate.Range(min=1))
    notes = fields.Str(load_default=None, allow_none=True)

    workout_exercises = fields.List(
        fields.Nested(lambda: WorkoutExerciseSchema(exclude=("workout",))),
        dump_only=True,
    )


class WorkoutExerciseSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(dump_only=True)
    reps = fields.Int(
        load_default=None,
        allow_none=True,
        validate=validate.Range(min=0),
    )
    sets = fields.Int(
        load_default=None,
        allow_none=True,
        validate=validate.Range(min=0),
    )
    duration_seconds = fields.Int(
        load_default=None,
        allow_none=True,
        validate=validate.Range(min=0),
    )

    exercise = fields.Nested(
        ExerciseSchema(only=("id", "name", "category")),
        dump_only=True,
    )
    workout = fields.Nested(
        WorkoutSchema(only=("id", "date", "duration_minutes")),
        dump_only=True,
    )

    @pre_load
    def empty_strings_to_none(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        cleaned = dict(data)
        for key in ("reps", "sets", "duration_seconds"):
            if cleaned.get(key) == "":
                cleaned[key] = None
        return cleaned

    @validates_schema
    def validate_at_least_one_metric(self, data, **kwargs):
        if (
            data.get("reps") is None
            and data.get("sets") is None
            and data.get("duration_seconds") is None
        ):
            raise ValidationError(
                "At least one of reps, sets, or duration_seconds must be provided."
            )


exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True, exclude=("workout_exercises",))

workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True, exclude=("workout_exercises",))

workout_exercise_schema = WorkoutExerciseSchema()
workout_exercises_schema = WorkoutExerciseSchema(many=True)