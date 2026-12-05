"""Bridge between the Streamlit app and the agent code in ../React_Agent.
The app only talks to this file. To swap in the multi-agent graph or the semantic
search later, change run_agent() here and keep the result format the same."""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SRC = HERE.parent                                   # Source_Code/
AGENT_DIR = SRC / "React_Agent"
sys.path.insert(0, str(AGENT_DIR))                  # reuse the agent code, don't copy it

from agent_tools import MEAL_TYPES, RecipeBank      # noqa: E402
from food_db import FoodDB                          # noqa: E402
from meal_agent import MealPlanningAgent, OllamaClient   # noqa: E402

FOODS_CSV = SRC.parent / "cleanedData" / "clean_usda_foods.csv"
SAMPLE_PATH = HERE / "sample_result.json"


def load_bank():
    db = FoodDB.from_paths(FOODS_CSV, AGENT_DIR / "agent_data" / "nutrient_overrides.json")
    return RecipeBank.from_file(AGENT_DIR / "agent_data" / "recipes_normalized.json", db)


def load_descriptions():
    df = pd.read_csv(FOODS_CSV, usecols=["fdc_id", "description"])
    return dict(zip(df["fdc_id"].astype(int), df["description"]))


def build_request(days, protein, kcal, meals, excluded_text):
    text = (f"Plan {days} days of vegetarian meals ({', '.join(meals)}) with at least "
            f"{protein}g of protein per day and under {kcal} calories.")
    ex = [x.strip() for x in excluded_text.split(",") if x.strip()]
    return text + (f" No {' or '.join(ex)}." if ex else "")


def ollama_status(model):
    try:
        import ollama
        resp = ollama.list()
        items = resp["models"] if isinstance(resp, dict) else resp.models
        names = [(i.get("model") or i.get("name")) if isinstance(i, dict) else i.model for i in items]
    except Exception:
        return False, "Can’t reach Ollama. Open the Ollama app and try again."
    if model not in names:
        return False, f"Model {model} isn’t downloaded. Run: ollama pull {model}"
    return True, ""


# ---- live agent: reports every Thought/Action/Observation as it happens ----
class _TraceTee:
    def __init__(self, real, callback):
        self.real, self.callback = real, callback

    def append(self, step):
        self.real.append(step)
        if self.callback:
            self.callback(step)


class LiveAgent(MealPlanningAgent):
    def __init__(self, *args, on_step=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.on_step = on_step

    def _run_day(self, state, day, trace, repair=False):
        return super()._run_day(state, day, _TraceTee(trace, self.on_step), repair)


def run_agent(request, bank, model="qwen2.5:3b-instruct", max_steps=20, on_step=None, llm_parse=False):
    agent = LiveAgent(OllamaClient(model), bank, max_steps=max_steps, llm_parse=llm_parse, on_step=on_step)
    return agent.plan(request)


def describe_step(s):
    if not s.get("action"):
        return f"**Day {s['day']}**: model replied without a tool call"
    a, o = s["action"], s.get("observation") or {}
    args = ", ".join(f"{k}={v!r}" for k, v in (a.get("args") or {}).items())
    if o.get("error"):
        out = "✗ " + o["error"]
    elif a["tool"] == "check_plan":
        out = "✓ all constraints met" if o.get("ok") else "✗ " + "; ".join(o.get("violations", []))
    elif a["tool"] == "set_meal":
        out = ("✓ set " + (o.get("meal") or {}).get("name", "")) if o.get("ok") else "✗ " + str(o.get("error"))
    elif a["tool"] == "get_recipe_macros":
        out = f"{o.get('name')}: {o.get('protein_g')} g protein, {o.get('calories_kcal')} kcal"
    elif a["tool"] == "search_recipes":
        out = f"{o.get('count')} candidates"
    else:
        out = str(o)[:160]
    thought = f"_{s['thought']}_  \n" if s.get("thought") else ""
    return f"**Day {s['day']}** · {thought}`{a['tool']}({args})` → {out}"


# ---- macro math log: every ingredient's grams and nutrients, straight from the macro tool ----
def _scaled(v, scale):
    return None if v is None else round(v * scale, 2)


def _source(line, desc):
    if line["status"] == "negligible_excluded":
        return "skipped (negligible)"
    if line["status"] == "unresolved":
        return "unresolved: " + str(line.get("reason"))
    if line.get("source") == "nutrient_override":
        return f"label values ({line['ingredient_id']})"
    fid = line.get("fdc_id")
    return f"{fid} · {desc.get(int(fid), '?')}" if fid else "?"


def macro_log(bank, descriptions, result):
    rows = []
    for d in result["days"]:
        for slot, m in d["meals"].items():
            recipe, calc = bank.recipes[m["recipe_id"]], bank.result(m["recipe_id"])
            scale = m["servings"] / recipe.get("servings", 1)      # batch recipes -> servings eaten
            for line, item in zip(recipe["ingredients"], calc["ingredients"]):
                n, g = item.get("nutrients") or {}, item.get("amount_g")
                rows.append({"Day": d["day"], "Meal": slot, "Recipe": m["name"], "Ingredient": line["name"],
                             "Grams": None if g is None else round(g * scale, 1),
                             "USDA food / source": _source(line, descriptions),
                             "Protein (g)": _scaled(n.get("protein_g"), scale),
                             "Calories": _scaled(n.get("calories_kcal"), scale),
                             "Status": item.get("status")})
    return pd.DataFrame(rows)


def meal_checks(log, result):
    """Do the ingredient rows add up to the meal totals the plan reports?"""
    rows = []
    for d in result["days"]:
        for slot, m in d["meals"].items():
            part = log[(log["Day"] == d["day"]) & (log["Meal"] == slot)]
            p, k = part["Protein (g)"].sum(), part["Calories"].sum()
            ok = abs(p - m["protein_g"]) <= 0.3 and abs(k - m["calories_kcal"]) <= 0.6   # reported values are rounded
            rows.append({"Day": d["day"], "Meal": slot, "Recipe": m["name"],
                         "Protein (ingredients)": round(p, 1), "Protein (reported)": m["protein_g"],
                         "Calories (ingredients)": round(k, 1), "Calories (reported)": m["calories_kcal"],
                         "Match": "✅" if ok else "❌"})
    return pd.DataFrame(rows)