# %% [markdown]
# # 02 – Analysis
# **Question:** Does heavier daily AI use actually lead to more time saved and higher productivity, and does that differ between students and professionals?
#
# Input: `data/clean/ai_usage_clean.csv` (made by `01_cleaning.ipynb`). Charts are saved to `visuals/`.
#
# Sections: (1) summary statistics, (2) insights through plots, (3) statistical tests, (4) simple prediction model, (5) KPIs and findings.

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

df = pd.read_csv("../data/clean/ai_usage_clean.csv")
VIS = "../visuals/"

# Chart style: thin marks, light grid, consistent colors (Student = blue, Professional = orange)
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e7e7e7"
COLORS = {"Student": BLUE, "Professional": ORANGE}
plt.rcParams.update({"font.size": 11, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "axes.axisbelow": True, "axes.titleweight": "bold", "axes.titlecolor": INK,
                     "axes.titlesize": 13, "axes.titlelocation": "left"})
LEVELS = ["Light (<1.5h)", "Moderate (1.5-3h)", "Heavy (3-5h)", "Very heavy (5h+)"]
print(df.shape)

# %% [markdown]
# ## 1. Statistical summaries

# %%
key = ["AI_Usage_Hours_Per_Day", "Time_Saved_Hours_Per_Week", "Productivity_Score",
       "Satisfaction_Score", "Accuracy_Rating", "Monthly_AI_Cost", "Hours_Saved_per_AI_Hour"]
df[key].describe().round(2).T

# %%
print("Respondents by type:\n", df["User_Type"].value_counts().to_string(), "\n")
summary_by_type = df.groupby("User_Type")[key + ["Recommend_Yes"]].mean().round(2).T
summary_by_type

# %%
print("Most-used AI tools (% of respondents):")
(df["AI_Tool"].value_counts(normalize=True) * 100).round(1)

# %% [markdown]
# ## 2. Insights through plots
# ### 2a. Time saved rises steadily with daily AI use

# %%
lvl = (df.dropna(subset=["Usage_Level"])
         .groupby(["Usage_Level", "User_Type"], observed=True)["Time_Saved_Hours_Per_Week"]
         .mean().unstack().reindex(LEVELS))
fig, ax = plt.subplots(figsize=(8, 4.5))
x = np.arange(len(LEVELS)); w = 0.36
for i, t in enumerate(["Student", "Professional"]):
    bars = ax.bar(x + (i - 0.5) * (w + 0.02), lvl[t], width=w, color=COLORS[t], label=t)
    ax.bar_label(bars, fmt="%.1f", padding=3, color=INK2, fontsize=9)
ax.set_xticks(x, LEVELS)
ax.set_ylabel("Avg hours saved per week")
ax.set_title("Heavier AI users save more time each week")
ax.legend(frameon=False, loc="upper left")
ax.grid(axis="x", visible=False)
fig.savefig(VIS + "01_time_saved_by_usage_level.png", dpi=150, bbox_inches="tight")
lvl.round(2)

# %% [markdown]
# ### 2b. Daily AI hours vs. productivity score (each dot is one person)

# %%
fig, ax = plt.subplots(figsize=(8, 4.5))
for t in ["Student", "Professional"]:
    d = df[df["User_Type"] == t]
    ax.scatter(d["AI_Usage_Hours_Per_Day"], d["Productivity_Score"], s=28, alpha=0.7,
               color=COLORS[t], edgecolor="white", linewidth=0.8, label=t)
d = df.dropna(subset=["AI_Usage_Hours_Per_Day", "Productivity_Score"])
m, b = np.polyfit(d["AI_Usage_Hours_Per_Day"], d["Productivity_Score"], 1)
xs = np.linspace(0.5, 10, 50)
ax.plot(xs, m * xs + b, color=INK, linewidth=2, label="Trend (all)")
ax.set_xlabel("AI use (hours per day)"); ax.set_ylabel("Productivity score (1-10)")
ax.set_title("More AI hours, higher self-rated productivity")
ax.legend(frameon=False, loc="lower right")
fig.savefig(VIS + "02_usage_vs_productivity.png", dpi=150, bbox_inches="tight")
print(f"Trend line: productivity = {b:.2f} + {m:.2f} x AI hours per day")

