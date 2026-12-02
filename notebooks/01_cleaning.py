# %% [markdown]
# # 01 – Data Cleaning
# **Project:** AI Usage and Impact on Students and Professionals
#
# **Question:** Does heavier daily AI use actually lead to more time saved and higher productivity, and does that differ between students and professionals?
#
# This notebook takes the raw Kaggle CSV in `data/raw/` and produces `data/clean/ai_usage_clean.csv`.
# The raw file is never modified. Every step below can be re-run top to bottom to reproduce the clean file.

# %%
import pandas as pd
import numpy as np

RAW = "../data/raw/AI_Usage_and_Impact_on_Students_and_Professionals.csv"
CLEAN = "../data/clean/ai_usage_clean.csv"

# Read everything as text first so nothing is silently converted
raw = pd.read_csv(RAW, dtype=str)
df = raw.copy()
log = []  # running cleaning log
print(df.shape)
df.head()

# %% [markdown]
# ## Step 1 – Inspect
# Look at missing values and a few columns that should be numbers but are stored as text.

# %%
print("Missing values per column:")
print(df.isna().sum())
print("\nExamples of messy values:")
for col in ["Age", "Monthly_Income", "AI_Usage_Hours_Per_Day", "Monthly_AI_Cost"]:
    odd = df[col].dropna()[~df[col].dropna().str.fullmatch(r"\d+(\.\d+)?")]
    print(f"{col}: {odd.unique()[:6].tolist()}")

# %% [markdown]
# ## Step 2 – Remove exact duplicate rows
# Some survey responses appear twice (same User_ID and identical answers). Keep the first copy.

# %%
before = len(df)
df = df.drop_duplicates()
log.append(f"Removed {before - len(df)} exact duplicate rows ({before} -> {len(df)})")
print(log[-1])
print("Remaining duplicate User_IDs:", df["User_ID"].duplicated().sum())

# %% [markdown]
# ## Step 3 – Trim whitespace in every text column

# %%
for c in df.columns:
    df[c] = df[c].str.strip()
log.append("Trimmed leading/trailing spaces in all columns")

# %% [markdown]
# ## Step 4 – Convert number columns stored as text
# Strip units and symbols (`yrs`, `hrs`, `$`, `,`) and convert to numbers.

# %%
num_cols = ["Age", "Monthly_Income", "AI_Usage_Hours_Per_Day", "Monthly_AI_Cost",
            "Productivity_Score", "Accuracy_Rating", "Satisfaction_Score",
            "Time_Saved_Hours_Per_Week", "Work_or_Study_Hours_Per_Day"]
for c in num_cols:
    cleaned = df[c].str.replace(r"[^0-9.]", "", regex=True).replace("", np.nan)
    df[c] = pd.to_numeric(cleaned, errors="coerce")
log.append("Removed units/symbols ('yrs', 'hrs', '$', ',') and converted 9 columns to numbers")
df[num_cols].describe().round(2).T

# %% [markdown]
# ## Step 5 – Standardize category labels
# The same answer is written several ways (`Male / male / M / MALE`, `ChatGPT / Chat GPT / chatgpt`, `U.K. / United Kingdom`).

# %%
gender_map = {"male": "Male", "m": "Male", "female": "Female", "f": "Female",
              "other": "Other", "non-binary": "Non-binary"}
df["Gender"] = df["Gender"].str.lower().map(gender_map)

country_map = {"u.k.": "United Kingdom", "united states of america": "United States"}
df["Country"] = df["Country"].str.lower().replace(country_map).str.title()

tool_map = {"chatgpt": "ChatGPT", "chat gpt": "ChatGPT", "google gemini": "Google Gemini",
            "gemini": "Google Gemini", "microsoft copilot": "Microsoft Copilot",
            "copilot": "Microsoft Copilot", "claude": "Claude", "perplexity ai": "Perplexity AI",
            "grammarly": "Grammarly", "meta ai": "Meta AI", "deepseek": "DeepSeek"}
df["AI_Tool"] = df["AI_Tool"].str.lower().map(tool_map)

edu_map = {"high school": "High School", "hs": "High School", "diploma": "Diploma",
           "undergraduate": "Undergraduate (in progress)", "undergrad": "Undergraduate (in progress)",
           "bachelor's": "Bachelor's", "bachelors": "Bachelor's", "ba/bsc": "Bachelor's",
           "bachelor's degree": "Bachelor's", "master's": "Master's", "masters": "Master's",
           "ma/msc": "Master's", "master's degree": "Master's", "phd": "PhD", "ph.d.": "PhD"}
df["Education_Level"] = df["Education_Level"].str.lower().map(edu_map)

for c in ["Gender", "Country", "AI_Tool", "Education_Level"]:
    print(c, df[c].value_counts(dropna=False).to_dict(), "\n")
log.append("Standardized labels: Gender (11 -> 4 values), Country (20 -> 12), AI_Tool (16 -> 9), Education_Level (16 -> 6)")

# %% [markdown]
# ## Step 6 – Handle impossible values (outliers)
# Rules (each is a value that cannot be true, not just an unusual one):
# - **Age 97** – far outside every other respondent (max otherwise 64): set to missing
# - **Monthly_Income 250,000** – 24x the next-highest value, almost certainly a typo: set to missing
# - **AI_Usage_Hours_Per_Day 23** – nearly the whole day, more than any work/study day: set to missing
# - **Work_or_Study_Hours_Per_Day 20** – implausible daily workload (next highest 12.4): set to missing
#
# These values are set to missing rather than deleting the whole row, so the rest of each response is kept.

