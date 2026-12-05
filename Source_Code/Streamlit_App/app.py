"""Streamlit app: meal plans with live macro-math verification.
Run from this folder, with the Ollama app open:   streamlit run app.py"""
import json

import pandas as pd
import streamlit as st

import planner_adapter as pa

st.set_page_config(page_title="Meal planner", layout="wide")
st.title("Meal planner with macro verification")
st.caption("The AI model only chooses recipes. Every number comes from the macro calculation tool, and every check is plain Python.")


@st.cache_resource
def get_bank():
    return pa.load_bank()


@st.cache_resource
def get_descriptions():
    return pa.load_descriptions()


try:
    bank, descriptions = get_bank(), get_descriptions()
except Exception as e:
    st.error(f"Couldn’t load the recipe data: {e}")
    st.stop()

EXAMPLES = [
    "Plan 1 day of vegetarian meals with at least 140g of protein and under 2000 calories.",
    "Plan 7 days of vegetarian meals with at least 120g of protein per day and under 2000 calories.",
    "Plan 3 days, breakfast lunch and dinner only, no tofu, at least 100g of protein.",
]
st.session_state.setdefault("request_text", EXAMPLES[0])


def use_example(text):
    st.session_state["request_text"] = text


with st.sidebar:
    st.header("Run settings")
    use_sample = st.checkbox("Use the saved sample result (no model needed)")
    model = st.text_input("Model", "qwen2.5:3b-instruct")
    max_steps = st.number_input("Tool calls per day", 5, 40, 20)
    llm_parse = st.checkbox("Let the model fill in details the pattern matcher misses", value=False)

st.text_area("What do you want to eat?", key="request_text", height=100,
             placeholder="Describe your requirements in your own words…")
cols = st.columns(len(EXAMPLES))
for i, ex in enumerate(EXAMPLES):
    cols[i].button(f"Example {i + 1}", on_click=use_example, args=(ex,), key=f"ex{i}")
go = st.button("Plan meals", type="primary")

if go:
    if use_sample:
        st.session_state["result"] = json.loads(pa.SAMPLE_PATH.read_text())
    else:
        request = st.session_state["request_text"].strip()
        ok, msg = pa.ollama_status(model)
        if not request:
            st.error("Type your requirements first.")
        elif not ok:
            st.error(msg)
        else:
            st.subheader("Live agent log")
            log_box = st.container()
            with st.spinner("The agent is planning. A small local model can take a few minutes per day."):
                st.session_state["result"] = pa.run_agent(
                    request, bank, model, int(max_steps), on_step=lambda s: log_box.markdown(pa.describe_step(s)),
                    llm_parse=llm_parse)

result = st.session_state.get("result")
if not result:
    st.info("Set your requirements and press Plan meals.")
    st.stop()

w = result["weekly"]
c1, c2, c3 = st.columns(3)
c1.metric("All constraints met", "Yes" if result["constraints_met"] else "No")
c2.metric("Average protein per day", f"{w['avg_protein_g_per_day']} g")
c3.metric("Average calories per day", f"{w['avg_calories_per_day']} kcal")
c = result["constraints"]
st.caption(f"How your request was read: {c['days']} day(s) · meals: {', '.join(c['meal_types'])} · "
           f"protein ≥ {c['protein_g_min_per_day']} g · calories ≤ {c['calories_max_per_day']} kcal · "
           f"avoid: {', '.join(c['excluded_ingredients']) or 'nothing'}")
for note in dict.fromkeys(result["warnings"]):
    st.warning(note)

plan_tab, math_tab, steps_tab = st.tabs(["Meal plan", "Macro math log", "Agent steps"])

with plan_tab:
    st.bar_chart(pd.DataFrame({"Day": [f"Day {x['day']}" for x in result["days"]],
                               "Protein (g)": [x["totals"]["protein_g"] for x in result["days"]]}).set_index("Day"))
    for x in result["days"]:
        t = x["totals"]
        label = f"Day {x['day']}: {t['protein_g']} g protein, {t['calories_kcal']} kcal  " + ("✅" if x["constraints_met"] else "❌")
        with st.expander(label, expanded=x["day"] == 1):
            st.dataframe(pd.DataFrame([{"Meal": s, "Recipe": m["name"], "Servings": m["servings"],
                                        "Protein (g)": m["protein_g"], "Calories": m["calories_kcal"]}
                                       for s, m in x["meals"].items()]), hide_index=True)
            for v in x["violations"]:
                st.error(v)

with math_tab:
    st.caption("Each ingredient’s grams and nutrients as calculated by the macro tool, plus a check that the ingredients add up to each meal’s total.")
    log = pa.macro_log(bank, descriptions, result)
    if log.empty:
        st.info("No meals to show.")
    else:
        day = st.selectbox("Day", sorted(log["Day"].unique()))
        st.dataframe(log[log["Day"] == day].drop(columns="Day"), hide_index=True)
        st.subheader("Does the math add up?")
        st.dataframe(pa.meal_checks(log, result), hide_index=True)

with steps_tab:
    trace = result.get("trace", [])
    for d in sorted({s["day"] for s in trace}):
        with st.expander(f"Day {d}", expanded=d == 1):
            for s in trace:
                if s["day"] == d:
                    st.markdown(pa.describe_step(s))