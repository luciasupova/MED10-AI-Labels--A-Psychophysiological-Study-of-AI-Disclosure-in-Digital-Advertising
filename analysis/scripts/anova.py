import sys
psychopy_path = r'C:\Program Files\PsychoPy\lib\site-packages'
if psychopy_path not in sys.path:
    sys.path.insert(0, psychopy_path)
sys.path = [p for p in sys.path if not (r'AppData\Roaming\Python' in p and 'mpl_toolkits' in str(p))]

import pandas as pd
import pingouin as pg

# Load data
df = pd.read_csv(r'C:\Users\tamar\Desktop\MED10\results_all_participants.csv')

# Two-way Repeated Measures ANOVA for EDA
print("=== H2 - EDA (normalized) ===")
anova_eda = pg.rm_anova(
    data=df,
    dv='eda_normalized',
    within=['displayed_label', 'actual'],
    subject='participant_id',
    detailed=True
)
print(anova_eda)

print("\n=== H2 - SCR count ===")
anova_scr = pg.rm_anova(
    data=df,
    dv='scr_count',
    within=['displayed_label', 'actual'],
    subject='participant_id',
    detailed=True
)
print(anova_scr)

print("\n=== H3 - HRV (RMSSD) ===")
anova_hrv = pg.rm_anova(
    data=df,
    dv='hrv_rmssd',
    within=['displayed_label', 'actual'],
    subject='participant_id',
    detailed=True
)
print(anova_hrv)

print("\n=== Subjective Ratings ===")
anova_rating = pg.rm_anova(
    data=df,
    dv='rating',
    within=['displayed_label', 'actual'],
    subject='participant_id',
    detailed=True
)
print(anova_rating)

# Save results to CSV
anova_eda.to_csv(r'C:\Users\tamar\Desktop\MED10\anova_eda.csv', index=False)
anova_scr.to_csv(r'C:\Users\tamar\Desktop\MED10\anova_scr.csv', index=False)
anova_hrv.to_csv(r'C:\Users\tamar\Desktop\MED10\anova_hrv.csv', index=False)
anova_rating.to_csv(r'C:\Users\tamar\Desktop\MED10\anova_rating.csv', index=False)
print("\nANOVA results saved!")