"""Crop Recommender: suggests crops that suit a farm's soil and weather.

Run locally with:  streamlit run app.py
Needs crop_model.joblib and model_info.json (made by train_model.ipynb) in this folder.
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
import streamlit as st

from crop_info import crop_details

APP_DIR = Path(__file__).parent
MODEL_FILE = APP_DIR / "crop_model.joblib"
INFO_FILE = APP_DIR / "model_info.json"

# Below this confidence the app says "no clear match" instead of giving a firm answer.
# Sections 6 and 7 of train_model.ipynb show why 60% works for this model.
CONFIDENCE_THRESHOLD = 0.60

# input: (label, name used in sentences, help text, smallest allowed, largest allowed, step)
INPUTS = {
    "N": ("Nitrogen (N)", "nitrogen", "Nitrogen value from a soil test", 0.0, 300.0, 1.0),
    "P": ("Phosphorus (P)", "phosphorus", "Phosphorus value from a soil test", 0.0, 300.0, 1.0),
    "K": ("Potassium (K)", "potassium", "Potassium value from a soil test", 0.0, 300.0, 1.0),
    "ph": ("Soil pH", "soil pH", "Below 7 is acidic, 7 is neutral, above 7 is alkaline", 0.0, 14.0, 0.1),
    "temperature": ("Temperature (°C)", "temperature", "Average air temperature", -10.0, 55.0, 0.5),
    "humidity": ("Humidity (%)", "humidity", "Average relative humidity", 0.0, 100.0, 1.0),
    "rainfall": ("Rainfall (mm)", "rainfall", "Rainfall in millimetres", 0.0, 1000.0, 5.0),
}
SOIL = ["N", "P", "K", "ph"]
WEATHER = ["temperature", "humidity", "rainfall"]
NO_EXAMPLE = "Choose a crop"


@st.cache_resource
def load_model():
    model = joblib.load(MODEL_FILE)
    info = json.loads(INFO_FILE.read_text(encoding="utf-8"))
    return model, info


def short_number(value):
    return f"{round(value, 1):g}"


def join_words(words):
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def number_box(container, feature):
    label, _, help_text, low, high, step = INPUTS[feature]
    seen_low, seen_high = info["feature_ranges"][feature]
    container.number_input(
        label,
        min_value=low,
        max_value=high,
        step=step,
        format="%.1f" if step < 1 else "%.0f",
        key=feature,
        help=f"{help_text}. The training data goes from {short_number(seen_low)} to {short_number(seen_high)}.",
    )


def fill_example():
    crop = st.session_state["example"]
    if crop in info["typical_conditions"]:
        for feature, value in info["typical_conditions"][crop].items():
            st.session_state[feature] = float(value)


def stand_out_conditions(crop):
    """Inputs where this crop's typical value is among the highest or lowest of all crops."""
    typical = pd.DataFrame(info["typical_conditions"]).T  # one row per crop
    percentile = typical.rank(pct=True).loc[crop]
    traits = []
    for feature in features:
        if percentile[feature] >= 0.8:
            traits.append(f"high {INPUTS[feature][1]}")
        elif percentile[feature] <= 0.2:
            traits.append(f"low {INPUTS[feature][1]}")
    return traits


def show_crop_panel(crop, values):
    details = crop_details(crop)
    typical = info["typical_conditions"][crop]
    st.subheader(f"About {details['name']}")
    st.write(f"**Indonesian name:** {details['local_name']}  \n**Type:** {details['type']}")
    traits = stand_out_conditions(crop)
    if traits:
        st.write(f"Compared with the other crops in the data, this crop is typically grown with {join_words(traits)}.")
    table = pd.DataFrame(
        {
            "Your input": [values[f] for f in features],
            f"Typical for {details['name'].lower()}": [typical[f] for f in features],
        },
        index=[INPUTS[f][0] for f in features],
    ).round(1)
    st.table(table)


def show_results(values):
    row = pd.DataFrame([values], columns=features)
    probabilities = model.predict_proba(row)[0]
    top3 = np.argsort(probabilities)[::-1][:3]
    best_crop = str(model.classes_[top3[0]])
    best_probability = float(probabilities[top3[0]])

    outside = [
        INPUTS[f][0]
        for f in features
        if not info["feature_ranges"][f][0] <= values[f] <= info["feature_ranges"][f][1]
    ]
    if outside:
        st.warning(
            "These values are outside the range of the training data, so be extra careful with the result: "
            + join_words(outside) + "."
        )

    confident = best_probability >= CONFIDENCE_THRESHOLD
    if confident:
        st.success(f"**Best match: {crop_details(best_crop)['name']}** ({best_probability:.0%} sure)")
    else:
        st.warning(
            f"**No clear match.** The model is only {best_probability:.0%} sure about its best guess, "
            f"so these conditions don't clearly fit any of the {len(info['classes'])} crops it knows. "
            "Treat the list below as weak hints and double-check your values."
        )

    st.subheader("Top 3 suggestions")
    for i in top3:
        details = crop_details(str(model.classes_[i]))
        st.progress(float(probabilities[i]), text=f"{details['name']} ({details['local_name']}): {probabilities[i]:.0%}")

    if confident:
        show_crop_panel(best_crop, values)

st.set_page_config(page_title="Crop Recommender", page_icon="🌱", layout="centered")
st.title("🌱 Crop Recommender")
st.write("Enter your soil test results and local weather. The app suggests the crops that suit those conditions best.")

if not MODEL_FILE.exists() or not INFO_FILE.exists():
    st.error(
        "Model files are missing. Run train_model.ipynb in Google Colab, then put crop_model.joblib "
        "and model_info.json in the same folder as app.py."
    )
    st.stop()

model, info = load_model()
features = info["features"]

trained_with = info["versions"]["scikit-learn"]
if trained_with != sklearn.__version__:
    st.warning(
        f"The model was trained with scikit-learn {trained_with}, but this app is running {sklearn.__version__}. "
        "Install the versions in requirements.txt."
    )

for feature in features:
    st.session_state.setdefault(feature, float(info["feature_medians"][feature]))

st.selectbox(
    "Demo: fill in the typical conditions of a crop",
    [NO_EXAMPLE] + info["classes"],
    key="example",
    on_change=fill_example,
    format_func=lambda crop: crop if crop == NO_EXAMPLE else crop_details(crop)["name"],
)

with st.form("conditions"):
    st.subheader("Soil")
    columns = st.columns(2)
    for i, feature in enumerate(SOIL):
        number_box(columns[i % 2], feature)
    st.subheader("Weather")
    columns = st.columns(2)
    for i, feature in enumerate(WEATHER):
        number_box(columns[i % 2], feature)
    submitted = st.form_submit_button("Recommend crops", type="primary", width="stretch")

if submitted:
    show_results({feature: float(st.session_state[feature]) for feature in features})

with st.expander("How to use this app"):
    st.markdown(
        """
        1. **Try an example (optional):** Pick a crop from the **Demo** dropdown to auto-fill its typical soil and weather values.
        2. **Enter your values:** Fill in your soil test measurements (**N, P, K, Soil pH**) and local weather (**Temperature, Humidity, Rainfall**). Hover over the **?** icon next to any field to see what it means and its typical range.
        3. **Get recommendations:** Click **Recommend crops** to view the top 3 matching crops, their Indonesian names, and a table comparing your numbers to typical growing conditions.
        4. **Watch for yellow warnings:** A warning means one of your numbers is unusually high or low, or the conditions do not clearly fit a single crop—double-check your inputs before acting on the suggestion.
        """
    )
