# Tableau Public Dashboard – Step-by-Step Build Guide

**Data file:** `data/clean/ai_usage_clean.csv`
**Goal:** one dashboard that answers *"Does heavier AI use lead to more time saved and higher productivity, and does it differ for students vs professionals?"*
**Time needed:** about 45–60 minutes

Final layout:
```
┌──────────────────────────────────────────────────────────────┐
│ Title + one-line takeaway                       [Filters →]  │
├──────────┬──────────┬──────────┬──────────┐  User Type       │
│ KPI 1    │ KPI 2    │ KPI 3    │ KPI 4    │  Field           │
├──────────┴──────────┴──────────┴──────────┤  AI Tool         │
│ Time saved by usage level │ AI hours vs productivity (scatter)│
├───────────────────────────┼──────────────────────────────────┤
│ % recommend by usage level│ Map: avg time saved by country   │
└───────────────────────────┴──────────────────────────────────┘
```

---

## Part A – Set up (5 min)

1. Install **Tableau Public** (free): public.tableau.com → *Create* → *Download Tableau Public*. Sign in or create a free account.
2. Open Tableau Public. Under **Connect → To a File**, click **Text file** and choose `ai_usage_clean.csv`.
3. On the Data Source screen, check the column types (the small icon above each column name):
   - `#` (number): Age, Monthly_Income, AI_Usage_Hours_Per_Day, Monthly_AI_Cost, Productivity_Score, Accuracy_Rating, Satisfaction_Score, Time_Saved_Hours_Per_Week, Hours_Saved_per_AI_Hour, Work_or_Study_Hours_Per_Day, Recommend_Yes
   - `Abc` (text): everything else
   - If one is wrong, click the icon and change it.
   - `Country`: click its icon → **Geographic Role → Country/Region** (this enables the map).
4. Click **Sheet 1** at the bottom-left to start building.

## Part B – Calculated fields and sorting (5 min)

**% Recommend**
1. In the Data pane, click the small ▼ arrow at the top → **Create Calculated Field**.
2. Name it `% Recommend` and type: `AVG([Recommend_Yes])`
3. Click OK. Right-click the new field → **Default Properties → Number Format → Percentage**, 0 decimals.

**Usage Level order** (otherwise Tableau sorts it alphabetically)
1. Right-click `Usage_Level` → **Default Properties → Sort**.
2. Choose **Manual** and arrange: Light (<1.5h), Moderate (1.5-3h), Heavy (3-5h), Very heavy (5h+).

**Colors for User_Type** (used by every chart)
1. Drag `User_Type` onto **Color** on any sheet → click **Color → Edit Colors**.
2. Student = blue `#257DE0`, Professional = orange `#F47230`. Tableau remembers this on every sheet.

## Part C – Build the sheets

Rename each sheet by double-clicking its tab at the bottom.

### Sheet 1: `KPI – Respondents`
1. Drag `User_ID` onto **Text** (on the Marks card). Right-click it → **Measure → Count (Distinct)**.
2. Click **Text** → **…** and edit it to:
   `<CNTD(User_ID)>` on line 1 (font size 28, bold) and `Respondents` on line 2 (size 10, gray).
3. Expected value: **288**.

### Sheets 2–4: the other KPI tiles
Right-click the Sheet 1 tab → **Duplicate**, then swap the field on Text:

| Sheet | Field on Text | Aggregation / format | Label line 2 | Expected |
|---|---|---|---|---|
| `KPI – AI Hours` | AI_Usage_Hours_Per_Day | Average, 1 decimal | Avg AI hours / day | 2.9 |
| `KPI – Time Saved` | Time_Saved_Hours_Per_Week | Average, 1 decimal | Avg hours saved / week | 5.8 |
| `KPI – Recommend` | % Recommend | Percentage, 0 decimals | Would recommend AI | 60% |

To set decimals: right-click the pill on Text → **Format → Numbers → Number (Custom)**, 1 decimal place.

