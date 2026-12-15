from flask import Flask, make_response, request
from flask_migrate import Migrate
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from models import db, Exercise, Workout, WorkoutExercise
from schemas import (
    exercise_schema,
    exercises_schema,
    workout_schema,
    workouts_schema,
    workout_exercise_schema,
)

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.json.compact = False
app.json.sort_keys = False

migrate = Migrate(app, db)
db.init_app(app)


@app.route("/workouts", methods=["GET"])
def get_workouts():
    workouts = Workout.query.all()
    return make_response(workouts_schema.dump(workouts), 200)


@app.route("/workouts/<int:id>", methods=["GET"])
def get_workout_by_id(id):
    workout = db.session.get(Workout, id)
    if workout is None:
        return make_response({"errors": ["Workout not found"]}, 404)
    return make_response(workout_schema.dump(workout), 200)


@app.route("/workouts", methods=["POST"])
def create_workout():
    try:
        data = workout_schema.load(request.get_json() or {})
        new_workout = Workout(**data)
        db.session.add(new_workout)
        db.session.commit()
        return make_response(workout_schema.dump(new_workout), 201)
    except ValidationError as err:
        return make_response({"errors": err.messages}, 400)
    except ValueError as err:
        db.session.rollback()
        return make_response({"errors": [str(err)]}, 400)


@app.route("/workouts/<int:id>", methods=["DELETE"])
def delete_workout(id):
    workout = db.session.get(Workout, id)
    if workout is None:
        return make_response({"errors": ["Workout not found"]}, 404)
    db.session.delete(workout)
    db.session.commit()
    return make_response("", 204)


@app.route("/exercises", methods=["GET"])
def get_exercises():
    exercises = Exercise.query.all()
    return make_response(exercises_schema.dump(exercises), 200)


@app.route("/exercises/<int:id>", methods=["GET"])
def get_exercise_by_id(id):
    exercise = db.session.get(Exercise, id)
    if exercise is None:
        return make_response({"errors": ["Exercise not found"]}, 404)
    return make_response(exercise_schema.dump(exercise), 200)


@app.route("/exercises", methods=["POST"])
def create_exercise():
    try:
        data = exercise_schema.load(request.get_json() or {})
        new_exercise = Exercise(**data)
        db.session.add(new_exercise)
        db.session.commit()
        return make_response(exercise_schema.dump(new_exercise), 201)
    except ValidationError as err:
        return make_response({"errors": err.messages}, 400)
    except ValueError as err:
        db.session.rollback()
        return make_response({"errors": [str(err)]}, 400)
    except IntegrityError:
        db.session.rollback()
        return make_response({"errors": ["Exercise name already exists"]}, 400)


@app.route("/exercises/<int:id>", methods=["DELETE"])
def delete_exercise(id):
    exercise = db.session.get(Exercise, id)
    if exercise is None:
        return make_response({"errors": ["Exercise not found"]}, 404)
    db.session.delete(exercise)
    db.session.commit()
    return make_response("", 204)


@app.route(
    "/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises",
    methods=["POST"],
)
def add_exercise_to_workout(workout_id, exercise_id):
    workout = db.session.get(Workout, workout_id)
    if workout is None:
        return make_response({"errors": ["Workout not found"]}, 404)

    exercise = db.session.get(Exercise, exercise_id)
    if exercise is None:
        return make_response({"errors": ["Exercise not found"]}, 404)

    try:
        data = workout_exercise_schema.load(request.get_json() or {})
        new_workout_exercise = WorkoutExercise(
            workout_id=workout.id,
            exercise_id=exercise.id,
            **data,
        )
        db.session.add(new_workout_exercise)
        db.session.commit()
        return make_response(workout_exercise_schema.dump(new_workout_exercise), 201)
    except ValidationError as err:
        return make_response({"errors": err.messages}, 400)
    except ValueError as err:
        db.session.rollback()
        return make_response({"errors": [str(err)]}, 400)
    except IntegrityError:
        db.session.rollback()
        return make_response({"errors": ["Invalid workout exercise data"]}, 400)


if __name__ == "__main__":
    app.run(port=5555, debug=True)