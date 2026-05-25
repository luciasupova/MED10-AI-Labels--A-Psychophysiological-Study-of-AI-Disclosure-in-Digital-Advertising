import sys
psychopy_path = r'C:\Program Files\PsychoPy\lib\site-packages'
if psychopy_path not in sys.path:
    sys.path.insert(0, psychopy_path)
sys.path = [p for p in sys.path if not (r'AppData\Roaming\Python' in p and 'mpl_toolkits' in str(p))]

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# ─── 1. EDA/HRV/Rating plots ───────────────────────────────────────────────
df = pd.read_csv(r'C:\Users\tamar\Desktop\MED10\results_all_participants.csv')

df_agg = df.groupby(['participant_id', 'displayed_label', 'actual'])[
    ['rating', 'scr_count', 'eda_normalized', 'hrv_rmssd']
].mean().reset_index()

df_agg['displayed_label'] = df_agg['displayed_label'].replace({'AI': 'AI Label', 'human': 'Human Label'})
df_agg['actual'] = df_agg['actual'].replace({'ai': 'Actual AI Video', 'human': 'Actual Human Video'})

metrics = {
    'rating':         ('Rating Score (1-7)',       'plot_rating.png',        'Interaction Plot: Subjective Rating'),
    'scr_count':      ('Mean SCR Count (Peaks)',   'plot_scr_count.png',     'Interaction Plot: SCR Count (Phasic Arousal)'),
    'eda_normalized': ('Normalized EDA Level',     'plot_eda_normalized.png','Interaction Plot: Tonic EDA (Baseline-Corrected)'),
    'hrv_rmssd':      ('HRV RMSSD (ms)',           'plot_hrv_rmssd.png',     'Interaction Plot: Heart Rate Variability (Cognitive Load)'),
}

sns.set_theme(style="whitegrid", font_scale=1.1)

for col, (ylabel, filename, title) in metrics.items():
    plt.clf()
    ax = sns.pointplot(
        data=df_agg,
        x='displayed_label',
        y=col,
        hue='actual',
        capsize=0.1,
        markers=['o', 's'],
        linestyles=['-', '--'],
        palette='Set1',
        order=['Human Label', 'AI Label']
    )
    ax.set_title(title, pad=15, fontweight='bold')
    ax.set_xlabel('Displayed Label on Screen', labelpad=10)
    ax.set_ylabel(ylabel, labelpad=10)
    ax.legend(title='True Video Origin')
    plt.tight_layout()
    plt.savefig(f'C:\\Users\\tamar\\Desktop\\MED10\\{filename}', dpi=300)
    print(f"Saved: {filename}")

# ─── 2. Eye-tracking AOI plots ─────────────────────────────────────────────
label_map = {
    'vibedrink':     {'group1': {'actual': 'AI',    'label': 'Human'}, 'group2': {'actual': 'Human', 'label': 'AI'}},
    'smoothie':      {'group1': {'actual': 'Human', 'label': 'AI'},    'group2': {'actual': 'AI',    'label': 'Human'}},
    'doordash':      {'group1': {'actual': 'AI',    'label': 'AI'},    'group2': {'actual': 'Human', 'label': 'Human'}},
    'dentist':       {'group1': {'actual': 'Human', 'label': 'Human'}, 'group2': {'actual': 'AI',    'label': 'AI'}},
    'catfood':       {'group1': {'actual': 'AI',    'label': 'Human'}, 'group2': {'actual': 'Human', 'label': 'AI'}},
    'dunkin':        {'group1': {'actual': 'Human', 'label': 'AI'},    'group2': {'actual': 'AI',    'label': 'Human'}},
    'lazygirl':      {'group1': {'actual': 'AI',    'label': 'AI'},    'group2': {'actual': 'Human', 'label': 'Human'}},
    'lake':          {'group1': {'actual': 'Human', 'label': 'Human'}, 'group2': {'actual': 'AI',    'label': 'AI'}},
    'wine':          {'group1': {'actual': 'AI',    'label': 'Human'}, 'group2': {'actual': 'Human', 'label': 'AI'}},
    'christmastree': {'group1': {'actual': 'Human', 'label': 'AI'},    'group2': {'actual': 'AI',    'label': 'Human'}},
    'audi':          {'group1': {'actual': 'AI',    'label': 'AI'},    'group2': {'actual': 'Human', 'label': 'Human'}},
    'fashion':       {'group1': {'actual': 'Human', 'label': 'Human'}, 'group2': {'actual': 'AI',    'label': 'AI'}},
    'heropatch':     {'group1': {'actual': 'AI',    'label': 'Human'}, 'group2': {'actual': 'Human', 'label': 'AI'}},
    'pasta':         {'group1': {'actual': 'Human', 'label': 'AI'},    'group2': {'actual': 'AI',    'label': 'Human'}},
    'beer':          {'group1': {'actual': 'AI',    'label': 'AI'},    'group2': {'actual': 'Human', 'label': 'Human'}},
    'recycle':       {'group1': {'actual': 'Human', 'label': 'Human'}, 'group2': {'actual': 'AI',    'label': 'AI'}},
}

