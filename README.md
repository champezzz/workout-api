# Workout API

A Flask API for managing workouts and exercises. It allows users and trainers to record workout sessions, maintain a reusable exercise library, and track performance using repetitions, sets, and duration. Exercises can be added to multiple workouts, with performance details stored separately for each session.

## Tech Stack

- **Flask** – Backend framework
- **Flask-SQLAlchemy** – Database ORM
- **Flask-Migrate** – Database migrations
- **Marshmallow** – Data validation and serialization

## Installation

1. Clone the repository:

```bash
git clone https://github.com/champezzz/workout-api.git
cd workout-api
```

2. Install dependencies:

```bash
pipenv install
pipenv shell
```

3. Set up the database:

```bash
cd server
flask db upgrade head
python seed.py
```

## Running the Application

From the `server/` directory, run:

```bash
python app.py
```

The API will be available at:

`http://127.0.0.1:5555`

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/workouts` | Get all workouts |
| GET | `/workouts/<int:id>` | Get a workout and its exercises |
| POST | `/workouts` | Create a workout |
| DELETE | `/workouts/<int:id>` | Delete a workout |
| GET | `/exercises` | Get all exercises |
| GET | `/exercises/<int:id>` | Get an exercise and its workouts |
| POST | `/exercises` | Create an exercise |
| DELETE | `/exercises/<int:id>` | Delete an exercise |
| POST | `/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises` | Add an exercise to a workout |

## Request Fields

### Create a Workout

**POST** `/workouts`

| Field | Requirement | Description |
|---|---|---|
| `date` | Required | Date in `YYYY-MM-DD` format. Cannot be in the future. |
| `duration_minutes` | Required | Whole number greater than or equal to 1. |
| `notes` | Optional | Additional workout notes. |

Example:

```json
{
  "date": "2026-12-10",
  "duration_minutes": 45,
  "notes": "Morning workout"
}
```

### Create an Exercise

**POST** `/exercises`

| Field | Requirement | Description |
|---|---|---|
| `name` | Required | Exercise name, between 1 and 100 characters. |
| `category` | Required | Must match one of the allowed categories. |
| `equipment_needed` | Optional | Boolean indicating whether equipment is required. Defaults to `false`. |

Example:

```json
{
  "name": "Push Ups",
  "category": "strength",
  "equipment_needed": false
}
```

Allowed categories:

`strength`, `cardio`, `flexibility`, `mobility`, `balance`, `hiit`, `endurance`, `core`, `yoga`, `stretching`, `other`.

Category names are case-insensitive and converted to lowercase before validation.

### Add an Exercise to a Workout

**POST** `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises`

At least one of the following fields must be provided:

| Field | Requirement | Description |
|---|---|---|
| `reps` | Optional | Number of repetitions. |
| `sets` | Optional | Number of sets. |
| `duration_seconds` | Optional | Exercise duration in seconds. |

All provided values must be non-negative whole numbers.

Example:

```json
{
  "reps": 15,
  "sets": 3,
  "duration_seconds": 60
}
```

## Validations

### Database Constraints

- Exercise names must be unique and cannot be null.
- Exercise categories and equipment fields cannot be null.
- Workout dates and durations are required.
- Workout duration must be greater than zero.
- Reps, sets, and duration seconds must be zero or greater when provided.

### Model Validations

- Exercise names cannot be blank and are trimmed of extra spaces.
- Exercise categories are normalized to lowercase and checked against the allowed categories.
- Workout duration must be a positive whole number.
- Workout dates must be valid and cannot be in the future.
- Exercise performance metrics must be non-negative whole numbers.

### Schema Validations

- Exercise names are required and limited to 100 characters.
- `equipment_needed` defaults to `false`.
- Workout dates and durations are required.
- Workout duration must be at least one minute.
- Performance metrics must be non-negative.
- At least one of `reps`, `sets`, or `duration_seconds` must be provided when adding an exercise to a workout.
- Unknown JSON fields are ignored.

## Author

**Osteen Murimi** – [GitHub](https://github.com/champezzz)

## License

[MIT License](https://opensource.org/licenses/MIT)