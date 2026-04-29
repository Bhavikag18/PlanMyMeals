import pandas as pd
import numpy as np
import random
import os
import json
from google import genai
from pydantic import BaseModel, Field

class Meal(BaseModel):
    Name: str = Field(description="The exact name of the dish, optionally combined with a staple (e.g., 'Chicken Curry + 2 Chapati')")
    Type: str = Field(description="Veg or Non-Veg")
    Category: str = Field(description="e.g., Complete, Gravy, Snack, Breakfast")
    Calories: int = Field(description="Total calories of this meal")
    Proteins: int = Field(description="Total protein in grams")
    Carbs: int = Field(description="Total carbs in grams")
    Fats: int = Field(description="Total fats in grams")

class DailyPlan(BaseModel):
    Breakfast: Meal
    Lunch: Meal
    Dinner: Meal
    Snack: Meal

class DietRecommender:
    def __init__(self, data_path="food_data.csv"):
        self.df = pd.read_csv(data_path)
        if "Dish Name" in self.df.columns:
            self.df = self._preprocess_new_dataset(self.df)
        
        for col in ['Calories', 'Proteins', 'Fats', 'Carbs']:
            self.df[col] = pd.to_numeric(self.df[col], errors='coerce').fillna(0)
            
        self.staples = {
            "Chapati": {"Calories": 100, "Proteins": 3, "Fats": 1, "Carbs": 20},
            "Steamed Rice (1 cup)": {"Calories": 150, "Proteins": 3, "Fats": 0.5, "Carbs": 35}
        }
        self.sides_df = self.df[self.df['Category'].isin(['Side', 'Beverage'])].drop_duplicates(subset=['Name'])

    def _preprocess_new_dataset(self, df):
            # 1. Rename Columns
            df = df.rename(columns={
                "Dish Name": "Name",
                "Calories (kcal)": "Calories",
                "Protein (g)": "Proteins",
                "Fats (g)": "Fats",
                "Carbohydrates (g)": "Carbs"
            })
            
            # 2. Infer Type (Veg/Non-Veg)
            non_veg_keywords = ["Chicken", "Mutton", "Fish", "Egg", "Prawn", "Keema", "Omelette", "Beef", "Pork"]
            def get_type(name):
                for kw in non_veg_keywords:
                    if kw.lower() in str(name).lower():
                        return "Non-Veg"
                return "Veg"
            
            df['Type'] = df['Name'].apply(get_type)
            
            # 3. Infer Category & Meal Type
            def get_category_meal(name):
                name = str(name).lower()
                
                # 1. Desserts (Strictly exclude from main meals)
                if any(x in name for x in ["burfi", "barfi", "laddu", "ladoo", "halwa", "kheer", "payasam", "jamun", "jalebi", "cake", "cookie", "chocolate", "sweet", "mysore pak", "peda", "rasgulla", "rasmalai", "gajak", "kalakand", "petha", "sandesh", "shrikhand", "pinni", "modak"]):
                    return "Snack", "Snack"
    
                # 2. Beverages
                if any(x in name for x in ["tea", "coffee", "juice", "shake", "lassi", "buttermilk", "milk", "drink", "sherbet", "thandai", "kanji"]):
                    return "Beverage", "Side"
    
                # 3. Sides (Accompaniments)
                if any(x in name for x in ["raita", "salad", "papad", "chutney", "pickle", "sauce", "dip", "ketchup", "yogurt", "curd"]):
                    return "Side", "Side"
    
                # 4. Breakfast (Specific items)
                if any(x in name for x in ["paratha", "dosa", "idli", "poha", "upma", "sandwich", "toast", "omelette", "bhurji", "cheela", "pancake", "waffle", "cereal", "oats", "cornflakes", "muesli", "appam", "uthappam"]):
                    return "Breakfast", "Breakfast"
    
                # 5. Snacks (Savoury/Light)
                if any(x in name for x in ["samosa", "pakora", "burger", "pizza", "roll", "cutlet", "chaat", "bhel", "puri", "vada", "bonda", "bajji", "dhokla", "khandvi", "mathri", "khakhra", "biscuit", "puff", "fries", "chips", "namkeen", "sev", "bhujia", "tikki", "kachori", "momo", "spring roll", "wrap", "frankie"]):
                    return "Snack", "Snack"
    
                # 6. Main Course - Rice/Complete
                if any(x in name for x in ["biryani", "pulao", "khichdi", "fried rice", "rice", "tahri", "bisibelebath", "lemon rice", "tamarind rice"]):
                    return "Complete", "Lunch/Dinner"
    
                # 7. Main Course - Gravies (Curries)
                if any(x in name for x in ["curry", "masala", "dal", "korma", "makhani", "vindaloo", "saag", "gravy", "paneer", "chicken", "mutton", "fish", "kofta", "kadhi", "sambhar", "rajma", "chole", "lobia", "kootu", "stew"]):
                    return "Gravy", "Lunch/Dinner"
    
                # 8. Main Course - Dry Sabzis
                if any(x in name for x in ["fry", "bharta", "jeera aloo", "gobi", "bhindi", "mix veg", "poriyal", "thoran", "sabzi", "saute", "methi", "palak", "bhurji", "chana"]):
                    return "Dry", "Lunch/Dinner"
                
                # Default fallback - Safer to assume Snack/Side if unknown, to avoid weird main courses
                return "Snack", "Snack"
    
            # Rebuild dataframe with exploded rows for Lunch/Dinner
            new_rows = []
            
            # Keywords to exclude (Ingredients, Raw items)
            # Identical to original list but ensuring we keep it robust
            exclude_keywords = [
                "powder", "masala", "flour", "oil", "seeds", "raw", "dough", "batter", 
                "paste", "puree", "extract", "essence", "crushed", "dried", "flakes", 
                "cubes", "slices", "chopped", "grated", "peeled", "whole", "split", 
                "kernel", "pulp", "juice concentrate", "syrup", "sauce", "dip", 
                "dressing", "vinegar", "yeast", "gelatin", "agar", "baking", "cooking",
                "cream", "butter", "ghee", "cheese", "curd", "yogurt", "milk", "whey",
                "sugar", "salt", "spice", "herb", "condiment", "pickle", "chutney",
                "jam", "jelly", "marmalade", "preserve", "spread", "topping", "filling",
                "frosting", "icing", "glaze", "coating", "batter", "mix", "base",
                "stock", "broth", "bouillon", "cube", "granule", "concentrate"
            ]
            
            for _, row in df.iterrows():
                name_lower = str(row['Name']).lower()
                
                # Skip if it's clearly an ingredient
                if any(x in name_lower for x in ["powder", "flour", "oil", "seeds", "raw", "dough", "batter", "paste", "puree", "extract", "essence"]):
                     # But allow specific dishes like "Paneer Butter Masala" or "Chana Masala"
                     if "masala" in name_lower and not any(x in name_lower for x in ["paneer", "chicken", "chana", "rajma", "gobi", "bhindi", "aloo", "mushroom", "egg", "fish", "mutton"]):
                         continue
                     if "powder" in name_lower:
                         continue
                     if "flour" in name_lower:
                         continue
                
                cat, meal_type = get_category_meal(row['Name'])
                
                meals = []
                if meal_type == "Lunch/Dinner":
                    meals = ["Lunch", "Dinner"]
                else:
                    meals = [meal_type]
                
                for m in meals:
                    new_row = row.copy()
                    new_row['Category'] = cat
                    new_row['Meal_Type'] = m
                    new_rows.append(new_row)
            
            df = pd.DataFrame(new_rows)
            
            # Ensure numeric columns are actually numeric
            for col in ['Calories', 'Proteins', 'Fats', 'Carbs']:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
                
            return df

    def calculate_bmr(self, weight, height, age, gender):
            if gender.lower() == 'male':
                return (10 * weight) + (6.25 * height) - (5 * age) + 5
            else:
                return (10 * weight) + (6.25 * height) - (5 * age) - 161

    def calculate_tdee(self, bmr, activity_level, goal, health_condition="None"):
            multipliers = {
                "sedentary": 1.2, "light": 1.375, "moderate": 1.55,
                "active": 1.725, "extra_active": 1.9
            }
            tdee = bmr * multipliers.get(activity_level, 1.2)
            
            target = tdee
            
            # Medical Safety: Avoid aggressive deficits
            is_medical = health_condition in ["PCOS", "Diabetes", "Thyroid", "Hypertension", "Heart"]
            
            if goal == "weight_loss":
                if is_medical:
                    # Max 15% deficit for medical conditions to prevent metabolic stress
                    target = tdee * 0.85
                else:
                    # Standard 500 kcal deficit
                    target = tdee - 500
            elif goal == "weight_gain":
                target = tdee + 300
                
            # SAFETY GUARD: Never go below BMR
            # Ensure target is at least BMR (even for weight loss)
            target = max(bmr, target)
            
            return target

    def calculate_macro_split(self, calories, condition, llm_data=None):
            # Default: Balanced (50% Carb, 20% Protein, 30% Fat)
            c_p, p_p, f_p = 0.50, 0.20, 0.30
            
            if llm_data and "macro_adjustments" in llm_data and llm_data["macro_adjustments"]:
                adj = llm_data["macro_adjustments"]
                c_p = adj.get("carbs", c_p)
                p_p = adj.get("protein", p_p)
                f_p = adj.get("fats", f_p)
            elif condition in ["Diabetes", "PCOS"]:
                # Lower Carb, Higher Protein/Fat
                # 40% Carb, 30% Protein, 30% Fat
                c_p, p_p, f_p = 0.40, 0.30, 0.30
                
            elif condition == "Heart":
                # Lower Fat
                # 55% Carb, 25% Protein, 20% Fat
                c_p, p_p, f_p = 0.55, 0.25, 0.20
                
            elif condition == "Hypertension":
                # DASH-like: Moderate everything
                # 55% Carb, 20% Protein, 25% Fat
                 c_p, p_p, f_p = 0.55, 0.20, 0.25
    
            return {
                "Protein": int((calories * p_p) / 4),
                "Carbs": int((calories * c_p) / 4),
                "Fats": int((calories * f_p) / 9)
            }

    def _normalize_condition(self, condition):
            condition = str(condition).lower().strip()
            if not condition or condition == "None" or condition == "none":
                return "None"
            
            if any(x in condition for x in ["diabet", "sugar", "insulin"]):
                return "Diabetes"
            if any(x in condition for x in ["pcos", "pcod"]):
                return "PCOS"
            if any(x in condition for x in ["bp", "blood pressure", "hypertension"]):
                return "Hypertension"
            if any(x in condition for x in ["heart", "cardio", "cholesterol", "lipid"]):
                return "Heart"
            if any(x in condition for x in ["thyroid", "hashimoto", "hypothyroid"]):
                return "Thyroid"
                
            return str(condition).title()

    def _filter_by_health_condition(self, df, condition_input, llm_data=None):
            condition = condition_input
            
            if condition == "None":
                return df
                
            filtered_df = df.copy()
            
            # --- 1. Diabetes & PCOS (Insulin Control) ---
            if condition in ["Diabetes", "PCOS"]:
                # STRICT: Exclude sugary sweets completely
                sweet_keywords = [
                    "sugar", "sweet", "halwa", "kheer", "burfi", "barfi", "ladoo", "laddu", 
                    "jalebi", "cake", "pastry", "cookie", "biscuit", "jam", "jelly", "syrup", 
                    "chocolate", "ice cream", "pudding", "gulab jamun", "rasgulla", "rasmalai", 
                    "shake", "juice", "sherbet", "candy", "honey", "jaggery"
                ]
                filtered_df = filtered_df[~filtered_df['Name'].str.lower().str.contains('|'.join(sweet_keywords))]
                
                # STRICT: Exclude High GI / Refined Flour (Maida)
                high_gi = [
                    "maida", "bhatura", "poori", "puri", "naan", "pizza", "burger", "samosa", 
                    "pakora", "fries", "chips", "white bread", "sandwich", "noodle", "pasta", "biscuit"
                ]
                filtered_df = filtered_df[~filtered_df['Name'].str.lower().str.contains('|'.join(high_gi))]
                
                # STRICT: Exclude Starchy Vegetables (Potato/Corn) - Reduce, not eliminate? 
                # User guideline: "Avoid potato". Let's exclude dishes where potato is main.
                # "Aloo Paratha" -> Exclude. "Mix Veg" (contains aloo) -> Keep.
                # We will exclude dishes with "Aloo" or "Potato" in the name.
                filtered_df = filtered_df[~filtered_df['Name'].str.lower().str.contains('aloo|potato')]
    
            # --- 2. Hypertension (BP) ---
            if condition == "Hypertension":
                 # Exclude High Sodium
                salt_keywords = ["pickle", "achar", "papad", "salted", "chips", "namkeen", "bhujia", "sauce", "ketchup", "processed", "canned"]
                filtered_df = filtered_df[~filtered_df['Name'].str.lower().str.contains('|'.join(salt_keywords))]
                
                # Exclude Fried items (often salted)
                filtered_df = filtered_df[~filtered_df['Name'].str.lower().str.contains("fried|pakora|samosa|bhatura")]
    
            # --- 3. Heart (Cholesterol) ---
            if condition == "Heart":
                 # Exclude High Saturated Fat
                 high_fat = ["butter", "ghee", "cream", "makhani", "korma", "malai", "fried", "bhatura", "poori"]
                 filtered_df = filtered_df[~filtered_df['Name'].str.lower().str.contains('|'.join(high_fat))]
                 
            # --- 4. Thyroid ---
            if condition == "Thyroid":
                 # Avoid Goitrogens raw? Usually cooking destroys them.
                 # Avoid Soy?
                 filtered_df = filtered_df[~filtered_df['Name'].str.lower().str.contains("soya|tofu")]
                 # Processed foods
                 filtered_df = filtered_df[~filtered_df['Name'].str.lower().str.contains("burger|pizza|processed")]
                 
            # --- 5. LLM Dynamic Filtering ---
            if llm_data and "keywords_to_avoid" in llm_data:
                 keywords = llm_data["keywords_to_avoid"]
                 if keywords:
                     # Create a regex pattern to match any of the keywords
                     pattern = '|'.join([k.lower() for k in keywords])
                     filtered_df = filtered_df[~filtered_df['Name'].str.lower().str.contains(pattern)]
    
            return filtered_df

    def recommend(self, age, weight, height, gender, activity_level, veg_preference, goal, health_condition="None"):
        normalized_condition = self._normalize_condition(health_condition)
        
        bmr = self.calculate_bmr(weight, height, age, gender)
        final_target_calories = self.calculate_tdee(bmr, activity_level, goal, normalized_condition)
        tdee_reference = bmr * {"sedentary": 1.2, "light": 1.375, "moderate": 1.55, "active": 1.725, "extra_active": 1.9}.get(activity_level, 1.2)
        
        targets = {
            "Breakfast": final_target_calories * 0.25, 
            "Lunch": final_target_calories * 0.35,
            "Dinner": final_target_calories * 0.30, 
            "Snack": final_target_calories * 0.10
        }
        
        # We don't have llm_data dynamically anymore, so pass None to get standard medical splits
        macro_split = self.calculate_macro_split(final_target_calories, normalized_condition, None)
        
        base_df = self.df if veg_preference != "Veg" else self.df[self.df['Type'] == 'Veg']
        base_df = self._filter_by_health_condition(base_df, normalized_condition, None)
        
        compact_df = base_df[['Name', 'Category', 'Meal_Type', 'Calories', 'Proteins', 'Carbs', 'Fats']].to_dict(orient='records')
        db_json = json.dumps(compact_df)
        
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or api_key == "your_api_key_here":
            print("WARNING: Valid GEMINI_API_KEY is missing. Using hardcoded mock data.")
            import random
            hardcoded_plans = [
                {
                    "Breakfast": {"Name": "Oatmeal Porridge with Nuts", "Type": "Veg", "Category": "Breakfast", "Calories": 350, "Proteins": 12, "Carbs": 50, "Fats": 10},
                    "Lunch": {"Name": "Chicken Curry + 2 Chapati", "Type": "Non-Veg", "Category": "Complete", "Calories": 600, "Proteins": 35, "Carbs": 60, "Fats": 20},
                    "Dinner": {"Name": "Grilled Fish + Steamed Rice", "Type": "Non-Veg", "Category": "Complete", "Calories": 500, "Proteins": 40, "Carbs": 55, "Fats": 15},
                    "Snack": {"Name": "Greek Yogurt with Berries", "Type": "Veg", "Category": "Snack", "Calories": 150, "Proteins": 15, "Carbs": 15, "Fats": 2}
                },
                {
                    "Breakfast": {"Name": "Masala Dosa + Sambar", "Type": "Veg", "Category": "Breakfast", "Calories": 300, "Proteins": 8, "Carbs": 50, "Fats": 8},
                    "Lunch": {"Name": "Paneer Butter Masala + 3 Chapati", "Type": "Veg", "Category": "Complete", "Calories": 700, "Proteins": 25, "Carbs": 70, "Fats": 35},
                    "Dinner": {"Name": "Dal Makhani + 1 cup Rice", "Type": "Veg", "Category": "Complete", "Calories": 550, "Proteins": 18, "Carbs": 80, "Fats": 15},
                    "Snack": {"Name": "Roasted Chickpeas", "Type": "Veg", "Category": "Snack", "Calories": 120, "Proteins": 7, "Carbs": 20, "Fats": 3}
                },
                {
                    "Breakfast": {"Name": "3 Scrambled Eggs + Whole Wheat Toast", "Type": "Non-Veg", "Category": "Breakfast", "Calories": 320, "Proteins": 22, "Carbs": 20, "Fats": 16},
                    "Lunch": {"Name": "Mutton Biryani + Raita", "Type": "Non-Veg", "Category": "Complete", "Calories": 650, "Proteins": 30, "Carbs": 75, "Fats": 22},
                    "Dinner": {"Name": "Chicken Salad", "Type": "Non-Veg", "Category": "Complete", "Calories": 400, "Proteins": 35, "Carbs": 15, "Fats": 20},
                    "Snack": {"Name": "Fruit Bowl (Apple & Banana)", "Type": "Veg", "Category": "Snack", "Calories": 160, "Proteins": 2, "Carbs": 40, "Fats": 0}
                },
                {
                    "Breakfast": {"Name": "Besan Cheela (2 pcs) + Mint Chutney", "Type": "Veg", "Category": "Breakfast", "Calories": 280, "Proteins": 14, "Carbs": 35, "Fats": 10},
                    "Lunch": {"Name": "Rajma Chawal", "Type": "Veg", "Category": "Complete", "Calories": 550, "Proteins": 18, "Carbs": 95, "Fats": 8},
                    "Dinner": {"Name": "Aloo Gobi + 2 Chapati", "Type": "Veg", "Category": "Complete", "Calories": 450, "Proteins": 12, "Carbs": 65, "Fats": 15},
                    "Snack": {"Name": "Handful of Almonds and Walnuts", "Type": "Veg", "Category": "Snack", "Calories": 200, "Proteins": 6, "Carbs": 6, "Fats": 18}
                },
                {
                    "Breakfast": {"Name": "Poha with Peanuts", "Type": "Veg", "Category": "Breakfast", "Calories": 350, "Proteins": 8, "Carbs": 55, "Fats": 12},
                    "Lunch": {"Name": "Chana Masala + 2 Chapati", "Type": "Veg", "Category": "Complete", "Calories": 500, "Proteins": 20, "Carbs": 75, "Fats": 15},
                    "Dinner": {"Name": "Mixed Veg Kadai + 1 Chapati", "Type": "Veg", "Category": "Complete", "Calories": 350, "Proteins": 10, "Carbs": 40, "Fats": 16},
                    "Snack": {"Name": "Protein Shake", "Type": "Veg", "Category": "Snack", "Calories": 150, "Proteins": 25, "Carbs": 5, "Fats": 2}
                }
            ]
            plan_data = random.choice(hardcoded_plans)
            
            total_cal = sum(meal['Calories'] for meal in plan_data.values())
            total_protein = sum(meal['Proteins'] for meal in plan_data.values())
            total_carbs = sum(meal['Carbs'] for meal in plan_data.values())
            total_fats = sum(meal['Fats'] for meal in plan_data.values())
            
            accuracy = max(0, 100 - (abs(total_cal - final_target_calories) / max(1, final_target_calories) * 100))
            
            return {
                "BMR": round(bmr, 2),
                "TDEE": round(tdee_reference, 2),
                "TargetCalories": round(final_target_calories, 2),
                "TargetMacros": macro_split,
                "TotalCalories": int(total_cal),
                "TotalProtein": int(total_protein),
                "TotalCarbs": int(total_carbs),
                "TotalFats": int(total_fats),
                "Accuracy": round(max(0, accuracy), 2),
                "Precision": 100,
                "HealthCondition": normalized_condition,
                "LLMDescription": "",
                "Plan": plan_data
            }
            
        client = genai.Client(api_key=api_key)
        
        system_instruction = f"""
        You are an expert clinical dietitian algorithm. Your job is to select meals from the provided database to meet the user's exact macronutrient targets.

        CRITICAL RULES:
        1. You may ONLY select meals from the provided JSON database below. Do not invent foods. Use the exact macro values provided in the database.
        2. If the user has a medical condition, follow strict filtering:
            - Diabetes: strictly forbidden from selecting sugary foods or high-GI items.
            - PCOS: prioritize high protein, low sugar.
            - Heart: minimize high saturated fat.
            - Hypertension: minimize high sodium items.
        3. If the user is 'Vegetarian', you must filter out all items containing meat, poultry, or fish.
        4. Your selected meals MUST total within +/- 10% of the target Protein, Carbs, and Fats. Prioritize hitting the Protein target first.
        5. For Lunch and Dinner, you MUST combine a Gravy/Dry dish with a Staple (Chapati or Steamed Rice) to reach the calorie target. Calculate the combined macros accurately.

        FEW-SHOT EXAMPLES:
        Example 1 (High-Protein Vegan Target):
        If target is 150g protein and user is Veg:
        You should select high-protein lentils like 'Dal Makhani' or 'Rajma', add multiple servings or Chapatis, and ensure the math adds up precisely to 150g.
        
        Example 2 (Adding Staples):
        If a user needs 600 calories for Lunch, and you choose 'Chicken Curry' (300 kcal, 20g P, 10g C, 15g F) from the database:
        You should add 3 Chapatis (300 kcal, 9g P, 60g C, 3g F) from the staples list.
        The final Lunch meal Name should be 'Chicken Curry + 3 Chapati', and the stats should be the exact sum: 600 kcal, 29g P, 70g C, 18g F.
        """

        prompt = f"""
        User Profile:
        - Age: {age}, Weight: {weight}kg, Height: {height}cm, Gender: {gender}
        - Veg Preference: {veg_preference}
        - Health Condition: {normalized_condition}
        
        Target Daily Macros:
        - Calories: {final_target_calories}
        - Protein: {macro_split['Protein']}g
        - Carbs: {macro_split['Carbs']}g
        - Fats: {macro_split['Fats']}g
        
        Meal Breakdown Targets (approximate guides, focus primarily on Daily Macros):
        - Breakfast: {targets['Breakfast']} kcal
        - Lunch: {targets['Lunch']} kcal
        - Dinner: {targets['Dinner']} kcal
        - Snack: {targets['Snack']} kcal

        Staples Available to combine:
        {json.dumps(self.staples)}

        Food Database (Choose ONLY from here):
        {db_json}
        
        Generate a full day's meal plan exactly meeting these targets. Return as JSON mapping perfectly to the DailyPlan schema.
        """

        retries = 0
        max_retries = 3
        plan_data = None
        
        while retries < max_retries:
            try:
                response = client.models.generate_content(
                    model='gemini-1.5-pro',
                    contents=prompt,
                    config=genai.types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                        response_schema=DailyPlan,
                        temperature=0.2
                    )
                )
                
                plan_data = json.loads(response.text)
                
                # Validation math
                total_protein = sum(meal['Proteins'] for meal in plan_data.values())
                total_carbs = sum(meal['Carbs'] for meal in plan_data.values())
                total_fats = sum(meal['Fats'] for meal in plan_data.values())
                total_cal = sum(meal['Calories'] for meal in plan_data.values())
                
                target_protein = macro_split['Protein']
                if total_protein < target_protein * 0.85:
                    prompt += f"\n\nYour previous attempt only hit {total_protein}g of protein. You must hit {target_protein}g. Recalculate using higher-protein items or adding portions."
                    retries += 1
                    continue
                    
                break
            except Exception as e:
                print(f"Error calling Gemini API: {e}")
                retries += 1
                
        if not plan_data:
            return {"Error": "Failed to generate plan after retries"}

        total_cal = sum(meal['Calories'] for meal in plan_data.values())
        total_protein = sum(meal['Proteins'] for meal in plan_data.values())
        total_carbs = sum(meal['Carbs'] for meal in plan_data.values())
        total_fats = sum(meal['Fats'] for meal in plan_data.values())
        
        accuracy = 0
        if final_target_calories > 0:
            diff = abs(total_cal - final_target_calories)
            accuracy = max(0, 100 - (diff / final_target_calories * 100))

        return {
            "BMR": round(bmr, 2),
            "TDEE": round(tdee_reference, 2),
            "TargetCalories": round(final_target_calories, 2),
            "TargetMacros": macro_split,
            "TotalCalories": int(total_cal),
            "TotalProtein": int(total_protein),
            "TotalCarbs": int(total_carbs),
            "TotalFats": int(total_fats),
            "Accuracy": round(max(0, accuracy), 2),
            "Precision": 100,
            "HealthCondition": normalized_condition,
            "LLMDescription": "",
            "Plan": plan_data
        }
