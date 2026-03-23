import csv
import io
import re
from datetime import date

import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Jordan Bot - Onboarding Specialist",
    page_icon="🏀",
)

# Title and header
st.title("🏀 Jordan Bot: The Closer")
st.subheader("Helping You Start Strong in Your Recruiting Journey")

# Style of Play
st.markdown("**Style of Play:** Dominant, confident, and precise")

# Introduction
st.markdown("""
Jordan Bot is here to walk you through the very first steps of your recruiting journey.
From creating your profile to selecting your target schools, this onboarding assistant ensures you're set up for success from Day One.

Just like MJ made his mark early in every game, Jordan Bot ensures every family starts strong.
""")

# --- Session state initialization ---
defaults = {
    "name": "",
    "graduation_year": None,
    "sport": "",
    "position": "",
    "gpa": "",
    "intended_major": "",
    "video_link": "",
    "target_schools": "",
    "summary_generated": False,
}
for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val


def reset_form():
    for key, val in defaults.items():
        st.session_state[key] = val


def is_valid_url(url: str) -> bool:
    pattern = re.compile(
        r"^(https?://)?"
        r"([\w\-]+\.)+[\w]{2,}"
        r"(/[\w\-._~:/?#\[\]@!$&'()*+,;=%]*)?"
        r"$"
    )
    return bool(pattern.match(url.strip()))


# --- Dynamic graduation years ---
current_year = date.today().year
year_options = list(range(current_year, current_year + 6))

# --- Step 1: Basic Profile Setup ---
st.header("Step 1: Basic Profile Setup")

st.session_state["name"] = st.text_input(
    "Student-Athlete Full Name *",
    value=st.session_state["name"],
    placeholder="e.g. Michael Jordan",
)
st.session_state["graduation_year"] = st.selectbox(
    "Graduation Year *",
    year_options,
    index=year_options.index(st.session_state["graduation_year"])
    if st.session_state["graduation_year"] in year_options
    else 0,
)
st.session_state["sport"] = st.text_input(
    "Primary Sport *",
    value=st.session_state["sport"],
    placeholder="e.g. Basketball",
)
st.session_state["position"] = st.text_input(
    "Primary Position *",
    value=st.session_state["position"],
    placeholder="e.g. Shooting Guard",
)
st.session_state["gpa"] = st.text_input(
    "GPA (4.0 scale)",
    value=st.session_state["gpa"],
    placeholder="e.g. 3.8",
)
st.session_state["intended_major"] = st.text_input(
    "Intended Major",
    value=st.session_state["intended_major"],
    placeholder="e.g. Business Administration",
)

# --- Step 2: Film Upload ---
st.header("Step 2: Upload Highlight Video")
st.session_state["video_link"] = st.text_input(
    "Paste Your Highlight Video Link (YouTube, Hudl, etc.)",
    value=st.session_state["video_link"],
    placeholder="https://www.youtube.com/watch?v=...",
)

# --- Step 3: Target Schools ---
st.header("Step 3: Identify Target Schools")
st.session_state["target_schools"] = st.text_area(
    "List Your Target Colleges (separate by commas) *",
    value=st.session_state["target_schools"],
    placeholder="e.g. Duke University, UNC Chapel Hill, Kansas University",
)

# --- Actions ---
col1, col2 = st.columns([1, 1])

with col1:
    generate = st.button("Generate Onboarding Summary", type="primary")

with col2:
    st.button("Clear / Reset", on_click=reset_form)

# --- Validation & Summary ---
if generate:
    errors = []
    if not st.session_state["name"].strip():
        errors.append("Student-Athlete Full Name is required.")
    if not st.session_state["sport"].strip():
        errors.append("Primary Sport is required.")
    if not st.session_state["position"].strip():
        errors.append("Primary Position is required.")
    if not st.session_state["target_schools"].strip():
        errors.append("At least one Target School is required.")

    video_link = st.session_state["video_link"].strip()
    if video_link and not is_valid_url(video_link):
        errors.append("Highlight Video Link does not appear to be a valid URL.")

    gpa_str = st.session_state["gpa"].strip()
    if gpa_str:
        try:
            gpa_val = float(gpa_str)
            if not (0.0 <= gpa_val <= 4.0):
                errors.append("GPA must be between 0.0 and 4.0.")
        except ValueError:
            errors.append("GPA must be a number (e.g. 3.8).")

    if errors:
        for err in errors:
            st.error(f"⚠️ {err}")
    else:
        schools = [s.strip() for s in st.session_state["target_schools"].split(",") if s.strip()]
        schools_md = "\n".join(f"- {s}" for s in schools)

        st.success("✅ Profile Summary Generated")
        st.markdown(f"""
**Student Name:** {st.session_state['name']}
**Graduation Year:** {st.session_state['graduation_year']}
**Sport:** {st.session_state['sport']}
**Position:** {st.session_state['position']}
{'**GPA:** ' + gpa_str + '  ' if gpa_str else ''}
{'**Intended Major:** ' + st.session_state['intended_major'].strip() + '  ' if st.session_state['intended_major'].strip() else ''}
**Highlight Video:** {'[Watch Video](' + video_link + ')' if video_link else '_Not provided_'}
**Target Schools:**
{schools_md}
        """)

        # --- CSV Export ---
        csv_buffer = io.StringIO()
        writer = csv.writer(csv_buffer)
        writer.writerow(["Field", "Value"])
        writer.writerow(["Name", st.session_state["name"]])
        writer.writerow(["Graduation Year", st.session_state["graduation_year"]])
        writer.writerow(["Sport", st.session_state["sport"]])
        writer.writerow(["Position", st.session_state["position"]])
        writer.writerow(["GPA", gpa_str])
        writer.writerow(["Intended Major", st.session_state["intended_major"].strip()])
        writer.writerow(["Highlight Video", video_link])
        writer.writerow(["Target Schools", "; ".join(schools)])

        st.download_button(
            label="⬇️ Download Profile as CSV",
            data=csv_buffer.getvalue(),
            file_name=f"{st.session_state['name'].replace(' ', '_')}_profile.csv",
            mime="text/csv",
        )

        st.balloons()
        st.info("Jordan Bot says: Great start! Now keep building your recruiting momentum.")
