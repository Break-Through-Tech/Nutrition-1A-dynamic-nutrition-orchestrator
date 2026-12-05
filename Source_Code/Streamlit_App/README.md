# Streamlit app: meal plans with macro verification

Put this folder at `Source_Code/Streamlit_App/`. It imports the agent from `../React_Agent`, so don't copy the agent files here.

```bash
pip3 install -r requirements.txt
streamlit run app.py
```

- To plan for real, open the Ollama app first (and have the model downloaded, e.g. `ollama pull qwen2.5:3b-instruct`).
- To build or demo the screens without a model, tick **Use the saved sample result**.
- `sample_result.json` is a saved example. Its meal numbers came from the team's macro table, and its steps are illustrative. If the recipe data changes, the "Does the math add up?" table may show ❌ for it, so regenerate the sample from a real run.
- `planner_adapter.py` is the only file that touches the agent. Swap the planner or the retrieval there.