### Sheet 5: `Time Saved by Usage`
1. Drag `Usage_Level` to **Columns**.
2. Drag `Time_Saved_Hours_Per_Week` to **Rows**, then right-click it → **Measure → Average**.
3. Drag `User_Type` to **Columns** (to the right of Usage_Level), which places the bars side by side.
4. Drag `User_Type` onto **Color** as well.
5. Drag `Time_Saved_Hours_Per_Week` (Average) onto **Label** and format it to 1 decimal.
6. In the toolbar, change *Standard* to **Entire View**.
7. Title: *Heavier AI users save more time each week.*
8. Right-click the "Null" Usage_Level column (if shown) → **Exclude**.

### Sheet 6: `AI Hours vs Productivity`
1. `AI_Usage_Hours_Per_Day` → **Columns**; `Productivity_Score` → **Rows**.
2. Top menu **Analysis** → uncheck **Aggregate Measures**, so you get one dot per person.
3. `User_Type` → **Color**. Click **Color** and set opacity to 70%, border white.
4. Change the mark type (dropdown on the Marks card) to **Circle**.
5. Open the **Analytics** tab (next to Data) and drag **Trend Line** onto the chart → **Linear**.
6. Drag `User_ID`, `Field` and `AI_Tool` onto **Tooltip**.
7. Title: *More AI hours, higher productivity.*
8. Hover each trend line to see its R²: about 0.67 for Students and 0.56 for Professionals.

### Sheet 7: `Recommend by Usage`
1. `Usage_Level` → **Columns**; `% Recommend` → **Rows**.
2. Drag `% Recommend` onto **Label**.
3. Exclude Null.
4. Title: *Recommendation rate climbs with usage (41% → 77%).*

### Sheet 8: `Map – Time Saved`
1. Double-click `Country`. Tableau draws a map. Right-click "Unknown" in the bottom-right corner → hide.
2. Drag `Time_Saved_Hours_Per_Week` onto **Color**, set to Average.
3. Click **Color → Edit Colors** → **Blue** sequential palette.
4. Add `User_ID` (Count Distinct) and `AI_Usage_Hours_Per_Day` (Average) to **Tooltip**.
5. Title: *Average weekly time saved by country.*

### Optional Sheet 9: `Satisfaction by Tool`
1. `AI_Tool` → **Rows**; `Satisfaction_Score` (Average) → **Columns**.
2. Sort descending.
3. Add `User_ID` (Count Distinct) to **Label** to show n.

## Part D – Assemble the dashboard (15 min)

1. Bottom bar → **New Dashboard** icon. On the left, set **Size → Fixed → 1200 × 800** (or *Automatic*).
2. Drag a **Text** object to the top. Type the title and takeaway:
   **AI Usage & Impact: Students vs Professionals**
   *Each extra hour of daily AI use is linked to about 1.7 more hours saved per week; students and professionals benefit equally.*
3. Drag a **Horizontal** container under the title, then drop the 4 KPI sheets into it side by side. Hide each KPI sheet's title (right-click → *Hide Title*).
4. Below, drag sheets 5 and 6 side by side, then 7 and 8 under them.
5. **Filters:** click the scatter sheet on the dashboard → its ▼ menu → **Filters → User_Type**. Repeat for `Field` and `AI_Tool`.
   For each filter: ▼ → **Apply to Worksheets → All Using This Data Source**. Make them **Single Value (dropdown)** or **Multiple Values (dropdown)** to save space.
6. Optional interactivity: **Dashboard menu → Actions → Add Action → Filter**, with source = Map, run on **Select**. Clicking a country then filters every chart.
7. Remove legend clutter: keep one User_Type color legend, and delete the duplicate legends that Tableau adds.

## Part E – Publish and add to the repo (5 min)

1. **File → Save to Tableau Public As…** and name it `AI Usage and Impact Dashboard`.
2. The dashboard opens in your browser. Copy the URL.
3. In GitHub, edit `README.md` and paste the link under **Dashboard**.
4. Take a screenshot of the dashboard (Cmd+Shift+4 on Mac). Upload it to `visuals/dashboard.png`.

## Checklist (verify before you present)
- [ ] KPI values match: 288 / 2.9 / 5.8 / 60%
- [ ] Usage levels show in order Light → Very heavy
- [ ] Students are blue and Professionals orange on every chart
- [ ] Filters change every chart
- [ ] Nulls/Unknown hidden where they add noise
- [ ] Public link works in an incognito window
