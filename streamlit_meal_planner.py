import streamlit as st
import pandas as pd
import requests
import os
from pathlib import Path
from data import food_items_breakfast, food_items_lunch, food_items_dinner
from meal_utils import (
    UNITS_CM_TO_IN,
    UNITS_KG_TO_LB,
    UNITS_LB_TO_KG,
    UNITS_IN_TO_CM,
    calculate_bmr,
    fallback_meal_description,
    generate_items_list,
    knapsack,
)
from wellness import render_wellness_hub
from prompts import pre_prompt_b, pre_prompt_l, pre_prompt_d, pre_breakfast, pre_lunch, pre_dinner, end_text, \
    example_response_l, example_response_d, negative_prompt

st.set_page_config(page_title="AI-Powered Health Tracking System", page_icon="💚")

# Configure Groq API
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
secrets_file = Path(__file__).resolve().parent / ".streamlit" / "secrets.toml"
if secrets_file.exists():
    try:
        GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
    except KeyError:
        GROQ_API_KEY = os.getenv("GROQ_API_KEY")
else:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

HEADERS = {
    "Authorization": f"Bearer {GROQ_API_KEY}",
    "Content-Type": "application/json"
} if GROQ_API_KEY else None


def generate_meal_description(user_content):
    try:
        response = requests.post(
            GROQ_API_URL,
            headers=HEADERS,
            json={
                "model": GROQ_MODEL,
                "messages": [{"role": "user", "content": user_content}],
            },
            timeout=60,
        )
    except requests.exceptions.Timeout:
        return None, "The meal service took too long to respond. Please try again."
    except requests.exceptions.RequestException as error:
        return None, f"Could not connect to the meal service: {error}"

    try:
        response_json = response.json()
    except ValueError:
        return None, f"The meal service returned an unreadable response (HTTP {response.status_code})."
    if not isinstance(response_json, dict):
        return None, f"The meal service returned an unexpected response (HTTP {response.status_code})."

    if response.status_code >= 400:
        error_data = response_json.get("error", {})
        detail = error_data.get("message") if isinstance(error_data, dict) else str(error_data)
        if response.status_code == 401:
            return None, (
                "Groq rejected the API key (401 Unauthorized). Create or copy a valid key "
                "from the Groq Console, set `GROQ_API_KEY = \"your-key\"` in "
                "`.streamlit/secrets.toml`, then restart the app. Never share the key in chat."
            )
        if response.status_code == 429:
            return None, "Groq rate or usage limit reached. Please try again later."
        if response.status_code == 403:
            return None, (
                "Groq denied access (403). Check whether your account has access to the "
                "configured model."
            )
        if response.status_code == 404:
            return None, (
                f"Groq could not find or allow model `{GROQ_MODEL}` (404). Set `GROQ_MODEL` "
                "to an active chat model available to your account."
            )
        return None, f"Groq request failed (HTTP {response.status_code}): {detail or 'unknown API error'}"

    choices = response_json.get("choices")
    if not isinstance(choices, list) or not choices:
        return None, "Groq returned no meal description. Check the selected model and try again."
    message = choices[0].get("message", {})
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str) or not content.strip():
        return None, "Groq returned an empty meal description. Please try again."
    return content, None

st.title("AI-Powered Health Tracking System")
st.divider()

st.write(
    "Track sleep, movement, hydration, and personal goals in one place. Your meal planner can "
    "also use your health-tracking progress to tailor meal suggestions."
)

st.divider()
selected_section = render_wellness_hub()
if not selected_section:
    st.info("Sign in or create a wellness profile to access health tracking.")
    st.stop()
if selected_section != "Meal Planner":
    st.stop()
st.divider()

st.header("Meal Planner")
st.markdown("*AI meal descriptions powered by Groq · OpenAI GPT-OSS 20B*")
st.write("Enter your information:")
st.caption(
    "Choose units first. Meal-planner details are kept only for this browser session; "
    "the name from your wellness profile is saved separately."
)


def reset_meal_plan():
    st.session_state["meal_details_saved"] = False
    st.session_state["clicked"] = False


unit_preference = st.radio(
    "Preferred units:",
    ["Metric (kg, cm)", "Imperial (lb, ft + in)"],
    key="meal_unit_preference",
    on_change=reset_meal_plan,
)