# %% [markdown]
# ### 2c. But each extra hour is worth a little less (diminishing returns)
# `Hours_Saved_per_AI_Hour` = weekly hours saved ÷ weekly hours spent using AI.

# %%
eff = df.groupby("Usage_Level", observed=True)["Hours_Saved_per_AI_Hour"].median().reindex(LEVELS)
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(LEVELS, eff, color=BLUE, width=0.55)
ax.bar_label(bars, fmt="%.2f", padding=3, color=INK2, fontsize=10)
ax.set_ylabel("Hours saved per hour of AI use")
ax.set_ylim(0, eff.max() * 1.18)
ax.set_title("Return per AI hour shrinks for the heaviest users")
ax.grid(axis="x", visible=False)
fig.savefig(VIS + "03_efficiency_by_usage_level.png", dpi=150, bbox_inches="tight")
eff.round(2)

# %% [markdown]
# ### 2d. Paying for AI and choice of tool make little difference

# %%
tool = (df[df["AI_Tool"] != "Unknown"].groupby("AI_Tool")
          .agg(n=("User_ID", "count"), satisfaction=("Satisfaction_Score", "mean"),
               recommend_pct=("Recommend_Yes", "mean"))
          .sort_values("satisfaction"))
tool["recommend_pct"] = (tool["recommend_pct"] * 100).round(0)
fig, ax = plt.subplots(figsize=(8, 4.5))
bars = ax.barh(tool.index, tool["satisfaction"], color=BLUE, height=0.55)
ax.bar_label(bars, labels=[f"{v:.1f}  (n={n})" for v, n in zip(tool["satisfaction"], tool["n"])],
             padding=4, color=INK2, fontsize=9)
ax.set_xlim(0, 10); ax.set_xlabel("Avg satisfaction (1-10)")
ax.set_title("Satisfaction is similar across AI tools")
ax.grid(axis="y", visible=False)
fig.savefig(VIS + "04_satisfaction_by_tool.png", dpi=150, bbox_inches="tight")
tool.round(2)

# %%
paid = df[df["Paid_User"] != "Unknown"].groupby("Paid_User")[
    ["Time_Saved_Hours_Per_Week", "Productivity_Score", "Satisfaction_Score"]].mean().round(2)
paid["n"] = df[df["Paid_User"] != "Unknown"]["Paid_User"].value_counts()
paid

# %% [markdown]
# ### 2e. Heavier users are far more likely to recommend AI

# %%
rec = (df.dropna(subset=["Usage_Level", "Recommend_Yes"])
         .groupby("Usage_Level", observed=True)["Recommend_Yes"].mean().reindex(LEVELS) * 100)
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(LEVELS, rec, color=BLUE, width=0.55)
ax.bar_label(bars, fmt="%.0f%%", padding=3, color=INK2, fontsize=10)
ax.set_ylim(0, 100); ax.set_ylabel("% who would recommend AI")
ax.set_title("Recommendation rate climbs with usage")
ax.grid(axis="x", visible=False)
fig.savefig(VIS + "05_recommend_by_usage_level.png", dpi=150, bbox_inches="tight")
rec.round(1)

# %% [markdown]
# ### 2f. What drives recommendations? Correlation heatmap (Spearman)

# %%
cols = ["AI_Usage_Hours_Per_Day", "Time_Saved_Hours_Per_Week", "Productivity_Score",
        "Satisfaction_Score", "Accuracy_Rating", "Monthly_AI_Cost", "Recommend_Yes"]
