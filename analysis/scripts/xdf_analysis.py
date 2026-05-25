import sys
psychopy_path = r'C:\Program Files\PsychoPy\lib\site-packages'
if psychopy_path not in sys.path:
    sys.path.insert(0, psychopy_path)
sys.path = [p for p in sys.path if not (r'AppData\Roaming\Python' in p and 'mpl_toolkits' in str(p))]

import pyxdf
import numpy as np
import pandas as pd
import neurokit2 as nk

def load_participant(participant_id):
    path = rf'C:\Users\tamar\Desktop\MED10\labrecorder\sub-participant_{participant_id:02d}\ses-S001\beh\sub-participant_{participant_id:02d}_ses-S001_task-Default_run-001_beh.xdf'
    data, header = pyxdf.load_xdf(path)
    markers = None
    opensignals = None
    for stream in data:
        name = stream['info']['name'][0]
        if name == 'PsychoPy_Markers':
            markers = stream
        elif name == 'OpenSignals':
            opensignals = stream
    return markers, opensignals

def get_marker_times(markers):
    times = markers['time_stamps']
    labels = [m[0] for m in markers['time_series']]
    return pd.DataFrame({'time': times, 'label': labels})

def extract_trials(marker_df):
    trials = []
    for i in range(1, 17):
        trial = {}
        trial['trial_num'] = i
        fix_onset = marker_df[marker_df['label'] == f'trial_{i}_fixation_onset']['time'].values[0]
        fix_offset = marker_df[marker_df['label'] == f'trial_{i}_fixation_offset']['time'].values[0]
        vid_onset = marker_df[marker_df['label'].str.startswith(f'trial_{i}_video_onset')]['time'].values[0]
        vid_offset = marker_df[marker_df['label'].str.startswith(f'trial_{i}_video_offset')]['time'].values[0]
        actual = marker_df[marker_df['label'].str.startswith(f'trial_{i}_actual')]['label'].values[0].replace(f'trial_{i}_actual_', '')
        condition = marker_df[marker_df['label'].str.startswith(f'trial_{i}_condition')]['label'].values[0].replace(f'trial_{i}_condition_', '')
        rating = marker_df[marker_df['label'].str.startswith(f'trial_{i}_rating_') & ~marker_df['label'].str.contains('onset')]['label'].values[0]
        rating = int(rating.replace(f'trial_{i}_rating_', ''))
        video_label = marker_df[marker_df['label'].str.startswith(f'trial_{i}_video_onset')]['label'].values[0]
        video_name = video_label.replace(f'trial_{i}_video_onset_', '')
        label_marker = marker_df[marker_df['label'].str.startswith(f'trial_{i}_label_onset')]['label'].values[0]
        label_type = 'AI' if 'real' in label_marker and actual == 'ai' else \
                     'human' if 'real' in label_marker and actual == 'human' else \
                     'AI' if 'fake' in label_marker and actual == 'human' else 'human'
        trial['fixation_start'] = fix_onset
        trial['fixation_end'] = fix_offset
        trial['video_start'] = vid_onset
        trial['video_end'] = vid_offset
        trial['actual'] = actual
        trial['condition'] = condition
        trial['rating'] = rating
        trial['video_name'] = video_name
        trial['displayed_label'] = label_type
        trials.append(trial)
    return pd.DataFrame(trials)

def extract_signal_segment(opensignals, start_time, end_time):
    times = opensignals['time_stamps']
    signal = np.array(opensignals['time_series'])
    mask = (times >= start_time) & (times <= end_time)
    return times[mask], signal[mask]

def get_baseline_hrv(opensignals, marker_df, sampling_rate=1000):
    """Calculate HRV from 2-minute pre-experiment resting baseline."""
    baseline_start = marker_df[marker_df['label'] == 'resting_baseline_onset']['time'].values[0]
    baseline_end = marker_df[marker_df['label'] == 'resting_baseline_offset']['time'].values[0]
    _, baseline_signal = extract_signal_segment(opensignals, baseline_start, baseline_end)
    bvp_baseline = baseline_signal[:, 2]  # BVP is channel 2
    try:
        ppg_processed, _ = nk.ppg_process(bvp_baseline, sampling_rate=sampling_rate)
        hrv_metrics = nk.hrv_time(ppg_processed, sampling_rate=sampling_rate)
        return hrv_metrics['HRV_RMSSD'].values[0]
    except Exception as e:
        print(f"Baseline HRV error: {e}")
        return np.nan

def compute_eda_hrv(opensignals, trial_row, baseline_hrv, sampling_rate=1000):
    # Signals during video
    _, vid_signal = extract_signal_segment(opensignals, trial_row['video_start'], trial_row['video_end'])
    eda_signal = vid_signal[:, 1]  # EDA is channel 1
    bvp_signal = vid_signal[:, 2]  # BVP is channel 2

    # EDA fixation baseline
    _, fix_signal = extract_signal_segment(opensignals, trial_row['fixation_start'], trial_row['fixation_end'])
    eda_baseline = fix_signal[:, 1]

    results = {}

    # EDA analysis
    try:
        eda_processed, _ = nk.eda_process(eda_signal, sampling_rate=sampling_rate)
        results['eda_mean'] = np.mean(eda_signal)
        results['eda_baseline_mean'] = np.mean(eda_baseline)
        results['eda_normalized'] = results['eda_mean'] - results['eda_baseline_mean']
        results['scr_count'] = eda_processed['SCR_Peaks'].sum() if 'SCR_Peaks' in eda_processed.columns else np.nan
    except Exception as e:
        results['eda_mean'] = np.mean(eda_signal)
        results['eda_baseline_mean'] = np.mean(eda_baseline)
        results['eda_normalized'] = results['eda_mean'] - results['eda_baseline_mean']
        results['scr_count'] = np.nan

    # HRV from BVP video segment normalised against 2-minute baseline
    try:
        ppg_processed, _ = nk.ppg_process(bvp_signal, sampling_rate=sampling_rate)
        hrv_metrics = nk.hrv_time(ppg_processed, sampling_rate=sampling_rate)
        trial_hrv = hrv_metrics['HRV_RMSSD'].values[0]
        results['hrv_rmssd'] = trial_hrv
        results['hrv_normalized'] = trial_hrv - baseline_hrv
    except Exception as e:
        results['hrv_rmssd'] = np.nan
        results['hrv_normalized'] = np.nan

    return results

# Process all 12 participants
all_results = []

for pid in range(1, 13):
    print(f"Processing participant {pid}...")
    try:
        markers, opensignals = load_participant(pid)
        marker_df = get_marker_times(markers)
        trials_df = extract_trials(marker_df)
        baseline_hrv = get_baseline_hrv(opensignals, marker_df)
        print(f"  Baseline HRV: {baseline_hrv:.4f}")
        for idx, row in trials_df.iterrows():
            metrics = compute_eda_hrv(opensignals, row, baseline_hrv)
            for key, val in metrics.items():
                trials_df.at[idx, key] = val
        trials_df['participant_id'] = pid
        all_results.append(trials_df)
        print(f"  Done!")
    except Exception as e:
        print(f"  Error: {e}")

# Combine and save
final_df = pd.concat(all_results, ignore_index=True)
final_df.to_csv(r'C:\Users\tamar\Desktop\MED10\results_all_participants.csv', index=False)
print(f"\nAll saved! Total {len(final_df)} rows.")