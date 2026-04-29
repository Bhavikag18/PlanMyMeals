# Smart Diet Recommender 🥗

A personalized diet recommendation application that uses Machine Learning to generate realistic Indian meal plans based on your body metrics and preferences.

## 🌟 Features
- **Personalized Calorie Targets**: Calculates BMR (Basal Metabolic Rate) and TDEE (Total Daily Energy Expenditure) using the Mifflin-St Jeor Equation.
- **Smart Meal Composition**:
  - Combines Gravies/Curries with Staples (Roti/Rice).
  - **Intelligent Portion Control**: Calculates exact quantity of Chapatis/Rice needed.
  - **Realistic Limits**: Caps Chapatis at 4 and adds extra sides (Pulao, 2nd Sabzi) if more calories are needed.
  - **Complete Meals**: Adds sides (Raita, Salad) and beverages (Chaas, Lassi) to make meals wholesome.
- **Variety**: Ensures Lunch and Dinner are never the same dish in one day.
- **Medical Mode (Startup Feature)**: 
  - **Diabetes Friendly**: Automatically filters out high-sugar and high-GI foods.
  - **PCOS Friendly**: Prioritizes high-protein, low-sugar options.
  - **Hypertension Safe**: Avoids high-sodium foods like pickles and processed snacks.
- **Modern UI**: Beautiful Glassmorphism design.

## 🚀 How to Run (Step-by-Step)

### Prerequisites
- **Python** (for the backend)
- **Node.js** (for the frontend)

### 1. Start the Backend (The Brain)
The backend handles the logic and ML calculations.

1.  Open a terminal/command prompt.
2.  Navigate to the project folder:
    ```bash
    cd smart-diet-recommender
    ```
3.  Go into the backend folder:
    ```bash
    cd backend
    ```
4.  Install the required Python libraries:
    ```bash
    pip install -r requirements.txt
    ```
5.  Start the server:
    ```bash
    uvicorn main:app --reload
    ```
    *You should see "Application startup complete". The server is now running at `http://localhost:8000`.*

### 2. Start the Frontend (The Interface)
The frontend is the website you interact with.

1.  Open a **new** terminal window (keep the backend running!).
2.  Navigate to the frontend folder:
    ```bash
    cd smart-diet-recommender/frontend
    ```
3.  Install the required JavaScript libraries:
    ```bash
    npm install
    ```
4.  Start the website:
    ```bash
    npm run dev
    ```
    *It will show a URL like `http://localhost:5173`. Open this in your browser.*

---

## 📂 Project Structure (What are these files?)

### `backend/` (Python)
- **`main.py`**: The entry point of the API. It receives data from the frontend and asks the Recommender for a plan.
- **`recommender.py`**: The "Brain" of the project.
    - Calculates Calories.
    - Uses **K-Nearest Neighbors (KNN)** to find food matches.
    - Contains the logic for combining Roti/Rice, adding sides, and ensuring variety.
- **`data_generator.py`**: A script that creates the `food_data.csv` file. It generates a dataset of Indian foods with nutrition info.
- **`food_data.csv`**: The database of foods (Calories, Protein, Carbs, Fats, Category).
- **`requirements.txt`**: List of Python libraries needed.

### `frontend/` (React + Vite)
- **`src/App.jsx`**: The main page of the website.
- **`src/components/Form.jsx`**: The input form where you enter Age, Weight, etc.
- **`src/components/Result.jsx`**: The card that displays your generated diet plan.
- **`src/index.css`**: Contains all the styling (colors, glass effect, animations).

---

## 7. Methodology / Model Description
The methodology consists of three major components: nutritional computation, caloric distribution, and meal recommendation using machine learning.