short = ["AI hours", "Time saved", "Productivity", "Satisfaction", "Accuracy", "AI cost", "Recommends"]
corr = df[cols].corr(method="spearman")
fig, ax = plt.subplots(figsize=(7.5, 6))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(short)), short, rotation=45, ha="right"); ax.set_yticks(range(len(short)), short)
ax.grid(False)
for i in range(len(cols)):
    for j in range(len(cols)):
        v = corr.iloc[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9,
                color="white" if abs(v) > 0.6 else INK)
fig.colorbar(im, ax=ax, shrink=0.8, label="Spearman correlation")
ax.set_title("AI hours track time saved and productivity closely")
fig.savefig(VIS + "06_correlation_heatmap.png", dpi=150, bbox_inches="tight")
corr.round(2)

# %% [markdown]
# ## 3. Statistical tests
# Significance level α = 0.05. Spearman/Mann-Whitney/Kruskal-Wallis are used because scores are ratings and hours are skewed (not normal).

# %%
results = []
def add(name, test, stat, p, meaning):
    results.append({"Question": name, "Test": test, "Statistic": round(stat, 3),
                    "p-value": f"{p:.2g}", "Significant?": "Yes" if p < 0.05 else "No", "Plain English": meaning})

d = df.dropna(subset=["AI_Usage_Hours_Per_Day", "Time_Saved_Hours_Per_Week"])
r, p = stats.spearmanr(d["AI_Usage_Hours_Per_Day"], d["Time_Saved_Hours_Per_Week"])
add("Do AI hours relate to time saved?", "Spearman correlation", r, p, "Strong positive link: more use, more time saved")

d = df.dropna(subset=["AI_Usage_Hours_Per_Day", "Productivity_Score"])
r, p = stats.spearmanr(d["AI_Usage_Hours_Per_Day"], d["Productivity_Score"])
add("Do AI hours relate to productivity?", "Spearman correlation", r, p, "Strong positive link: more use, higher productivity")

s = df.loc[df.User_Type == "Student", "Time_Saved_Hours_Per_Week"].dropna()
pr = df.loc[df.User_Type == "Professional", "Time_Saved_Hours_Per_Week"].dropna()
u, p = stats.mannwhitneyu(s, pr)
add("Do students save more time than professionals?", "Mann-Whitney U", u, p, "No real difference between the groups")

s = df.loc[df.User_Type == "Student", "Productivity_Score"].dropna()
pr = df.loc[df.User_Type == "Professional", "Productivity_Score"].dropna()
u, p = stats.mannwhitneyu(s, pr)
add("Is productivity different for students vs professionals?", "Mann-Whitney U", u, p, "No real difference between the groups")

f = df.loc[df.Paid_User == "Free", "Time_Saved_Hours_Per_Week"].dropna()
pd_ = df.loc[df.Paid_User == "Paid", "Time_Saved_Hours_Per_Week"].dropna()
u, p = stats.mannwhitneyu(f, pd_)
add("Do paid users save more time than free users?", "Mann-Whitney U", u, p, "No: paying does not mean more time saved")

groups = [g["Satisfaction_Score"].dropna() for t, g in df[df.AI_Tool != "Unknown"].groupby("AI_Tool")]
h, p = stats.kruskal(*groups)
add("Does satisfaction differ by AI tool?", "Kruskal-Wallis", h, p, "No: tool choice barely changes satisfaction")

ct = pd.crosstab(df.loc[df.Would_Recommend != "Unknown", "User_Type"],
                 df.loc[df.Would_Recommend != "Unknown", "Would_Recommend"])
chi2, p, dof, _ = stats.chi2_contingency(ct)
add("Does recommending depend on user type?", "Chi-square", chi2, p, "No: students and professionals recommend at similar rates")

ct2 = pd.crosstab(df.loc[(df.Would_Recommend != "Unknown") & df.Usage_Level.notna(), "Usage_Level"],
                  df.loc[(df.Would_Recommend != "Unknown") & df.Usage_Level.notna(), "Would_Recommend"])
