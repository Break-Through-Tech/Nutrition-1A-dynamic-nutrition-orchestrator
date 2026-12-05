# Streamlit Meal Planner App

Type what you want ("7 days, vegetarian, at least 120g protein, under 2000 calories") and the app builds a meal plan with our ReAct agent. Then it shows you the plan and the math behind it.

The AI model only picks recipes. The numbers come from the macro calculation tool, and the pass/fail checks are plain Python.

## What you see
- **A prompt box** where you describe what you want, plus three example buttons.
- **A live agent log** while it plans: each tool call shows up as it happens.
- **"How your request was read"**, a line showing the days, meals, protein minimum, calorie maximum and foods to avoid the agent understood. Check it, because a misread request is the easiest mistake to miss.
- **Three tabs:**
  - *Meal plan*: a protein-per-day chart, plus one card per day with meals, protein, calories and any failed checks.
  - *Macro math log*: every ingredient with its grams, matched USDA food, protein and calories, plus a table checking that the ingredients add up to each meal's total.
  - *Agent steps*: the full Reason, Act, Observe trace for each day.

## Before you run it
1. **Packages:**
   ```bash
   python3 -m pip install -r requirements.txt
   ```
2. **Ollama** (free, ollama.com) open and running, with a model downloaded:
   ```bash
   ollama pull qwen2.5:3b-instruct
   ```
3. **The repo layout.** The app finds the agent and data by its own location, so keep this shape:
   ```
   Nutrition-1A-dynamic-nutrition-orchestrator/
   ├── cleanedData/clean_usda_foods.csv
   └── Source_Code/
       ├── React_Agent/            (the agent + agent_data/recipes_normalized.json)
       └── Streamlit_App/          (this folder)
   ```

## Run it
```bash
cd Source_Code/Streamlit_App
python3 -m streamlit run app.py
```
It opens at http://localhost:8501. Press Ctrl+C in the terminal to stop it.

**If you don't want to use a model** Tick **Use the saved sample result** in the sidebar and press *Plan meals*. You'll see all the screens with saved data.

## Sidebar settings
- **Use the saved sample result:** skips the model.
- **Model:** the Ollama model name (must match `ollama list`).
- **Tool calls per day:** how many steps the agent gets for each day.
- **Let the model fill in details...:** an extra model call for anything the pattern matcher misses. Off by default, since small models can guess wrong.

## How it fits together
```
app.py  ─►  planner_adapter.py  ─►  ../React_Agent  (agent, tools, recipe data)  ─►  math_engine.py
```
`planner_adapter.py` is the only file that touches the agent. To use a different planner later (like the multi-agent graph), change `run_agent()` there and keep the result format the same. The app imports the agent code, so don't copy it here.

## Note
- **It's slow.** A small local model needs minutes per day. Start with a 1-day request.
- **Docker and the vector database aren't needed to plan.** The agent reads the finished `recipes_normalized.json`. The database only matters if the agent calls the `match_ingredient` tool, or when rebuilding recipes. If the database is off, that call needs the keyword fallback in `React_Agent/food_db.py`, or it errors.

