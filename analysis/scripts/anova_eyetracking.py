import sys
# Path setup for PsychoPy environment
psychopy_path = r'C:\Program Files\PsychoPy\lib\site-packages'
if psychopy_path not in sys.path:
    sys.path.insert(0, psychopy_path)
sys.path = [p for p in sys.path if not (r'AppData\Roaming\Python' in p and 'mpl_toolkits' in str(p))]

import pandas as pd
import pingouin as pg

print("Loading and preparing eye-tracking data...")

# Load files
df_main = pd.read_csv(r'C:\Users\tamar\Desktop\MED10\results_all_participants.csv')
df_et = pd.read_csv(r'C:\Users\tamar\Desktop\MED10\ourExternalProject_Metrics.tsv', sep='\t')

# Clean formats
df_main['video_clean'] = df_main['video_name'].str.replace('.mp4', '', regex=False)
df_et['video_clean'] = df_et['TOI']
df_et['participant_id'] = df_et['Participant'].str.extract(r'(\d+)').astype(int)

# Pivot
df_et_pivoted = df_et.pivot_table(
    index=['participant_id', 'video_clean'],
    columns='AOI',
    values='Total_duration_of_fixations'
).reset_index()

# Merge
df_combined = pd.merge(df_main, df_et_pivoted, on=['participant_id', 'video_clean'], how='inner')
print(f"Data successfully merged! Number of rows: {len(df_combined)}")

# =====================================================================
# ===                       ANOVA                                   ===
# =====================================================================

print("\n=== H1 - Eye-tracking: FIXATION DURATION ON EYES ===")
anova_eyes = pg.rm_anova(data=df_combined, dv='eyes', within=['displayed_label', 'actual'], subject='participant_id', detailed=True)
print(anova_eyes)

print("\n=== H1 - Eye-tracking: FIXATION DURATION ON SKIN TEXTURE ===")
anova_skin = pg.rm_anova(data=df_combined, dv='skin', within=['displayed_label', 'actual'], subject='participant_id', detailed=True)
print(anova_skin)

print("\n=== H1 - Eye-tracking: FIXATION DURATION ON HAIR ===")
anova_hair = pg.rm_anova(data=df_combined, dv='hair', within=['displayed_label', 'actual'], subject='participant_id', detailed=True)
print(anova_hair)

anova_eyes.to_csv(r'C:\Users\tamar\Desktop\MED10\anova_et_eyes.csv', index=False)
anova_skin.to_csv(r'C:\Users\tamar\Desktop\MED10\anova_et_skin.csv', index=False)
anova_hair.to_csv(r'C:\Users\tamar\Desktop\MED10\anova_et_hair.csv', index=False)
print("\nEye-tracking ANOVA results saved!")

# =====================================================================
# ===            DESCRIPTIVE STATS                                   ===
# =====================================================================

variables_et = ['eyes', 'skin', 'hair']
df_et_part = df_combined.groupby(['participant_id', 'displayed_label', 'actual'])[variables_et].mean().reset_index()

# 2x2 cell matrix
desc_et_cells = df_et_part.groupby(['displayed_label', 'actual']).agg(
    eyes_mean=('eyes', 'mean'), eyes_sd=('eyes', 'std'),
    skin_mean=('skin', 'mean'), skin_sd=('skin', 'std'),
    hair_mean=('hair', 'mean'), hair_sd=('hair', 'std')
).round(2).reset_index()

# Marginal effect of displayed_label
df_et_label = df_et_part.groupby(['participant_id', 'displayed_label'])[variables_et].mean().reset_index()
desc_et_label = df_et_label.groupby('displayed_label').agg(
    eyes_mean=('eyes', 'mean'), eyes_sd=('eyes', 'std'),
    skin_mean=('skin', 'mean'), skin_sd=('skin', 'std'),
    hair_mean=('hair', 'mean'), hair_sd=('hair', 'std')
).round(2).reset_index()

# Marginal effect of actual origin
df_et_actual = df_et_part.groupby(['participant_id', 'actual'])[variables_et].mean().reset_index()
desc_et_actual = df_et_actual.groupby('actual').agg(
    eyes_mean=('eyes', 'mean'), eyes_sd=('eyes', 'std'),
    skin_mean=('skin', 'mean'), skin_sd=('skin', 'std'),
    hair_mean=('hair', 'mean'), hair_sd=('hair', 'std')
).round(2).reset_index()

# Combine into one CSV
blank_et = pd.DataFrame([[""]*8], columns=desc_et_cells.columns)
row_et_cells = pd.DataFrame([["--- ET SECTION 1: 2x2 CELL DESCRIPTIVES ---"] + [""]*7], columns=desc_et_cells.columns)
row_et_label = pd.DataFrame([["--- ET SECTION 2: MARGINAL DISPLAYED LABEL ---"] + [""]*6], columns=['displayed_label'] + list(desc_et_label.columns[1:]))
row_et_actual = pd.DataFrame([["--- ET SECTION 3: MARGINAL ACTUAL ORIGIN ---"] + [""]*6], columns=['actual'] + list(desc_et_actual.columns[1:]))

final_et = pd.concat([
    row_et_cells, desc_et_cells,
    blank_et,
    row_et_label, desc_et_label,
    blank_et,
    row_et_actual, desc_et_actual
], ignore_index=True)

et_path = r'C:\Users\tamar\Desktop\MED10\descriptive_et_stats.csv'
final_et.to_csv(et_path, index=False)
print(f"[INFO] Eye-tracking descriptive stats saved to: {et_path}")