chi2, p, dof, _ = stats.chi2_contingency(ct2)
add("Does recommending depend on usage level?", "Chi-square", chi2, p, "Yes: heavier users are much more likely to recommend")

tests = pd.DataFrame(results)
tests.to_csv("../data/clean/statistical_tests.csv", index=False)
pd.set_option("display.max_colwidth", 70); pd.set_option("display.width", 250)
tests

# %% [markdown]
# ## 4. Simple prediction model
# This dataset has no dates, so there is no time series to forecast. Instead, a **linear regression** predicts
# weekly time saved from daily AI hours and user type. The model is trained on 80% of rows and tested on the other 20%.

# %%
m = df.dropna(subset=["AI_Usage_Hours_Per_Day", "Time_Saved_Hours_Per_Week"]).copy()
m["Is_Student"] = (m["User_Type"] == "Student").astype(int)
X, y = m[["AI_Usage_Hours_Per_Day", "Is_Student"]], m["Time_Saved_Hours_Per_Week"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
model = LinearRegression().fit(X_tr, y_tr)
pred = model.predict(X_te)
print(f"Time saved/week = {model.intercept_:.2f} + {model.coef_[0]:.2f} x AI hours/day + {model.coef_[1]:.2f} x (is student)")
print(f"Test R^2 = {r2_score(y_te, pred):.2f}  (share of variation in time saved explained)")
print(f"Test MAE = {mean_absolute_error(y_te, pred):.2f} hours/week (typical prediction error)\n")

scenarios = pd.DataFrame({"AI_Usage_Hours_Per_Day": [1, 2, 4, 6, 8] * 2,
                          "Is_Student": [1] * 5 + [0] * 5})
scenarios["Predicted_Hours_Saved_Per_Week"] = model.predict(scenarios).round(1)
scenarios["User_Type"] = np.where(scenarios.Is_Student == 1, "Student", "Professional")
scenarios.pivot(index="AI_Usage_Hours_Per_Day", columns="User_Type", values="Predicted_Hours_Saved_Per_Week")

# %%
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.scatter(y_te, pred, s=30, color=BLUE, alpha=0.75, edgecolor="white", linewidth=0.8)
lim = [0, max(y_te.max(), pred.max()) + 1]
ax.plot(lim, lim, color=INK2, linewidth=1.5, linestyle="--", label="Perfect prediction")
ax.set_xlabel("Actual hours saved per week"); ax.set_ylabel("Predicted hours saved per week")
ax.set_title("Model predictions vs. actual (test set)")
ax.legend(frameon=False)
fig.savefig(VIS + "07_model_predicted_vs_actual.png", dpi=150, bbox_inches="tight")

# %% [markdown]
# ## 5. KPIs and key findings

# %%
k = {
    "Respondents (after cleaning)": len(df),
    "Avg AI use (hours/day)": round(df["AI_Usage_Hours_Per_Day"].mean(), 1),
    "Avg time saved (hours/week)": round(df["Time_Saved_Hours_Per_Week"].mean(), 1),
    "Avg productivity (1-10)": round(df["Productivity_Score"].mean(), 1),
    "Avg satisfaction (1-10)": round(df["Satisfaction_Score"].mean(), 1),
    "Would recommend AI (%)": round(df["Recommend_Yes"].mean() * 100),
    "Pay for AI (%)": round((df.loc[df.Paid_User != "Unknown", "Paid_User"] == "Paid").mean() * 100),
    "ChatGPT share (%)": round((df["AI_Tool"] == "ChatGPT").mean() * 100),
    "Time saved: Very heavy vs Light users": f"{(lambda s: s.iloc[3] / s.iloc[0])(df.groupby('Usage_Level')['Time_Saved_Hours_Per_Week'].mean().reindex(LEVELS)):.1f}x",
}
kpis = pd.Series(k)
kpis.to_csv("../data/clean/kpis.csv", header=["Value"])
kpis
