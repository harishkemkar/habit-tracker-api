from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import boto3

app = FastAPI()

# ✅ Enable CORS so frontend (React) can call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server / Nginx container
    allow_credentials=True,
    allow_methods=["*"],  # allow GET, POST, PUT, DELETE, OPTIONS
    allow_headers=["*"],  # allow all headers
)

# DynamoDB connection (uses AWS creds from env or IAM role)
dynamodb = boto3.resource("dynamodb", region_name="ap-southeast-1")
table = dynamodb.Table("habit-habits")
completion_table = dynamodb.Table("habit-completions")

# Root health check
@app.get("/")
def root():
    return {"message": "Habit Tracker API is running"}


@app.get("/api/habits")
def get_all_habits():
    response = table.scan()
    return response.get("Items", [])


@app.get("/api/habits/{user_id}/{habit_id}")
def get_habit(user_id: str, habit_id: str):
    item = table.get_item(Key={"user_id": user_id, "habit_id": habit_id}).get("Item")
    if not item:
        raise HTTPException(status_code=404, detail="Habit not found")
    return item

@app.post("/api/habits")
def create_habit(habit: dict):
    table.put_item(Item=habit)
    return {"message": "Habit created"}

@app.put("/api/habits/{user_id}/{habit_id}")
def update_habit(user_id: str, habit_id: str, habit: dict):
    table.update_item(
        Key={"user_id": user_id, "habit_id": habit_id},
        UpdateExpression="SET #s = :s",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":s": habit["status"]}
    )
    return {"message": "Habit updated"}

@app.delete("/api/habits/{user_id}/{habit_id}")
def delete_habit(user_id: str, habit_id: str):
    table.delete_item(Key={"user_id": user_id, "habit_id": habit_id})
    return {"message": "Habit deleted"}


@app.post("/api/completions")
def complete_habit(data: dict):
    completion_table.put_item(Item=data)

    return {
        "message": "Habit completed"
    }


@app.get("/api/completions")
def get_completions():
    response = completion_table.scan()

    return response.get("Items", [])
