from datetime import date, timedelta

import pandas as pd
import streamlit as st

import wellness_store as store


ACTIVITIES = ["Walk", "Strength", "Yoga", "Cycling", "Run", "Dance", "Mobility"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
def _week_dates(today):
    start = today - timedelta(days=today.weekday())
    return [start + timedelta(days=offset) for offset in range(7) if start + timedelta(days=offset) <= today]


def _date_key(day):
    return day.isoformat()


def _current_streak(qualifying_dates, today):
    cursor = today if today in qualifying_dates else today - timedelta(days=1)
    streak = 0
    while cursor in qualifying_dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def _clear_meal_details():
    for key in (
        "meal_name",
        "meal_age",
        "meal_weight_kg",
        "meal_height_cm",
        "meal_weight_lb",
        "meal_height_ft",
        "meal_height_in",
        "meal_gender",
        "meal_unit_preference",
    ):
        st.session_state.pop(key, None)
    st.session_state["meal_details_saved"] = False
    st.session_state["clicked"] = False
    st.session_state["messages"] = []
    st.session_state.pop("health_tracking_context", None)


def _activate_profile(username):
    profile = store.get_profile(username)
    if profile is None:
        return False
    _clear_meal_details()
    st.session_state["wellness_username"] = username
    st.session_state["wellness_display_name"] = profile["display_name"]
    st.session_state["meal_name"] = profile["display_name"]
    return True


def _show_login():
    st.markdown("### Your personal wellness profile")
    st.caption("Create a profile to keep your wellness logs separate and available when you return.")
    login_tab, create_tab = st.tabs(["Sign in", "Create profile"])

    with login_tab:
        with st.form("wellness_login_form"):
            username = st.text_input("Username", key="wellness_login_username").strip().lower()
            password = st.text_input("Password", type="password", key="wellness_login_password")
            submitted = st.form_submit_button("Sign in", type="primary")
        if submitted:
            if store.verify_profile(username, password):
                if _activate_profile(username):
                    st.rerun()
                else:
                    st.error("This profile is no longer available.")
            else:
                st.error("We couldn't sign you in with those details.")

    with create_tab:
        with st.form("wellness_register_form"):
            display_name = st.text_input("Your name", key="wellness_new_display_name").strip()
            username = st.text_input("Choose a username", key="wellness_new_username").strip().lower()
            password = st.text_input("Create a password", type="password", key="wellness_new_password")
            confirm = st.text_input("Confirm password", type="password", key="wellness_confirm_password")
            submitted = st.form_submit_button("Create my profile", type="primary")
        if submitted:
            if password != confirm:
                st.error("The passwords don't match.")
            else:
                try:
                    created = store.register_profile(
                        username, password, display_name=display_name
                    )
                except ValueError as error:
                    st.error(str(error))
                else:
                    if created:
                        if _activate_profile(username):
                            st.rerun()
                        else:
                            st.error("Your profile was created, but couldn't be loaded.")
                    else:
                        st.error("That username is already in use.")
    st.caption("Usernames: 3–32 lowercase letters, numbers, or underscores. Passwords: at least 8 characters.")


def _history_chart(today, sleep_logs, workouts, hydration_logs):
    dates = [today - timedelta(days=offset) for offset in range(29, -1, -1)]
    workout_minutes = {}
    for workout in workouts:
        workout_minutes[workout["log_date"]] = (
            workout_minutes.get(workout["log_date"], 0) + workout["minutes"]
        )
    index = [day.strftime("%b %d") for day in dates]
    return (
        pd.DataFrame(
            {
                "Hours slept": [sleep_logs.get(_date_key(day), {}).get("hours") for day in dates],
                "Hydration (L)": [
                    hydration_logs.get(_date_key(day), 0) / 1000
                    if _date_key(day) in hydration_logs
                    else None
                    for day in dates
                ],
            },
            index=index,
        ),
        pd.DataFrame(
            {"Active minutes": [workout_minutes.get(_date_key(day)) for day in dates]},
            index=index,
        ),
    )


def _flash_and_rerun(message):
    st.session_state["wellness_flash"] = message
    st.rerun()


def render_wellness_hub():
    store.initialize_database()
    st.markdown(
        """
        <style>
        .block-container {padding-top: 2rem; padding-bottom: 3rem;}
        [data-testid="stTabs"] button {font-weight: 650; padding-top: .8rem; padding-bottom: .8rem;}
        [data-testid="stMetric"] {
            background: linear-gradient(135deg, rgba(33, 150, 125, .12), rgba(91, 124, 250, .08));
            border: 1px solid rgba(120, 140, 160, .18);
            padding: 1rem 1.1rem;
            border-radius: 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="background: linear-gradient(120deg, #0f766e, #2563eb);
                    border-radius: 22px; padding: 28px 32px; margin: 8px 0 24px;
                    box-shadow: 0 12px 30px rgba(37, 99, 235, .16);">
            <div style="color: #c9fff1; font-size: 12px; font-weight: 700;
                        letter-spacing: 2px;">YOUR WELLNESS HUB</div>
            <h2 style="color: white; margin: 8px 0;">Feel better, one habit at a time</h2>
            <p style="color: #e4efff; margin: 0;">
                Track your rest, shape a movement routine, and celebrate steady progress.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    username = st.session_state.get("wellness_username")
    if not username:
        _show_login()
        return False

    profile = store.get_profile(username)
    if profile is None:
        st.session_state.pop("wellness_username", None)
        st.session_state.pop("wellness_display_name", None)
        st.error("This profile is no longer available. Please sign in again.")
        return False

    header_col, logout_col = st.columns([5, 1])
    with header_col:
        st.caption(f"Signed in as **{username}** · Your wellness logs are saved in a local database.")
    with logout_col:
        if st.button("Sign out", key="wellness_sign_out"):
            st.session_state.pop("wellness_username", None)
            st.session_state.pop("wellness_display_name", None)
            _clear_meal_details()
            st.rerun()
    flash = st.session_state.pop("wellness_flash", None)
    if flash:
        st.success(flash)

    sleep_logs = store.get_sleep_logs(username)
    workouts = store.get_workouts(username)
    hydration_logs = store.get_hydration_logs(username)
    goals = profile["goals"]
    routine = profile["routine"]
    today = date.today()
    week_keys = {_date_key(day) for day in _week_dates(today)}
    weekly_sleep = {
        log_date
        for log_date, entry in sleep_logs.items()
        if log_date in week_keys and entry["hours"] >= goals["sleep_hours"]
    }
    weekly_workouts = [workout for workout in workouts if workout["log_date"] in week_keys]
    weekly_minutes = sum(workout["minutes"] for workout in weekly_workouts)
    weekly_water_days = {
        log_date
        for log_date, amount in hydration_logs.items()
        if log_date in week_keys and amount >= goals["hydration_ml"]
    }
    logged_sleep = [
        entry["hours"]
        for log_date, entry in sleep_logs.items()
        if log_date in week_keys
    ]
    sleep_average = sum(logged_sleep) / len(logged_sleep) if logged_sleep else 0
    water_average = (
        sum(hydration_logs.get(key, 0) for key in week_keys) / len(week_keys)
        if week_keys
        else 0
    )
    logged_water = [
        amount
        for log_date, amount in hydration_logs.items()
        if log_date in week_keys
    ]

    selected_section = st.sidebar.radio(
        "Health tracking sections",
        ["Overview", "Sleep", "Movement", "Hydration", "Goals & challenges", "Meal Planner"],
        key="wellness_section",
    )
    if selected_section == "Overview":
        st.subheader("Your week at a glance")
        metric_cols = st.columns(4)
        metric_cols[0].metric("Sleep average", f"{sleep_average:.1f} hrs")
        metric_cols[1].metric("Movement sessions", f"{len(weekly_workouts)} / {goals['workouts']}")
        metric_cols[2].metric("Active minutes", f"{weekly_minutes} / {goals['active_minutes']}")
        metric_cols[3].metric("Water daily avg.", f"{water_average:.0f} ml")

        sleep_streak_dates = {
            date.fromisoformat(log_date)
            for log_date, entry in sleep_logs.items()
            if entry["hours"] >= goals["sleep_hours"]
        }
        movement_streak_dates = {
            date.fromisoformat(workout["log_date"])
            for workout in workouts
        }
        streak_cols = st.columns(2)
        streak_cols[0].metric(
            "Sleep goal streak", f"{_current_streak(sleep_streak_dates, today)} days"
        )
        streak_cols[1].metric(
            "Movement streak", f"{_current_streak(movement_streak_dates, today)} days"
        )

        sleep_history, movement_history = _history_chart(today, sleep_logs, workouts, hydration_logs)
        st.subheader("Your 30-day trends")
        chart_col1, chart_col2 = st.columns(2, gap="large")
        with chart_col1:
            st.caption("Sleep and hydration")
            st.line_chart(sleep_history, height=260)
        with chart_col2:
            st.caption("Movement")
            st.bar_chart(movement_history, color="#44b39a", height=260)

        st.subheader("Suggestions for your health")
        if not logged_sleep:
            st.info("Sleep: Add a sleep entry to see how your rest compares with your weekly goal.")
        elif sleep_average < goals["sleep_hours"]:
            st.info(
                f"Sleep: Your average is {sleep_average:.1f} hours. Consider a consistent bedtime "
                f"to work toward your {goals['sleep_hours']:g}-hour goal."
            )
        else:
            st.success("Sleep: Your recent average is meeting your nightly goal. Keep tracking consistently.")

        if not weekly_workouts:
            st.info("Movement: Log a session when you are active to build a routine and track progress.")
        elif len(weekly_workouts) < goals["workouts"] or weekly_minutes < goals["active_minutes"]:
            st.info(
                f"Movement: You have logged {len(weekly_workouts)} of {goals['workouts']} sessions "
                f"and {weekly_minutes} of {goals['active_minutes']} active minutes this week."
            )
        else:
            st.success("Movement: You have met your weekly activity goals.")

        if not logged_water:
            st.info("Hydration: Add a daily water total to compare it with your personal reminder.")
        elif water_average < goals["hydration_ml"]:
            st.info(
                f"Hydration: Your daily average is {water_average:.0f} ml. Keep water nearby and "
                f"check in against your {goals['hydration_ml']:,} ml reminder."
            )
        else:
            st.success("Hydration: Your recent average is meeting your daily reminder.")

        st.info(
            f"Goals: Your targets are {goals['sleep_nights']} sleep-goal nights, "
            f"{goals['workouts']} movement sessions, and {goals['hydration_days']} hydration days each week. "
            "Adjust them in Goals & challenges if they no longer fit your routine."
        )

    if selected_section == "Sleep":
        st.subheader("Sleep tracker")
        st.caption(f"Personal sleep challenge: {goals['sleep_hours']:g}+ hours on {goals['sleep_nights']} nights each week.")
        entry_date = st.date_input(
            "Date slept",
            value=today,
            max_value=today,
            key=f"sleep_entry_date_{username}",
        )
        entry_key = _date_key(entry_date)
        existing_sleep = sleep_logs.get(entry_key)
        default_hours = existing_sleep["hours"] if existing_sleep else 7.5
        hours = st.number_input(
            "Hours slept",
            min_value=0.0,
            max_value=24.0,
            value=float(default_hours),
            step=0.25,
            key=f"sleep_hours_{username}_{entry_key}",
        )
        save_col, delete_col = st.columns(2)
        with save_col:
            if st.button(
                "Save sleep entry",
                type="primary",
                key=f"save_sleep_{username}_{entry_key}",
            ):
                store.save_sleep_log(username, entry_key, hours, "")
                _flash_and_rerun("Sleep entry saved.")
        with delete_col:
            if st.button(
                "Delete this sleep entry",
                key=f"delete_sleep_{username}_{entry_key}",
                disabled=existing_sleep is None,
            ):
                store.delete_sleep_log(username, entry_key)
                _flash_and_rerun("Sleep entry deleted.")

        st.subheader("Sleep history")
        recent_sleep = [
            {"Date": log_date, "Hours": entry["hours"]}
            for log_date, entry in sorted(sleep_logs.items(), reverse=True)
        ]
        if recent_sleep:
            st.dataframe(pd.DataFrame(recent_sleep), hide_index=True, use_container_width=True)
        else:
            st.info("Your sleep history will appear here after your first entry.")

    if selected_section == "Movement":
        routine_col, log_col = st.columns([1, 1], gap="large")
        with routine_col:
            st.subheader("Your weekly routine")
            routine_activity = st.selectbox(
                "Activity",
                ACTIVITIES,
                index=ACTIVITIES.index(routine["activity"]) if routine["activity"] in ACTIVITIES else 0,
                key=f"routine_activity_{username}",
            )
            routine_days = st.multiselect(
                "Choose your days",
                WEEKDAYS,
                default=[day for day in routine["days"] if day in WEEKDAYS],
                key=f"routine_days_{username}",
            )
            routine_minutes = st.number_input(
                "Minutes per session",
                min_value=5,
                max_value=180,
                value=int(routine["minutes"]),
                step=5,
                key=f"routine_minutes_{username}",
            )
            if st.button("Save my routine", type="primary", key=f"save_routine_{username}"):
                if not routine_days:
                    st.warning("Choose at least one day for your routine.")
                else:
                    updated_routine = {
                        "activity": routine_activity,
                        "days": routine_days,
                        "minutes": routine_minutes,
                    }
                    store.save_profile_settings(username, updated_routine, goals)
                    _flash_and_rerun("Your routine has been saved.")
            if routine["days"]:
                st.info(
                    f"**{routine['activity']}** · {routine['minutes']} minutes · "
                    f"{', '.join(routine['days'])}"
                )
                if WEEKDAYS[today.weekday()] in routine["days"]:
                    st.caption("Today is a planned movement day.")

        with log_col:
            st.subheader("Log a workout")
            st.caption("Choose “＋ Add a workout”, enter the date, activity, and minutes, then save.")
            workout_options = ["new"] + [workout["workout_id"] for workout in workouts]
            workout_map = {workout["workout_id"]: workout for workout in workouts}
            workout_selection_key = f"selected_workout_{username}"
            if st.session_state.get(workout_selection_key) not in workout_options:
                st.session_state[workout_selection_key] = "new"
            selected_id = st.selectbox(
                "Choose an existing session to edit, or add a new one",
                workout_options,
                index=0,
                format_func=lambda value: (
                    "＋ Add a workout"
                    if value == "new"
                    else f"{workout_map[value]['log_date']} · {workout_map[value]['activity']} · "
                    f"{workout_map[value]['minutes']} min"
                ),
                key=workout_selection_key,
            )
            selected_workout = workout_map.get(selected_id)
            workout_widget_id = selected_id
            workout_date = st.date_input(
                "Workout date",
                value=(
                    date.fromisoformat(selected_workout["log_date"])
                    if selected_workout
                    else today
                ),
                max_value=today,
                key=f"workout_date_{username}_{workout_widget_id}",
            )
            selected_activity = selected_workout["activity"] if selected_workout else routine["activity"]
            workout_activity = st.selectbox(
                "Activity completed",
                ACTIVITIES,
                index=ACTIVITIES.index(selected_activity) if selected_activity in ACTIVITIES else 0,
                key=f"workout_activity_{username}_{workout_widget_id}",
            )
            workout_minutes = st.number_input(
                "Duration (minutes)",
                min_value=1,
                max_value=600,
                value=int(selected_workout["minutes"]) if selected_workout else int(routine["minutes"]),
                step=5,
                key=f"workout_minutes_{username}_{workout_widget_id}",
            )
            save_label = "Update workout" if selected_workout else "Save workout"
            if st.button(
                save_label,
                type="primary",
                key=f"save_workout_{username}_{workout_widget_id}",
            ):
                store.save_workout(
                    username,
                    _date_key(workout_date),
                    workout_activity,
                    workout_minutes,
                    workout_id=selected_id if selected_workout else None,
                )
                _flash_and_rerun("Workout saved.")
            if selected_workout and st.button(
                "Delete selected workout", key=f"delete_workout_{username}_{selected_id}"
            ):
                store.delete_workout(username, selected_id)
                _flash_and_rerun("Workout deleted.")

        st.subheader("Workout history")
        if workouts:
            workout_history = [
                {
                    "Date": workout["log_date"],
                    "Activity": workout["activity"],
                    "Minutes": workout["minutes"],
                }
                for workout in workouts
            ]
            st.dataframe(pd.DataFrame(workout_history), hide_index=True, use_container_width=True)
        else:
            st.info("Log a workout to start building your history.")

    if selected_section == "Hydration":
        st.subheader("Hydration tracker")
        st.caption(f"Your personal daily water goal is {goals['hydration_ml']:,} ml.")
        water_date = st.date_input(
            "Hydration date",
            value=today,
            max_value=today,
            key=f"hydration_entry_date_{username}",
        )
        water_key = _date_key(water_date)
        current_water = hydration_logs.get(water_key, 0)
        water_total = st.number_input(
            "Total water for this day (ml)",
            min_value=0,
            max_value=10000,
            value=int(current_water),
            step=250,
            key=f"hydration_total_{username}_{water_key}",
        )
        water_progress = min(water_total / goals["hydration_ml"], 1.0)
        st.progress(water_progress)
        st.caption(f"**{water_total:,} / {goals['hydration_ml']:,} ml** · {water_total / 250:.1f} glasses of 250 ml")
        water_save_col, water_clear_col = st.columns(2)
        with water_save_col:
            if st.button(
                "Save water total",
                type="primary",
                key=f"save_water_{username}_{water_key}",
            ):
                store.save_hydration_log(username, water_key, water_total)
                _flash_and_rerun("Hydration entry saved.")
        with water_clear_col:
            if st.button(
                "Delete this day's entry",
                key=f"delete_water_{username}_{water_key}",
                disabled=water_key not in hydration_logs,
            ):
                store.delete_hydration_log(username, water_key)
                _flash_and_rerun("Hydration entry deleted.")

        st.subheader("Hydration history")
        recent_water = [
            {"Date": log_date, "Water (ml)": amount}
            for log_date, amount in sorted(hydration_logs.items(), reverse=True)
        ]
        if recent_water:
            st.dataframe(pd.DataFrame(recent_water), hide_index=True, use_container_width=True)
        else:
            st.info("Your hydration history will appear here after your first entry.")
        st.caption("Hydration needs vary with the person and conditions; use your goal as a reminder, not medical advice.")

    if selected_section == "Goals & challenges":
        st.subheader("Your personal goals")
        st.caption("Set goals that feel realistic for you. You can update them any time.")
        with st.form(f"wellness_goals_form_{username}"):
            goal_col1, goal_col2 = st.columns(2)
            with goal_col1:
                sleep_goal_hours = st.number_input(
                    "Sleep goal per night (hours)",
                    min_value=4.0,
                    max_value=12.0,
                    value=float(goals["sleep_hours"]),
                    step=0.5,
                    key=f"goals_sleep_hours_{username}",
                )
                sleep_goal_nights = st.number_input(
                    "Sleep goal nights per week",
                    min_value=1,
                    max_value=7,
                    value=int(goals["sleep_nights"]),
                    step=1,
                    key=f"goals_sleep_nights_{username}",
                )
                workout_goal = st.number_input(
                    "Workout sessions per week",
                    min_value=1,
                    max_value=21,
                    value=int(goals["workouts"]),
                    step=1,
                    key=f"goals_workouts_{username}",
                )
            with goal_col2:
                active_minutes_goal = st.number_input(
                    "Active minutes per week",
                    min_value=1,
                    max_value=3000,
                    value=int(goals["active_minutes"]),
                    step=15,
                    key=f"goals_active_minutes_{username}",
                )
                hydration_goal = st.number_input(
                    "Daily hydration reminder (ml)",
                    min_value=250,
                    max_value=8000,
                    value=int(goals["hydration_ml"]),
                    step=250,
                    key=f"goals_hydration_ml_{username}",
                )
                hydration_days_goal = st.number_input(
                    "Hydration goal days per week",
                    min_value=1,
                    max_value=7,
                    value=int(goals["hydration_days"]),
                    step=1,
                    key=f"goals_hydration_days_{username}",
                )
            save_goals = st.form_submit_button("Save my goals", type="primary")
        if save_goals:
            updated_goals = {
                "sleep_hours": sleep_goal_hours,
                "sleep_nights": sleep_goal_nights,
                "workouts": workout_goal,
                "active_minutes": active_minutes_goal,
                "hydration_ml": hydration_goal,
                "hydration_days": hydration_days_goal,
            }
            store.save_profile_settings(username, routine, updated_goals)
            _flash_and_rerun("Your personal goals have been saved.")

        st.divider()
        st.subheader("This week's challenges")
        st.caption("Challenge progress updates automatically from your saved sleep, workout, and water logs.")
        challenges = [
            ("🌙", "Sleep goal", f"Reach {goals['sleep_hours']:g}+ hours on {goals['sleep_nights']} nights", len(weekly_sleep), goals["sleep_nights"], "nights"),
            ("👟", "Movement sessions", "Complete your weekly workout target", len(weekly_workouts), goals["workouts"], "sessions"),
            ("⚡", "Active minutes", "Build movement into your week", weekly_minutes, goals["active_minutes"], "minutes"),
            (
                "💧",
                "Hydration habit",
                f"Reach {goals['hydration_ml']:,} ml on {goals['hydration_days']} days",
                len(weekly_water_days),
                goals["hydration_days"],
                "days",
            ),
        ]
        for start in range(0, len(challenges), 2):
            challenge_cols = st.columns(2, gap="large")
            for column, (icon, title, description, progress, target, unit) in zip(
                challenge_cols, challenges[start:start + 2]
            ):
                with column:
                    st.markdown(f"### {icon} {title}")
                    st.write(description)
                    st.progress(min(progress / target, 1.0))
                    st.caption(f"**{progress} / {target} {unit}**")
                    if progress >= target:
                        st.success("Challenge complete!")
                    else:
                        st.caption(f"{target - progress} to go")
    st.session_state["health_tracking_context"] = {
        "sleep_average_hours": (
            sleep_average
            if logged_sleep
            else None
        ),
        "sleep_goal_hours": goals["sleep_hours"],
        "sleep_goal_nights": goals["sleep_nights"],
        "movement_sessions": len(weekly_workouts),
        "movement_goal_sessions": goals["workouts"],
        "movement_minutes": weekly_minutes,
        "movement_goal_minutes": goals["active_minutes"],
        "routine_activity": routine["activity"],
        "routine_days": routine["days"],
        "routine_minutes": routine["minutes"],
        "hydration_average_ml": (
            sum(logged_water) / len(logged_water) if logged_water else None
        ),
        "hydration_goal_ml": goals["hydration_ml"],
        "hydration_goal_days": goals["hydration_days"],
    }
    return selected_section
