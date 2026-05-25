import sys
psychopy_path = r'C:\Program Files\PsychoPy\lib\site-packages'
if psychopy_path not in sys.path:
    sys.path.insert(0, psychopy_path)
sys.path = [p for p in sys.path if not (r'AppData\Roaming\Python' in p and 'mpl_toolkits' in str(p))]

import pandas as pd
import pingouin as pg

# Load data
df = pd.read_csv(r'C:\Users\tamar\Desktop\MED10\results_all_participants.csv')

# =====================================================================
# ===            DESCRIPTIVE STATS FOR RM-ANOVA (M & SD)            ===
# =====================================================================
print("\n" + "="*60)
print("=== GENERATING DESCRIPTIVE STATISTICS FOR REPEATED MEASURES ===")
print("="*60)

variables = ['scr_count', 'eda_normalized', 'hrv_rmssd', 'rating']

# STEP 1: Average trials per participant and condition (required for RM logic)
df_participant_means = df.groupby(['participant_id', 'displayed_label', 'actual'])[variables].mean().reset_index()

# ---------------------------------------------------------------------
# CALCULATE ALL TABLES
# ---------------------------------------------------------------------

# 1. 2x2 cell matrix (source for Table 1)
desc_cells = df_participant_means.groupby(['displayed_label', 'actual']).agg(
    scr_mean=('scr_count', 'mean'), scr_sd=('scr_count', 'std'),
    eda_mean=('eda_normalized', 'mean'), eda_sd=('eda_normalized', 'std'),
    hrv_mean=('hrv_rmssd', 'mean'), hrv_sd=('hrv_rmssd', 'std'),
    rating_mean=('rating', 'mean'), rating_sd=('rating', 'std')
).round(2).reset_index()

# 2. Marginal effect of Displayed Label (SD for in-text reporting)
df_label_marginal = df_participant_means.groupby(['participant_id', 'displayed_label'])[variables].mean().reset_index()
desc_label = df_label_marginal.groupby('displayed_label').agg(
    scr_mean=('scr_count', 'mean'), scr_sd=('scr_count', 'std'),
    eda_mean=('eda_normalized', 'mean'), eda_sd=('eda_normalized', 'std'),
    hrv_mean=('hrv_rmssd', 'mean'), hrv_sd=('hrv_rmssd', 'std'),
    rating_mean=('rating', 'mean'), rating_sd=('rating', 'std')
).round(2).reset_index()

# 3. Marginal effect of Actual Origin (SD for in-text reporting)
df_actual_marginal = df_participant_means.groupby(['participant_id', 'actual'])[variables].mean().reset_index()
desc_actual = df_actual_marginal.groupby('actual').agg(
    scr_mean=('scr_count', 'mean'), scr_sd=('scr_count', 'std'),
    eda_mean=('eda_normalized', 'mean'), eda_sd=('eda_normalized', 'std'),
    hrv_mean=('hrv_rmssd', 'mean'), hrv_sd=('hrv_rmssd', 'std'),
    rating_mean=('rating', 'mean'), rating_sd=('rating', 'std')
).round(2).reset_index()

# ---------------------------------------------------------------------
# COMBINE INTO ONE OUTPUT FILE
# ---------------------------------------------------------------------

# Add section separator rows
row_cells = pd.DataFrame([["--- SECTION 1: 2x2 CELL DESCRIPTIVES (For Table 1) ---"] + [""]*9], columns=['displayed_label'] + list(desc_cells.columns[1:]))
row_label = pd.DataFrame([["--- SECTION 2: MARGINAL DESCRIPTIVES FOR DISPLAYED LABEL (SD for Text) ---"] + [""]*8], columns=['displayed_label'] + list(desc_label.columns[1:]))
row_actual = pd.DataFrame([["--- SECTION 3: MARGINAL DESCRIPTIVES FOR ACTUAL ORIGIN (SD for Text) ---"] + [""]*8], columns=['actual'] + list(desc_actual.columns[1:]))
blank_row = pd.DataFrame([[""]*10], columns=desc_cells.columns)

# Combine all sections
final_report = pd.concat([
    row_cells, desc_cells,
    blank_row,
    row_label, desc_label,
    blank_row,
    row_actual, desc_actual
], ignore_index=True)

# Save output
output_path = r'C:\Users\tamar\Desktop\MED10\all_descriptive_stats.csv'
final_report.to_csv(output_path, index=False)

print("\n" + "="*60)
print(f"[INFO] All statistics saved to: {output_path}")
print("=======================================================")