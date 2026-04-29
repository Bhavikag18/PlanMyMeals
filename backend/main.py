from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3

from recommender import DietRecommender
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, mobile TEXT, password TEXT)''')
    conn.commit()
    conn.close()


init_db()


# Initialize recommender
# Ensure data exists
if not os.path.exists("food_data_processed.csv"):
    # If processed file doesn't exist, try to generate it from the raw Kaggle dataset
    if os.path.exists("Indian_Food_Nutrition_Processed.csv"):
        import process_dataset
        process_dataset.preprocess_new_dataset("Indian_Food_Nutrition_Processed.csv", "food_data_processed.csv")
    else:
        pass # Handle error or fallback

recommender = DietRecommender(data_path="food_data_processed.csv")



class UserInput(BaseModel):
    age: int
    weight: float
    height: float
    gender: str
    activity: str
    preference: str
    goal: str
    health_condition: str = "None" # Added health_condition field

class UserSignup(BaseModel):
    name: str
    mobile: str
    password: str

class UserLogin(BaseModel):
    mobile: str
    password: str

@app.post("/signup")
def signup(user: UserSignup):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (name, mobile, password) VALUES (?, ?, ?)", (user.name, user.mobile, user.password))
        conn.commit()
        return {"message": "User signed up successfully", "name": user.name}
    except sqlite3.Error as e:
         return {"error": str(e)}
    finally:
        conn.close()

@app.post("/login")
def login(user: UserLogin):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT name FROM users WHERE mobile=? AND password=?", (user.mobile, user.password))
    result = c.fetchone()
    conn.close()
    
    if result:
        return {"message": "Login successful", "name": result[0]}
    else:
        return {"error": "Invalid credentials"}



@app.post("/recommend")
def get_recommendation(user_input: UserInput):
    plan = recommender.recommend(
        user_input.age,
        user_input.weight,
        user_input.height,
        user_input.gender,
        user_input.activity,
        user_input.preference,
        user_input.goal,
        user_input.health_condition # Pass health_condition
    )
    return plan

@app.get("/")
def read_root():
    return {"message": "Smart Diet Recommender API is running"}

# Trigger reload again 6