et = pd.read_csv(r'C:\Users\tamar\Desktop\MED10\ourExternalProject_Metrics.tsv', sep='\t')
et['video_name'] = et['TOI'].str.replace('ai_', '').str.replace('human_', '')

def get_group(p):
    return 'group1' if int(p.split('_')[1]) % 2 == 1 else 'group2'

et['group'] = et['Participant'].apply(get_group)
et['actual_origin'] = et.apply(lambda r: label_map.get(r['video_name'], {}).get(r['group'], {}).get('actual'), axis=1)
et['displayed_label'] = et.apply(lambda r: label_map.get(r['video_name'], {}).get(r['group'], {}).get('label'), axis=1)
et = et.dropna(subset=['actual_origin', 'displayed_label'])

et['displayed_label'] = et['displayed_label'].replace({'AI': 'AI Label', 'Human': 'Human Label'})
et['actual_origin'] = et['actual_origin'].replace({'AI': 'Actual AI Video', 'Human': 'Actual Human Video'})

et_metrics = {
    'eyes': ('Total_duration_of_fixations', 'Fixation Duration on Eyes (ms)', 'plot_et_eyes.png', 'Interaction Plot: Eye Fixation Duration (Eyes AOI)'),
    'hair': ('Total_duration_of_fixations', 'Fixation Duration on Hair (ms)', 'plot_et_hair.png', 'Interaction Plot: Eye Fixation Duration (Hair AOI)'),
    'skin': ('Total_duration_of_fixations', 'Fixation Duration on Skin (ms)', 'plot_et_skin.png', 'Interaction Plot: Eye Fixation Duration (Skin AOI)'),
}

for aoi, (col, ylabel, filename, title) in et_metrics.items():
    sub = et[et['AOI'] == aoi]
    agg = sub.groupby(['Participant', 'displayed_label', 'actual_origin'])[col].mean().reset_index()

    plt.clf()
    ax = sns.pointplot(
        data=agg,
        x='displayed_label',
        y=col,
        hue='actual_origin',
        capsize=0.1,
        markers=['o', 's'],
        linestyles=['-', '--'],
        palette='Set1',
        order=['Human Label', 'AI Label']
    )
    ax.set_title(title, pad=15, fontweight='bold')
    ax.set_xlabel('Displayed Label on Screen', labelpad=10)
    ax.set_ylabel(ylabel, labelpad=10)
    ax.legend(title='True Video Origin')
    plt.tight_layout()
    plt.savefig(f'C:\\Users\\tamar\\Desktop\\MED10\\{filename}', dpi=300)
    print(f"Saved: {filename}")

print("\nAll plots successfully generated!")