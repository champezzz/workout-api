import datetime
from app import app
from models import Exercise, Workout, WorkoutExercise, db


with app.app_context():
    print("Clearing existing tables...")
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()
    db.session.commit()

    print("Seeding exercises...")
    bench_press = Exercise(
        name="Barbell Bench Press",
        category="strength",
        equipment_needed=True,
    )
    push_up = Exercise(
        name="Push-Up",
        category="strength",
        equipment_needed=False,
    )
    plank = Exercise(
        name="Forearm Plank",
        category="core",
        equipment_needed=False,
    )
    outdoor_run = Exercise(
        name="Outdoor Run",
        category="cardio",
        equipment_needed=False,
    )
    hamstring_stretch = Exercise(
        name="Seated Hamstring Stretch",
        category="flexibility",
        equipment_needed=False,
    )

    db.session.add_all(
        [bench_press, push_up, plank, outdoor_run, hamstring_stretch]
    )
    db.session.commit()

    print("Seeding workouts...")
    today = datetime.date.today()
    upper_body = Workout(
        date=today - datetime.timedelta(days=2),
        duration_minutes=45,
        notes="Upper body strength and core stability.",
    )
    cardio_session = Workout(
        date=today - datetime.timedelta(days=1),
        duration_minutes=35,
        notes="Easy aerobic run followed by cooldown stretching.",
    )

    db.session.add_all([upper_body, cardio_session])
    db.session.commit()

    print("Seeding workout_exercises...")
    links = [
        WorkoutExercise(
            workout_id=upper_body.id,
            exercise_id=bench_press.id,
            reps=8,
            sets=4,
        ),
        WorkoutExercise(
            workout_id=upper_body.id,
            exercise_id=push_up.id,
            reps=15,
            sets=3,
        ),
        WorkoutExercise(
            workout_id=upper_body.id,
            exercise_id=plank.id,
            sets=3,
            duration_seconds=60,
        ),
        WorkoutExercise(
            workout_id=cardio_session.id,
            exercise_id=outdoor_run.id,
            duration_seconds=1800,
        ),
        WorkoutExercise(
            workout_id=cardio_session.id,
            exercise_id=hamstring_stretch.id,
            sets=2,
            duration_seconds=90,
        ),
    ]

    db.session.add_all(links)
    db.session.commit()
    print("Seeding complete!")