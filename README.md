# AI Usage and Impact on Students and Professionals

## Question
**Does heavier daily AI use actually lead to more time saved and higher productivity, and does that differ between students and professionals?**

## Data
- **Source:** "AI Usage and Impact on Students and Professionals" survey dataset, Kaggle: https://www.kaggle.com/datasets/eishatuzzuhra/ai-usage-and-impact-on-students-and-professionals?resource=download 
- **Downloaded:** December 2026
- **Raw size:** 300 rows × 19 columns. After cleaning: 288 rows × 25 columns.
- **One row =** one survey respondent (a student or a working professional) from 12 countries.
- The raw file is kept unedited in `data/raw/`.

## Repo structure
| Folder / file | Contents |
|---|---|
| `data/raw/` | Original Kaggle CSV (never edited) |
| `data/clean/ai_usage_clean.csv` | Cleaned dataset used for analysis and Tableau |
| `data/clean/statistical_tests.csv`, `kpis.csv` | Test results and KPI values |
| `notebooks/01_cleaning.ipynb` | Every cleaning step, with a cleaning log |
| `notebooks/02_analysis.ipynb` | Summaries, plots, statistical tests, prediction model |
| `DATA_DICTIONARY.md` | Every column: type, meaning, example, missing count, cleaning notes |
| `visuals/` | Exported charts and dashboard screenshot |
| `slides/` | Final briefing |


## Cleaning summary
1. Removed 12 exact duplicate responses (300 → 288).
2. Stripped units and symbols ("28 yrs", "2 hrs", "$1,884") and converted 9 columns to numbers.
3. Standardized labels: Gender (11 spellings → 4), Country (20 → 12), AI tool (16 → 9), Education (16 → 6).
4. Set impossible values to missing: age 97, monthly income $250,000, 23 hours/day of AI use, 20 hours/day of work.
5. Category blanks → "Unknown"; number blanks left empty (not imputed, to avoid inventing answers).
6. Added columns: Field (126 job titles in 4 languages grouped into 7 fields), Usage_Level, Age_Group, Paid_User, Recommend_Yes, Hours_Saved_per_AI_Hour.

## Key findings
| KPI | Value |
|---|---|
| Avg AI use | 2.9 hours/day |
| Avg time saved | 5.8 hours/week |
| Would recommend AI | 60% |
| Very heavy vs light users, time saved | 5.0× (12.9 vs 2.6 hrs/week) |

1. **More use, more benefit.** AI hours are strongly linked to time saved (Spearman ρ = 0.83) and productivity (ρ = 0.81), both p < 0.001.
2. **Students and professionals benefit equally.** There is no significant difference in time saved (p = 0.57) or productivity (p = 0.54).
3. **Diminishing returns.** The median light user saves 0.35 hours per hour of AI use; heavy users save 0.28.
4. **Paying and tool choice don't matter much.** Paid vs free users: p = 0.63. Satisfaction across 8 tools: p = 0.58.
5. **Heavy users become advocates.** 41% of light users would recommend AI, compared with 77% of very heavy users (χ² p < 0.001).
6. **Prediction.** A linear model estimates about 1.7 extra hours saved per week for each extra daily hour of AI use (test R² = 0.81, typical error ±1.5 hrs).

**Limitations:** the data is self-reported (people may overestimate time saved), it is a one-time survey (correlation, not cause), and some groups are small (e.g. DeepSeek n = 9).

## Dashboard
Built in Tableau. Workbook: visuals/AI Usage Dashboard.twbx

![Dashboard](visuals/dashboard.png)
## How to reproduce
```bash
pip install pandas numpy matplotlib scipy scikit-learn jupyter
cd notebooks
jupyter notebook 01_cleaning.ipynb   # run all → writes data/clean/ai_usage_clean.csv
jupyter notebook 02_analysis.ipynb   # run all → writes charts to visuals/
```