# %%
rules = {"Age": 90, "Monthly_Income": 100000, "AI_Usage_Hours_Per_Day": 16, "Work_or_Study_Hours_Per_Day": 16}
for col, limit in rules.items():
    bad = df[col] > limit
    if bad.any():
        log.append(f"{col}: set {bad.sum()} impossible value(s) {sorted(df.loc[bad, col].unique().tolist())} to missing")
        df.loc[bad, col] = np.nan
        print(log[-1])

# %% [markdown]
# ## Step 7 – Missing values
# - **Category columns:** fill with `"Unknown"` so the row still appears in counts and dashboards.
# - **Number columns:** leave as missing (NaN). Filling scores with an average would invent answers people never gave;
#   each analysis simply skips the missing cells for that column.
# - No row is dropped for missing data; the dataset is small (288 rows) and every row has a User_Type.

# %%
cat_cols = ["Gender", "Country", "Education_Level", "Profession", "AI_Tool", "AI_Purpose",
            "Tasks_Performed", "Would_Recommend"]
for c in cat_cols:
    n = df[c].isna().sum()
    df[c] = df[c].fillna("Unknown")
log.append("Filled missing text/category values with 'Unknown'; left missing numbers blank (not imputed)")
print(df[num_cols].isna().sum())

# %% [markdown]
# ## Step 8 – New (derived) columns for analysis and the dashboard

# %%
def field(p):
    p = str(p).lower()
    groups = [
        ("Customer Support", ["customer", "support", "atendimento", "kunden"]),
        ("Content, Media & Marketing", ["content", "writer", "writing", "media", "marketing", "conteúdo", "contenu", "communications"]),
        ("Business & Admin", ["data entry", "administrative", "assistente", "project", "projekt", "business administration", "mercado"]),
        ("Data & AI", ["data", "dados", "données", "datenanaly", "machine learning", "artificial intelligence",
                       "inteligência", "statistic", "mathematic", "analytic", "analyst"]),
        ("Research & Science", ["research", "pesquisador", "biolog", "biotech", "biomed", "bioinformatic",
                                "physics", "environmental", "scientist", "psychology"]),
        ("Software & Engineering", ["software", "developer", "desenvolvedor", "développeur", "entwickl",
                                    "engineer", "engenheiro", "web", "information technology", "computer", "tech"]),
        ("Humanities", ["literature", "history", "english"]),
    ]
    for name, keys in groups:
        if any(k in p for k in keys):
            return name
    return "Unknown"

df["Field"] = df["Profession"].apply(field)

df["Usage_Level"] = pd.cut(df["AI_Usage_Hours_Per_Day"], bins=[0, 1.5, 3, 5, 24],
                           labels=["Light (<1.5h)", "Moderate (1.5-3h)", "Heavy (3-5h)", "Very heavy (5h+)"])
df["Age_Group"] = pd.cut(df["Age"], bins=[0, 19, 24, 34, 44, 120],
                         labels=["16-19", "20-24", "25-34", "35-44", "45+"])
df["Paid_User"] = np.where(df["Monthly_AI_Cost"].isna(), "Unknown",
                           np.where(df["Monthly_AI_Cost"] > 0, "Paid", "Free"))
df["Recommend_Yes"] = np.where(df["Would_Recommend"] == "Unknown", np.nan,
                               (df["Would_Recommend"] == "Yes").astype(float))
df["Hours_Saved_per_AI_Hour"] = (df["Time_Saved_Hours_Per_Week"] / (df["AI_Usage_Hours_Per_Day"] * 7)).round(2)

log.append("Added Field, Usage_Level, Age_Group, Paid_User, Recommend_Yes, Hours_Saved_per_AI_Hour")
print(df["Field"].value_counts())
print(df.groupby("Field")["Profession"].unique().apply(lambda x: list(x)[:4]).to_string())

# %% [markdown]
# ## Step 9 – Final checks and save

# %%
assert df.duplicated().sum() == 0
assert df["AI_Usage_Hours_Per_Day"].max() <= 16
assert set(df["User_Type"]) == {"Student", "Professional"}

order = ["User_ID", "User_Type", "Age", "Age_Group", "Gender", "Country", "Education_Level", "Profession", "Field",
         "Monthly_Income", "AI_Tool", "AI_Purpose", "AI_Usage_Hours_Per_Day", "Usage_Level", "Tasks_Performed",
         "Monthly_AI_Cost", "Paid_User", "Productivity_Score", "Accuracy_Rating", "Satisfaction_Score",
         "Time_Saved_Hours_Per_Week", "Hours_Saved_per_AI_Hour", "Work_or_Study_Hours_Per_Day",
         "Would_Recommend", "Recommend_Yes"]
df = df[order]
df.to_csv(CLEAN, index=False)
print(f"Saved {CLEAN}: {df.shape[0]} rows x {df.shape[1]} columns\n")
print("CLEANING LOG")
for i, step in enumerate(log, 1):
    print(f"{i}. {step}")
