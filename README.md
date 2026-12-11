
# 🥗 AI-Powered Health Tracking System & Meal Planner

An intelligent wellness and nutrition management application built with Python and Streamlit. It helps users monitor their daily health activities, track wellness goals, maintain healthy routines, and generate personalized meal suggestions using AI.

## 📌 Project Overview

The AI-Powered Health Tracking System combines personal wellness tracking and AI-assisted meal planning in one application.

Users can create individual wellness profiles, monitor sleep, track physical activities, record water intake, manage weekly goals, and generate meal recommendations based on estimated calorie requirements.

## ✨ Key Features

### 1. User Authentication & Profile Management
- Create wellness profiles with name, username, and password.
- Username validation (3–32 lowercase letters, numbers, or underscores).
- Automatic conversion of usernames to lowercase.
- Password validation with a minimum of 8 characters.
- Secure password storage using salted PBKDF2 hashing.
- Sign-in and sign-out functionality.
- Separate wellness records for each user profile.

### 2. Health & Wellness Tracking

#### 📊 Overview Dashboard
- Weekly average sleep duration.
- Movement sessions and active minutes.
- Average daily water consumption.
- Sleep and movement streaks.
- 30-day sleep and hydration trends.
- Movement activity charts.
- Personalized wellness suggestions.

#### 😴 Sleep Tracking
- Record daily sleep duration.
- Add, update, and delete sleep records.
- View complete sleep history.

#### 🏃 Movement Tracking
- Create weekly activity routines.
- Select activities, planned days, and session duration.
- Record workout dates and durations.
- Edit and delete workout entries.
- View workout history.

#### 💧 Hydration Tracking
- Record daily water consumption in millilitres.
- Track progress toward hydration targets.
- Compare water intake against daily reminders.
- Delete and review hydration records.

#### 🎯 Goals & Challenges
- Set weekly sleep goals.
- Define workout and active-minute targets.
- Set hydration goals.
- Monitor weekly challenge progress.
- View remaining targets and completed challenges.

### 3. AI-Powered Meal Planner 🍽️

- Calculate estimated Basal Metabolic Rate (BMR).
- Enter age, weight, height, name, and gender.
- Supports metric and imperial measurement units.
- Save personal details during the current browser session.
- Generate breakfast, lunch, and dinner ingredient selections.
- Uses a Knapsack Algorithm for ingredient selection based on calorie targets.
- Integrates Groq AI to generate meal descriptions.
- Provides fallback meal suggestions when the AI service is unavailable.
- Uses recent sleep, movement, hydration, goals, and routine data as meal-generation context.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / UI | Streamlit |
| Database | SQLite |
| Authentication | PBKDF2 Password Hashing |
| AI Integration | Groq API |
| Algorithm | Knapsack Algorithm |
| Data Visualization | Streamlit Charts |
| Testing | Pytest |
| Configuration | Python Environment Variables |

## 🏗️ Project Structure

```text
AI-Meal-Planner/
│
├── .streamlit/
├── tests/
│
├── chat.py
├── data.py
├── kba.py
├── main.py
├── meal_utils.py
├── prompts.py
├── streamlit_meal_planner.py
├── wellness.py
├── wellness_store.py
│
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── .gitignore
│
├── README.md
│
└── wellness.sqlite3  # Generated locally when the app runs
```

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10 or above.
- pip package manager.
- Git.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Henvitha26/AI-Meal-Planner.git
```

### Step 2: Navigate to the Project

```bash
cd AI-Meal-Planner
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Groq API

Create a `.env` file if your application uses environment variables, and add:

```env
GROQ_API_KEY=your_groq_api_key
```

Keep your API key private. Never commit `.env` to GitHub.

### Step 7: Run the Application

```bash
streamlit run main.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

## 🧪 Testing

Run the test suite using:

```bash
pytest
```

To generate a test coverage report:

```bash
pytest --cov=. --cov-report=term-missing
```

## 🗄️ Database & Data Storage

The application uses a local SQLite database.

- Wellness profiles and authentication information.
- Sleep records.
- Workout history.
- Hydration records.
- Weekly goals and activity routines.

The default database file is:

`wellness.sqlite3`

Meal planner personal details are stored only in the current Streamlit session and are not persisted in the wellness database.

## 🔐 Security & Privacy

- Passwords are stored using salted PBKDF2 hashes.
- Each wellness profile maintains separate tracking records.
- API credentials should be stored in environment variables.
- The SQLite database is not encrypted by default.
- Avoid storing real health information in public deployments without appropriate authentication, access controls, and encrypted storage.

## 📸 Application Screenshots

Screenshots are displayed at a controlled width to keep the README clean and easy to navigate.

### 1. Application Dashboard
<img src="AI1.png" width="600" alt="Health Tracking Dashboard"/>

### 2. Sleep Tracking
<img src="Ai2.png" width="600" alt="Sleep Tracking"/>

### 3. Movement Tracking
<img src="Ai3.png" width="600" alt="Movement Tracking"/>

### 4. Hydration Tracking
<img src="Ai4.png" width="600" alt="Hydration Tracking"/>

### 5. Goals & Challenges
<img src="Ai5.png" width="600" alt="Goals and Challenges"/>

### 6. Meal Planner
<img src="Ai6.png" width="600" alt="AI Meal Planner"/>

### 7. Personalized Meal Suggestions
<img src="Ai7.png" width="600" alt="Personalized Meal Suggestions"/>

### 8. Wellness Insights
<img src="Ai8.png" width="600" alt="Wellness Insights"/>

## 🚀 Future Enhancements

- Integration with wearable health devices.
- Advanced nutrition analysis.
- Weekly and monthly wellness reports.
- Improved personalized AI recommendations.
- Cloud-based database and secure deployment.
- Enhanced health analytics and visualizations.

## 👩‍💻 Author

**Harshitha Punuru**

GitHub: [Henvitha26](https://github.com/Henvitha26)

Project Repository: [AI-Powered Health Tracking System](https://github.com/Henvitha26/AI-Meal-Planner)

---

⭐ If you find this project useful, consider giving it a star!

**Disclaimer:** This application is intended for general wellness tracking and informational meal suggestions. It is not a substitute for professional medical or nutritional advice.
