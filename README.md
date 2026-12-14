# Dynamic Nutrition Orchestrator

An AI-powered nutrition workflow that transforms recipes and ingredient quantities into structured nutritional data using USDA FoodData Central, hybrid ingredient matching, and a deterministic macro-calculation engine.

## Team Members

| Name | GitHub Handle | Contributions |
|---|---|---|
| Prisha Goyal | [@PGoyal224](https://github.com/PGoyal224) | Data exploration, preprocessing, ingredient matching, SQL database development, vector database integration, semantic matching, hybrid matching |
| Asha Thomas | [@asha828](https://github.com/asha828) | Data exploration, preprocessing, ingredient seed database development, orchestrator agent development, Streamlit application development |
| Trang Hoang | [@tokkirin](https://github.com/tokkirin) | Data exploration, preprocessing, orchestrator agent development |
| Chandana Robba | [@CSRobba](https://github.com/CSRobba) | Data exploration, macro calculator development and tuning |

## Project Highlights

- Developed a structured ingredient catalog containing canonical ingredient names, aliases, categories, and USDA FoodData Central identifiers.
- Processed and standardized USDA FoodData Central records to create a nutritional dataset for ingredient identification and macro calculations.
- Implemented a hybrid ingredient-matching approach combining keyword-based and semantic matching to identify relevant USDA food records.
- Built a PostgreSQL database with pgvector to support semantic ingredient retrieval using vector embeddings.
- Developed a deterministic nutrition-calculation engine to calculate nutritional values from ingredient quantities and USDA nutrient data.
- Integrated an AI-powered orchestration workflow to coordinate recipe processing, ingredient identification, and nutritional calculations.
- Built a Streamlit application to provide a user-facing interface for interacting with the nutrition workflow.

## Project Overview

[Final Presentation Living Document](https://docs.google.com/presentation/d/1T9P3AxQp2Mfueoi15QNWOwwq8pwHV_OU7HrWqq9pXTY/edit?usp=sharing)

The Dynamic Nutrition Orchestrator is a Break Through Tech AI Studio Challenge project focused on generating personalized meal plans based on users' dietary restrictions and macronutrient targets.

Planning meals that satisfy specific dietary needs while meeting daily protein, carbohydrate, fat, and calorie goals can be challenging and time-consuming. Our project addresses this challenge by coordinating recipe selection, ingredient identification, and nutritional calculations to create meal plans tailored to individual requirements.

The system integrates structured recipe and ingredient data with USDA FoodData Central to estimate nutritional content and evaluate meals against user-defined goals. Through a combination of keyword matching, semantic search, deterministic macro calculations, and AI-powered orchestration, the Dynamic Nutrition Orchestrator provides an integrated approach to personalized meal planning.

## Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| Database | PostgreSQL |
| Vector Database | pgvector |
| Embeddings | Sentence Transformers (all-MiniLM-L6-v2) |
| AI Orchestration | Ollama, Qwen 2.5 3B Instruct |
| Nutrition Data | USDA FoodData Central |
| Data Processing | Pandas, NumPy |
| Ingredient Matching | Keyword and semantic matching |

## System Architecture

The Dynamic Nutrition Orchestrator consists of several interconnected components that transform recipe inputs into nutritional information.

1. **Recipe and Ingredient Data:** Structured recipe information and ingredient quantities provide the inputs for the workflow.
2. **Ingredient Identification:** A hybrid matching system retrieves relevant USDA food records using keyword-based and semantic search.
3. **Nutrition Database:** PostgreSQL and pgvector store standardized food records, nutritional information, and vector embeddings.
4. **Macro Calculator:** A deterministic calculation engine converts ingredient quantities into nutritional values and aggregates them at the recipe level.
5. **Orchestrator Agent:** Coordinates the workflow between recipe processing, ingredient resolution, and nutritional calculations.
6. **Streamlit Application:** Provides an interface for interacting with the overall system.

## Data Exploration and Preprocessing

### Data Sources

**USDA FoodData Central**

The project uses [USDA FoodData Central](https://fdc.nal.usda.gov/) as its primary source of food composition and nutrient information.

The dataset incorporates food records from the following data types:

- Foundation Foods
- SR Legacy
- Survey (FNDDS)

The raw dataset includes food identifiers, descriptions, data types, food category information, publication dates, and available nutrient values.

### Data Processing

The data preparation workflow includes:

1. Retrieving food records from the USDA FoodData Central API.
2. Extracting food metadata and available nutrient information.
3. Organizing nutrient values into structured columns for downstream processing.
4. Selecting relevant nutrient fields, including energy, protein, fat, carbohydrates, fiber, sugars, sodium, potassium, calcium, and iron.
5. Standardizing food descriptions and preparing a cleaned dataset for ingredient lookup and macro calculations.
6. Loading processed food records into the PostgreSQL database for structured and semantic retrieval.

### Ingredient Catalog

The project maintains a structured ingredient seed database containing:

- Canonical ingredient names and categories.
- Alternative names and aliases for ingredient matching.
- USDA FoodData Central identifiers, where resolved.
- Recipe definitions, ingredient quantities, and preparation instructions.
- Recipe-to-ingredient relationships and meal-planning metadata.

The catalog includes ingredients such as tofu, paneer, soya chunks, oats, Greek yogurt, brown rice, green peas, and whole wheat flour, among other foods used in vegetarian meal plans.

## System Development

### Ingredient Matching

One of the primary challenges in the project was connecting natural-language recipe ingredients with standardized USDA FoodData Central food descriptions.

For example, an ingredient such as extra virgin olive oil may appear in a recipe as "olive oil," while the USDA database contains a more specific description such as "Oil, Olive, Extra Virgin."

To address differences in ingredient terminology, the project implements a hybrid ingredient-matching approach that combines keyword-based and semantic matching.

**Keyword Matching**

The keyword-matching component uses normalized ingredient names, canonical names, and aliases to identify relevant USDA food records. This approach provides direct matches when recipe terminology closely corresponds to database descriptions.

**Semantic Matching**

The semantic-matching component uses Sentence Transformers to generate vector embeddings for ingredient descriptions. These embeddings allow the system to retrieve conceptually similar food records even when their wording differs.

The project uses the all-MiniLM-L6-v2 embedding model to generate 384-dimensional vectors. These embeddings are stored in PostgreSQL using pgvector, with an HNSW index to support efficient similarity searches.

**Hybrid Matching**

Neither keyword nor semantic matching consistently produces the desired result independently. Keyword matching can miss relevant foods when ingredient wording differs, while semantic matching can return foods that are conceptually related but not necessarily the correct ingredient.

The hybrid approach combines candidate results from both methods and applies a keyword-based scoring algorithm to rank the candidates. This helps balance exact terminology with semantic similarity when identifying appropriate USDA food records.

### Nutrition Database

The project uses PostgreSQL and pgvector to store and retrieve standardized nutritional information.

The database contains approximately 13,615 food records, including:

- Food descriptions and USDA identifiers.
- Nutritional information.
- Vector embeddings for semantic similarity searches.
- Structured ingredient information supporting the matching workflow.

The vector database enables semantic retrieval, while PostgreSQL provides structured access to food records and nutritional attributes.

### Macro Calculator

The macro calculator uses ingredient quantities and corresponding USDA nutrient data to calculate nutritional values.

For a nutrient reported per 100 grams, the calculation for an ingredient is:

$$
\text{Nutrient amount}
=
\frac{\text{Ingredient quantity (g)}}{100}
\times
\text{Nutrient value per 100 g}
$$

Nutrient totals are then aggregated across the ingredients in a recipe to calculate its overall nutritional composition.

The calculator uses deterministic arithmetic rather than relying on an AI model to estimate nutritional values. This helps ensure that calculations remain consistent and reproducible when the same ingredient records and quantities are provided.

### Orchestrator Agent

The orchestrator connects the individual components into a unified workflow.

Using an AI-powered orchestration agent, the system coordinates recipe processing, ingredient identification, and nutritional calculations. It connects the ingredient-matching and macro-calculation components to process recipe inputs and generate structured nutritional outputs.

The project uses Ollama with the Qwen 2.5 3B Instruct model for local language-model orchestration.

By separating ingredient identification from deterministic nutritional calculations, the system combines the flexibility of AI-driven processing with the consistency of structured data and mathematical computation.

## Streamlit Application

The project includes a Streamlit application that serves as the user-facing interface for the Dynamic Nutrition Orchestrator.

The application brings the underlying components together, providing an accessible way to interact with the nutrition workflow without directly interacting with the database or individual backend services.

The Streamlit interface connects the application experience with the project's recipe processing, ingredient matching, orchestration, and nutritional calculation capabilities.

## Results and Project Outcomes

The completed project demonstrates an integrated approach to transforming recipe information into structured nutritional data.

Key outcomes include:

- **Structured Nutrition Dataset:** Processed USDA FoodData Central records into a standardized dataset containing food identifiers, descriptions, and relevant nutrient information.
- **Ingredient Catalog:** Developed a reusable ingredient database containing canonical names, aliases, and USDA food identifiers.
- **Hybrid Ingredient Matching:** Combined keyword-based and semantic retrieval to improve the identification of relevant food records.
- **Vector Database Integration:** Implemented PostgreSQL with pgvector to support efficient semantic ingredient retrieval across approximately 13,615 food records.
- **Deterministic Nutrition Calculations:** Developed a macro calculator that derives nutritional values from ingredient quantities and verified food composition data.
- **AI-Powered Orchestration:** Integrated an orchestration agent to coordinate the different components of the nutrition workflow.
- **User-Facing Application:** Developed a Streamlit application that brings the system's functionality together in an accessible interface.

Together, these components establish an end-to-end workflow for connecting recipe ingredients with standardized nutritional information and supporting personalized meal planning.

## Limitations

Although the system provides an integrated nutrition workflow, several factors can affect the accuracy of its outputs:

- Not every ingredient has an exact match in USDA FoodData Central.
- Regional foods and specialized products may require alternative food records or additional nutrition sources.
- Similar food descriptions may represent different preparation methods or nutrient profiles.
- Missing nutrient values require careful handling to avoid treating unknown values as genuine zeros.
- Ingredient matching depends on the quality of aliases, food descriptions, and candidate-ranking logic.
- Nutritional calculations depend on accurate ingredient quantities, unit conversions, and appropriate food-record selection.

## References

- [USDA FoodData Central](https://fdc.nal.usda.gov/) - Food composition data and nutrition information.
- [USDA FoodData Central API Guide](https://fdc.nal.usda.gov/api-guide.html) - API documentation and data retrieval.
- [Sentence Transformers](https://www.sbert.net/) - Text embedding models for semantic similarity.
- [pgvector](https://github.com/pgvector/pgvector) - Vector similarity search extension for PostgreSQL.
- [Streamlit](https://streamlit.io/) - Framework for building the user-facing application.
- [Ollama](https://ollama.com/) - Local model execution and inference.

## Acknowledgements

We thank Break Through Tech AI, our AI Studio Challenge Advisor, and the project mentors and teaching staff for their guidance and support throughout the development of the Dynamic Nutrition Orchestrator.