### Nutritional Computation:
The system calculates the user’s BMR using the Mifflin–St Jeor equation, which is known to be one of the most accurate formulas for estimating basal metabolic rate. The Total Daily Energy Expenditure (TDEE) is computed by multiplying BMR with an activity multiplier selected based on the user’s lifestyle. For users with specific goals, TDEE is then adjusted: a caloric deficit is applied for weight loss, and a caloric surplus is added for weight gain. To prevent unrealistic diets, a minimum threshold of 1200 kcal is enforced.

### Caloric Distribution:
Daily calorie needs are distributed across meals as follows:
- **Breakfast**: 25%
- **Lunch**: 35%
- **Dinner**: 30%
- **Snacks**: 10%

Each meal is therefore assigned a target calorie value that the system attempts to match using machine learning.

### Machine Learning Recommendation:
The NearestNeighbors algorithm from scikit-learn is used to find dishes whose caloric values closely match the target amounts. This similarity-based approach identifies optimal dishes based on numeric proximity, making it suitable for calorie-matching tasks. For breakfast, the model introduces controlled randomness by selecting from the top three closest matches.

### Meal Assembly Logic:
For lunch and dinner, the system incorporates Indian dietary patterns by:
- Selecting a main dish.
- Determining whether a staple (chapati or rice) should be included.
- Calculating the number of chapatis or cups of rice required to meet the remaining calories.
- Adding side dishes or beverages with an 80% probability.
- Ensuring dish diversity by avoiding previously used dishes.

This multi-level logic ensures that recommended meals are not only calorie-matched but also culturally accurate and realistic.

## 8. Implementation Details
The backend is built using FastAPI, chosen for its speed, simplicity, and compatibility with modern frontend frameworks. A Pydantic model ensures that all user inputs are validated before processing.

The `DietRecommender` class manages all data handling and recommendation logic. Upon initialization, it loads and preprocesses the dataset, builds categories, and prepares lists of side dishes and staples. The main method, `recommend()`, calculates calorie requirements, allocates calories across meals, selects dishes using machine learning, and assembles realistic meal combinations.

The final output is returned as a structured JSON response containing:
- BMR
- TDEE
- Total calories of the recommended meal plan
- Nutritional breakdown for each meal
- Full descriptive names of dishes along with sides and staples

This architecture enables the system to be easily integrated with web or mobile applications.

## 9. Results & Evaluation
The Smart Meal Planner was evaluated by generating meal plans for multiple sets of user inputs. The results indicate that the system achieves consistent alignment between target calories and recommended dishes. The Nearest Neighbors algorithm was effective in identifying dishes closest to the caloric targets, and the use of additional combination logic ensured that meals were balanced, diverse, and culturally appropriate.

The system reliably respected user preferences, avoided redundant selections, and produced results that resembled realistic Indian meal patterns. Overall, the evaluation confirmed that the system performs well as a personalized diet planning tool.

## 10. Conclusion
This project demonstrates how machine learning can effectively support personalized nutrition by automating the creation of daily meal plans. By integrating scientific calorie calculations with an intelligent recommendation model, the Smart Meal Planner provides accurate, practical, and culturally relevant meals tailored to each user. The focus on Indian cuisine fills a significant gap left by existing diet applications. The modular design and API-based architecture also make it suitable for real-world deployment in mobile health or fitness systems.

## 11. Future Work & Limitations
There are many ways the Smart Meal Planner can be improved in the future to offer users a more personalized diet-planning experience. In the future, the system can move beyond basic calorie planning and start incorporating more detailed nutritional aspects, including vitamins, minerals, and other micronutrients, so users receive diet plans that support overall health more holistically. It can also be expanded into a weekly or monthly planner, helping users build long-term healthy eating routines instead of thinking only one day at a time. Adding recipe details—such as preparation steps, cooking time, and ingredient lists—would make the recommendations far easier to follow in real life. Another meaningful improvement would be allowing users to apply advanced filters, such as allergies, health conditions, or specific lifestyles like high-protein, vegan, or diabetic-friendly diets. As the dataset grows, the planner could include more regional Indian dishes and variations, making the recommendations even more personalized and relatable.
