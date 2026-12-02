# Data Dictionary – `data/clean/ai_usage_clean.csv`

288 rows (one row = one survey respondent) × 25 columns.
Raw source: `data/raw/AI_Usage_and_Impact_on_Students_and_Professionals.csv` (Kaggle).

| Column | Type | Description | Example | Missing | Cleaning notes |
|---|---|---|---|---|---|
| `User_ID` | ID | Respondent ID (unique after removing duplicates) | U0269 | 0 | Original |
| `User_Type` | Category | Student or Professional | Professional | 0 | Original; no missing values |
| `Age` | Number (years) | Respondent age | 30.0 | 25 | Removed 'yrs' text; 97 set to missing as impossible |
| `Age_Group` | Category | Age band: 16-19, 20-24, 25-34, 35-44, 45+ | 25-34 | 25 | Derived from Age |
| `Gender` | Category | Male, Female, Other, Non-binary, Unknown | Male | 0 | Merged M/male/MALE etc.; missing -> Unknown |
| `Country` | Category | Country of respondent (12 countries) | United Kingdom | 0 | Fixed capitalization, U.K./USA variants; missing -> Unknown |
| `Education_Level` | Category | High School, Diploma, Undergraduate (in progress), Bachelor's, Master's, PhD | Master's | 0 | Merged 16 spellings into 6; missing -> Unknown |
| `Profession` | Text | Job title or field of study as written (several languages) | Business Analyst | 0 | Original text kept; missing -> Unknown |
| `Field` | Category | Profession grouped into 7 fields (e.g. Software & Engineering, Data & AI) | Data & AI | 0 | Derived with keyword rules from Profession |
| `Monthly_Income` | Number (USD) | Self-reported monthly income | 5421.0 | 11 | Removed $ and commas; 250,000 set to missing |
| `AI_Tool` | Category | Main AI tool used (ChatGPT, Gemini, Copilot, Claude, ...) | ChatGPT | 0 | Merged spellings (Chat GPT, chatgpt...); missing -> Unknown |
| `AI_Purpose` | Category | Main reason for using AI (Coding, Writing, Studying, ...) | Office Work | 0 | Missing -> Unknown |
| `AI_Usage_Hours_Per_Day` | Number (hours) | Hours per day spent using AI tools | 2.0 | 8 | Removed 'hrs'; 23 set to missing |
| `Usage_Level` | Category | Light (<1.5h), Moderate (1.5-3h), Heavy (3-5h), Very heavy (5h+) | Moderate (1.5-3h) | 8 | Derived from AI_Usage_Hours_Per_Day |
| `Tasks_Performed` | Text | Free-text list of tasks done with AI | Data analysis using AI-powered analytics tool... | 0 | Missing -> Unknown |
| `Monthly_AI_Cost` | Number (USD) | Monthly spend on AI subscriptions | 0.0 | 12 | Removed $ |
| `Paid_User` | Category | Paid (cost > 0), Free (cost = 0), Unknown | Unknown | 0 | Derived from Monthly_AI_Cost |
| `Productivity_Score` | Number (1-10) | Self-rated productivity | 5.3 | 14 | Not imputed |
| `Accuracy_Rating` | Number (1-5) | Rating of how accurate the AI output is | 4.0 | 14 | Not imputed |
| `Satisfaction_Score` | Number (1-10) | Overall satisfaction with AI tools | 7.0 | 7 | Not imputed |
| `Time_Saved_Hours_Per_Week` | Number (hours) | Hours saved per week thanks to AI | 3.9 | 10 | Removed 'hrs' |
| `Hours_Saved_per_AI_Hour` | Number (ratio) | Weekly hours saved / weekly hours spent using AI (efficiency) | 0.28 | 18 | Derived: Time_Saved / (AI hours x 7) |
| `Work_or_Study_Hours_Per_Day` | Number (hours) | Hours per day spent working or studying | 7.3 | 10 | Removed 'hrs'; 20 set to missing |
| `Would_Recommend` | Category | Yes, No, Maybe, Unknown | Yes | 0 | Missing -> Unknown |
| `Recommend_Yes` | Number (0/1) | 1 if Would_Recommend = Yes, 0 if No/Maybe, blank if Unknown | 1.0 | 5 | Derived; its average = % recommending |