if "clicked" not in st.session_state:
    st.session_state.clicked = False

with st.form("meal_profile_form"):
    name = st.text_input("Enter your name", key="meal_name")
    age = st.number_input("Enter your age", min_value=0, step=1, key="meal_age")

    if unit_preference == "Metric (kg, cm)":
        weight = st.number_input(
            "Enter your weight (kg)", min_value=0.0, step=0.1, key="meal_weight_kg"
        )
        height = st.number_input(
            "Enter your height (cm)", min_value=0.0, step=0.1, key="meal_height_cm"
        )
    else:
        weight_lb = st.number_input(
            "Enter your weight (lb)", min_value=0.0, step=0.1, key="meal_weight_lb"
        )
        col1, col2 = st.columns(2)
        with col1:
            height_ft = st.number_input(
                "Enter your height (ft)", min_value=0.0, step=1.0, key="meal_height_ft"
            )
        with col2:
            height_in = st.number_input(
                "Enter your height (in)", min_value=0.0, step=0.1, key="meal_height_in"
            )
        weight = weight_lb * UNITS_LB_TO_KG
        height = (height_ft * 12 + height_in) * UNITS_IN_TO_CM

    gender = st.radio("Choose your gender:", ["Male", "Female"], key="meal_gender")
    save_details = st.form_submit_button("Use these details")
    create_basket = st.form_submit_button("Create a Basket", type="primary")

if save_details or create_basket:
    validation_errors = []
    if not name.strip():
        validation_errors.append("Enter your name.")
    if age <= 0:
        validation_errors.append("Enter a valid age greater than 0.")
    if weight <= 0:
        validation_errors.append("Enter a valid weight greater than 0.")
    if height <= 0:
        validation_errors.append("Enter a valid height greater than 0.")

    if validation_errors:
        st.session_state["meal_details_saved"] = False
        st.session_state["clicked"] = False
        for error in validation_errors:
            st.error(error)
    else:
        st.session_state["meal_details_saved"] = True
        st.session_state["clicked"] = create_basket
        if save_details:
            st.success("Your information is saved for this browser session.")

example_response = f"This is just an example but use your creativity: You can start with, Hello {name}! I'm thrilled to be your meal planner for the day, and I've crafted a delightful and flavorful meal plan just for you. But fear not, this isn't your ordinary, run-of-the-mill meal plan. It's a culinary adventure designed to keep your taste buds excited while considering the calories you can intake. So, get ready!"


def get_user_preferences():
    preferences = st.multiselect("Choose your food preferences:", list(food_items_breakfast.keys()))
    return preferences


def get_user_allergies():
    allergies = st.multiselect("Choose your food allergies:", list(food_items_breakfast.keys()))
    return allergies




profile_saved = st.session_state.get("meal_details_saved", False)
if profile_saved:
    bmr = calculate_bmr(weight, height, age, gender)
    round_bmr = round(bmr, 2)
    st.subheader(f"Estimated basal metabolic rate (BMR): {round_bmr} kcal/day")
    st.caption("This is a rough BMR estimate, not your total daily energy requirement.")
else:
    st.info("Save your personal information before creating a meal basket.")

health_context = st.session_state.get("health_tracking_context", {})


def format_health_metric(value, unit):
    return f"{value:g} {unit}" if isinstance(value, (int, float)) else "not logged"


health_context_summary = (
    f"sleep averaged {format_health_metric(health_context.get('sleep_average_hours'), 'hours')} "
    f"(goal {format_health_metric(health_context.get('sleep_goal_hours'), 'hours')} "
    f"for {format_health_metric(health_context.get('sleep_goal_nights'), 'nights/week')}); "
    f"movement {format_health_metric(health_context.get('movement_sessions'), 'sessions')} "
    f"of {format_health_metric(health_context.get('movement_goal_sessions'), 'sessions')} goal and "
    f"{format_health_metric(health_context.get('movement_minutes'), 'active minutes')} of "
    f"{format_health_metric(health_context.get('movement_goal_minutes'), 'active minutes')} goal this week; "
    f"routine {health_context.get('routine_activity', 'not set')} for "
    f"{', '.join(health_context.get('routine_days', [])) or 'no planned days'} at "
    f"{format_health_metric(health_context.get('routine_minutes'), 'minutes/session')}; "
    f"hydration averaged {format_health_metric(health_context.get('hydration_average_ml'), 'ml/day')} "
    f"(goal {format_health_metric(health_context.get('hydration_goal_ml'), 'ml/day')} on "
    f"{format_health_metric(health_context.get('hydration_goal_days'), 'days/week')})"
)
health_context_prompt = (
    f"Recent wellness data: {health_context_summary}. Use these trends to personalize meal "
    "balance and practical suggestions without making medical claims. Explain briefly how "
    "they informed this meal, prefer balanced nourishing ingredients, and do not prescribe "
    "supplements or treatment."
)

choose_algo = "Knapsack"


if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    if message["content"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

if st.session_state.clicked and profile_saved:
    calories_breakfast = round((bmr * 0.5), 2)
    calories_lunch = round((bmr * (1 / 3)), 2)
    calories_dinner = round((bmr * (1 / 6)), 2)

    if choose_algo == "Random Greedy":
        meal_items_morning, cal_m = generate_items_list(calories_breakfast, food_items_breakfast)
        meal_items_lunch, cal_l = generate_items_list(calories_lunch, food_items_lunch)
        meal_items_dinner, cal_d = generate_items_list(calories_dinner, food_items_dinner)

    else:
        meal_items_morning, cal_m = knapsack(int(calories_breakfast), food_items_breakfast)
        meal_items_lunch, cal_l = knapsack(int(calories_lunch), food_items_lunch)
        meal_items_dinner, cal_d = knapsack(int(calories_dinner), food_items_dinner)
    st.header("Your Personalized Meal Plan")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.write("Calories for Morning: " + str(calories_breakfast))
        st.dataframe(pd.DataFrame({"Morning": meal_items_morning}))
        st.write("Total Calories: " + str(cal_m))

    with col2:
        st.write("Calories for Lunch: " + str(calories_lunch))
        st.dataframe(pd.DataFrame({"Lunch": meal_items_lunch}))
        st.write("Total Calories: " + str(cal_l))

    with col3:
        st.write("Calories for Dinner: " + str(calories_dinner))
        st.dataframe(pd.DataFrame({"Dinner": meal_items_dinner}))
        st.write("Total Calories: " + str(cal_d))

    if st.button("Generate Meal Plan"):
        st.markdown("""---""")
        meal_requests = [
            (
                "Breakfast",
                meal_items_morning,
                pre_prompt_b + str(meal_items_morning) + example_response + pre_breakfast
                + health_context_prompt + negative_prompt,
            ),
            (
                "Lunch",
                meal_items_lunch,
                pre_prompt_l + str(meal_items_lunch) + example_response + pre_lunch
                + health_context_prompt + negative_prompt,
            ),
            (
                "Dinner",
                meal_items_dinner,
                pre_prompt_d + str(meal_items_dinner) + example_response + pre_dinner
                + health_context_prompt + negative_prompt,
            ),
        ]
        ai_available = HEADERS is not None
        if not ai_available:
            st.warning(
                "GROQ_API_KEY is not configured. Add it to `.streamlit/secrets.toml` "
                "and restart the app. Basic meal suggestions are shown below meanwhile."
            )

        for meal_name, ingredients, user_content in meal_requests:
            st.subheader(meal_name)
            full_response = None
            if ai_available:
                full_response, error = generate_meal_description(user_content)
                if error:
                    st.warning(error)
                    ai_available = False

            if full_response:
                with st.chat_message("assistant"):
                    st.markdown(full_response)
                st.session_state.messages.append(
                    {"role": "assistant", "content": full_response}
                )
            else:
                st.info(
                    fallback_meal_description(
                        meal_name, ingredients, health_context_summary
                    )
                )
            st.markdown("""---""")

        st.write("Thank you for using our AI app! I hope you enjoyed it!")
hide_streamlit_style = """
                    <style>
                    # MainMenu {visibility: hidden;}
                    footer {visibility: hidden;}
                    footer:after {
                    content:'Built by Shravan and Team'; 
                    visibility: visible;
    	            display: block;
    	            position: relative;
    	            # background-color: red;
    	            padding: 15px;
    	            top: 2px;
    	            }
    	            #ai-meal-planner {
    	              text-align: center; !important
        	            }
                    </style>
                    """
st.markdown(hide_streamlit_style, unsafe_allow_html=True)
