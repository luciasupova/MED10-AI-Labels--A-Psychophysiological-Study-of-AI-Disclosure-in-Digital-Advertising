# -*- coding: utf-8 -*-

'''
To run this experiment:
1) Open a new EXTERNAL PRESENTER project in Tobii Pro Lab
   (File > New > External Presenter Project)
   - Project name must match project_name variable below!
2) Navigate to the 'Record' tab in Pro Lab
3) Make sure the External Presenter button is RED and says 'not connected'
4) Open OpenSignals -> Settings -> Integration -> check Lab Streaming Layer -> OK
5) In OpenSignals: connect Plux device and click Record
6) Open Lab Recorder -> click Record
7) Run this script
8) During calibration: Update Lab Recorder -> check PsychoPy_Markers -> Record
'''

# IMPORTANT: visual must be imported first!
from psychopy import visual, gui
from psychopy import monitors, core, event
from titta import Titta, helpers_tobii as helpers
from titta.TalkToProLab import TalkToProLab
from pylsl import StreamInfo, StreamOutlet
import random
import os
import csv

# ============================================================
# PATHS
# ============================================================
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
VIDEO_DIR = os.path.join(BASE_DIR, 'videos')
DATA_DIR  = os.path.join(BASE_DIR, 'data')

# ============================================================
# AUTO-NUMBERING - find next participant ID
# ============================================================
os.makedirs(DATA_DIR, exist_ok=True)
existing = [d for d in os.listdir(DATA_DIR) if d.startswith('participant_')]
if existing:
    numbers = []
    for d in existing:
        try:
            numbers.append(int(d.split('_')[1]))
        except Exception:
            pass
    next_num = max(numbers) + 1 if numbers else 1
else:
    next_num = 1
suggested_id = f'participant_{next_num:02d}'

# ============================================================
# PARTICIPANT DIALOG
# ============================================================
dialog = gui.Dlg(title='Experiment Setup')
dialog.addField('Participant ID:', suggested_id)
dialog.addField('Group:', choices=['1', '2'])

info = dialog.show()
if not dialog.OK:
    core.quit()

participant_id = info[0].strip()
group          = int(info[1])

# Create participant data folder
participant_dir = os.path.join(DATA_DIR, participant_id)
os.makedirs(participant_dir, exist_ok=True)
print(f'Data will be saved to: {participant_dir}')

# ============================================================
# PRE-EXPERIMENT CHECKLIST
# ============================================================
check = gui.Dlg(title='Pre-experiment Checklist')
check.addText('Please confirm ALL of the following before continuing:')
check.addField('Tobii Pro Lab on Record tab (External Presenter RED):', False)
check.addField('OpenSignals recording started:', False)
check.addField('Lab Recorder recording started:', False)
check.addField('Sensors attached to participant:', False)

check_info = check.show()
if not check.OK:
    core.quit()

if not all([check_info[0], check_info[1], check_info[2], check_info[3]]):
    error_dlg = gui.Dlg(title='Error')
    error_dlg.addText('Please start ALL recordings before running the experiment!')
    error_dlg.show()
    core.quit()

# ============================================================
# VIDEO + LABEL DESIGN
#
# condition = real  -> label matches actual video type
# condition = fake  -> label does NOT match actual video type
# ============================================================

if group == 1:
    topics = [
        {'file': 'ai_vibedrink.mp4',        'actual': 'ai',    'label': 'This video was made by a human.'},  # fake
        {'file': 'human_smoothie.mp4',      'actual': 'human', 'label': 'This video was made by AI.'},        # fake
        {'file': 'ai_doordash.mp4',         'actual': 'ai',    'label': 'This video was made by AI.'},        # real
        {'file': 'human_dentist.mp4',       'actual': 'human', 'label': 'This video was made by a human.'},  # real
        {'file': 'ai_catfood.mp4',          'actual': 'ai',    'label': 'This video was made by a human.'},  # fake
        {'file': 'human_dunkin.mp4',        'actual': 'human', 'label': 'This video was made by AI.'},        # fake
        {'file': 'ai_lazygirl.mp4',         'actual': 'ai',    'label': 'This video was made by AI.'},        # real
        {'file': 'human_lake.mp4',          'actual': 'human', 'label': 'This video was made by a human.'},  # real
        {'file': 'ai_wine.mp4',             'actual': 'ai',    'label': 'This video was made by a human.'},  # fake
        {'file': 'human_christmastree.mp4', 'actual': 'human', 'label': 'This video was made by AI.'},        # fake
        {'file': 'ai_audi.mp4',             'actual': 'ai',    'label': 'This video was made by AI.'},        # real
        {'file': 'human_fashion.mp4',       'actual': 'human', 'label': 'This video was made by a human.'},  # real
        {'file': 'ai_heropatch.mp4',        'actual': 'ai',    'label': 'This video was made by a human.'},  # fake
        {'file': 'human_pasta.mp4',         'actual': 'human', 'label': 'This video was made by AI.'},        # fake
        {'file': 'ai_beer.mp4',             'actual': 'ai',    'label': 'This video was made by AI.'},        # real
        {'file': 'human_recycle.mp4',       'actual': 'human', 'label': 'This video was made by a human.'},  # real
    ]
else:
    topics = [
        {'file': 'human_vibedrink.mp4',     'actual': 'human', 'label': 'This video was made by AI.'},        # fake
        {'file': 'ai_smoothie.mp4',         'actual': 'ai',    'label': 'This video was made by a human.'},  # fake
        {'file': 'human_doordash.mp4',      'actual': 'human', 'label': 'This video was made by a human.'},  # real
        {'file': 'ai_dentist.mp4',          'actual': 'ai',    'label': 'This video was made by AI.'},        # real
        {'file': 'human_catfood.mp4',       'actual': 'human', 'label': 'This video was made by AI.'},        # fake
        {'file': 'ai_dunkin.mp4',           'actual': 'ai',    'label': 'This video was made by a human.'},  # fake
        {'file': 'human_lazygirl.mp4',      'actual': 'human', 'label': 'This video was made by a human.'},  # real
        {'file': 'ai_lake.mp4',             'actual': 'ai',    'label': 'This video was made by AI.'},        # real
        {'file': 'human_wine.mp4',          'actual': 'human', 'label': 'This video was made by AI.'},        # fake
        {'file': 'ai_christmastree.mp4',    'actual': 'ai',    'label': 'This video was made by a human.'},  # fake
        {'file': 'human_audi.mp4',          'actual': 'human', 'label': 'This video was made by a human.'},  # real
        {'file': 'ai_fashion.mp4',          'actual': 'ai',    'label': 'This video was made by AI.'},        # real
        {'file': 'human_heropatch.mp4',     'actual': 'human', 'label': 'This video was made by AI.'},        # fake
        {'file': 'ai_pasta.mp4',            'actual': 'ai',    'label': 'This video was made by a human.'},  # fake
        {'file': 'human_beer.mp4',          'actual': 'human', 'label': 'This video was made by a human.'},  # real
        {'file': 'ai_recycle.mp4',          'actual': 'ai',    'label': 'This video was made by AI.'},        # real
    ]

# Build trial list
trials = []
for topic in topics:
    fname  = topic['file']
    actual = topic['actual']
    label  = topic['label']

    if actual == 'human' and 'human' in label.lower():
        condition = 'real'
    elif actual == 'ai' and 'AI' in label:
        condition = 'real'
    else:
        condition = 'fake'

    trials.append({
        'file':          os.path.join(VIDEO_DIR, fname),
        'fname':         fname,
        'actual':        actual,
        'display_label': label,
        'condition':     condition,
    })

# Randomize order
random.shuffle(trials)

# ============================================================
# SAVE TRIAL ORDER
# ============================================================
order_filename = os.path.join(participant_dir, f'{participant_id}_trial_order.csv')
with open(order_filename, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['order', 'video', 'actual_type', 'display_label', 'condition', 'group'])
    writer.writeheader()
    for i, trial in enumerate(trials):
        writer.writerow({
            'order':         i + 1,
            'video':         trial['fname'],
            'actual_type':   trial['actual'],
            'display_label': trial['display_label'],
            'condition':     trial['condition'],
            'group':         group,
        })
print(f'Trial order saved to: {order_filename}')

# ============================================================
# LSL marker stream
# ============================================================
lsl_info = StreamInfo(
    name='PsychoPy_Markers',
    type='Markers',
    channel_count=1,
    nominal_srate=0,
    channel_format='string',
    source_id='psychopy_exp_001'
)
lsl_outlet = StreamOutlet(lsl_info)

def send_marker(label):
    """Send marker to Tobii Pro Lab and LSL simultaneously."""
    tracker.send_message(label)
    lsl_outlet.push_sample([label])

# ============================================================
# Monitor/geometry
# ============================================================
MY_MONITOR   = 'monitor2'
FULLSCREEN   = True
SCREEN_RES   = [1920, 1080]
SCREEN_WIDTH = 59.8
VIEWING_DIST = 65

mon = monitors.Monitor(MY_MONITOR)
mon.setWidth(SCREEN_WIDTH)
mon.setDistance(VIEWING_DIST)
mon.setSizePix(SCREEN_RES)

# ============================================================
# Settings
# ============================================================
et_name      = 'Tobii Pro Spark'
project_name = 'ourExternalProject'

FIXATION_DUR = 10.0   # seconds - per-trial baseline
LABEL_DUR    = 3.0    # seconds
PAUSE_DUR    = 15.0   # seconds - between trials
BASELINE_DUR = 120.0  # seconds - resting baseline (change to 10.0 for testing)

LIKERT_QUESTION  = 'How much did you like the video?'
LIKERT_MIN_LABEL = '1\nnot at all'
LIKERT_MAX_LABEL = '7\nvery much'

# ============================================================
# Eye tracker
# ============================================================
settings = Titta.get_defaults(et_name)
settings.FILENAME = os.path.join(participant_dir, participant_id)
settings.N_CAL_TARGETS = 5

tracker = Titta.Connect(settings)
tracker.init()

# ============================================================
# Pro Lab
# ============================================================
ttl = TalkToProLab(project_name=project_name)

# Add participant - handle case where participant already exists
if ttl.find_participant(participant_id):
    participant_info = ttl.find_participant(participant_id)
else:
    participant_info = ttl.add_participant(participant_id)

# ============================================================
# Window
# ============================================================
win = visual.Window(
    monitor=mon,
    fullscr=FULLSCREEN,
    screen=1,
    size=SCREEN_RES,
    units='deg',
    color='black',
    multiSample=True,
    numSamples=4
)

# ============================================================
# Stimuli
# ============================================================
fixation = visual.TextStim(win, text='+', height=2, color='white')

label_stim = visual.TextStim(win, text='', height=1, color='white',
                              wrapWidth=30)

question_stim = visual.TextStim(win, text=LIKERT_QUESTION, height=0.8,
                                 color='white', pos=(0, 4), wrapWidth=35)

instruction_stim = visual.TextStim(win, text='', height=0.8, color='white',
                                    wrapWidth=35)

likert_scale = visual.RatingScale(
    win,
    low=1, high=7,
    markerStart=4,
    labels=[LIKERT_MIN_LABEL, LIKERT_MAX_LABEL],
    scale=None,
    textColor='white',
    lineColor='white',
    markerColor='red',
    showAccept=False,
    acceptKeys='return',
    pos=(0, -3),
    size=1.3,
    respKeys=['1', '2', '3', '4', '5', '6', '7'],
    singleClick=True
)

# ============================================================
# Upload videos to Pro Lab
# ============================================================
media_info = []

for trial in trials:
    fname = trial['fname']
    fpath = trial['file']
    if not ttl.find_media(fname):
        media_info.append(ttl.upload_media(fpath, 'video'))
        print(f'Uploaded: {fname}')

if len(media_info) == 0:
    print('Media already exist. Fetching IDs...')
    uploaded_media = ttl.list_media()['media_list']
    for trial in trials:
        fname_no_ext = trial['fname'].rsplit('.', 1)[0]
        for m in uploaded_media:
            if fname_no_ext == m['media_name']:
                media_info.append(m)
                break

# ============================================================
# Calibrate
# ============================================================
tracker.calibrate(win)
win.flip()

# ============================================================
# Recording
# ============================================================
rec = None
responses = []

try:
    state = ttl.get_state()
    assert state['state'] == 'ready', (
        f"Pro Lab not ready: {state['state']}\n"
        "Make sure you are on Record tab and External Presenter is RED."
    )

    rec = ttl.start_recording(
        'video_viewing',
        participant_info['participant_id'],
        screen_width=SCREEN_RES[0],
        screen_height=SCREEN_RES[1]
    )

    # --------------------------------------------------
    # INSTRUCTIONS
    # --------------------------------------------------
    instruction_stim.text = (
        'Welcome to the study.\n\n'
        'You will watch a series of short video advertisements.\n\n'
        'Each video will be preceded by:\n'
        '  - A fixation cross (+) — please focus on it\n'
        '  - A brief description of how the video was made\n\n'
        'After each video, please rate how much you liked it\n'
        'on a scale from 1 (not at all) to 7 (very much).\n\n'
        'There will be a short break between each video.\n\n'
        'Please sit still and try to minimize\n'
        'movement during the study.\n\n'
        'Press SPACE to continue.'
    )
    instruction_stim.draw()
    win.flip()
    event.waitKeys(keyList=['space'])

    # --------------------------------------------------
    # RESTING BASELINE PRE
    # --------------------------------------------------
    instruction_stim.text = (
        'Please relax and focus on the cross.\n'
        'The study will begin in approximately 2 minutes.\n\n\n'
        '+'
    )
    instruction_stim.draw()
    win.flip()
    send_marker('resting_baseline_onset')
    core.wait(BASELINE_DUR)
    send_marker('resting_baseline_offset')

    # --------------------------------------------------
    # READY SCREEN
    # --------------------------------------------------
    instruction_stim.text = (
        'The relaxation period is now complete.\n\n'
        'The study is about to begin.\n\n'
        'Press SPACE when you are ready.'
    )
    instruction_stim.draw()
    win.flip()
    event.waitKeys(keyList=['space'])

    # --------------------------------------------------
    # EXPERIMENT START
    # --------------------------------------------------
    send_marker(f'experiment_onset_group_{group}')

    # --------------------------------------------------
    # TRIAL LOOP
    # --------------------------------------------------
    for i, trial in enumerate(trials):
        fname         = trial['fname']
        fpath         = trial['file']
        display_label = trial['display_label']
        actual        = trial['actual']
        condition     = trial['condition']

        print(f'\n--- Trial {i+1} / {len(trials)}: {fname} | Group {group} | {condition} ---')

        # 1. FIXATION CROSS
        send_marker(f'trial_{i+1}_fixation_onset')
        for frame in range(int(FIXATION_DUR * 60)):
            fixation.draw()
            win.flip()
        send_marker(f'trial_{i+1}_fixation_offset')

        # 2. LABEL
        label_stim.text = display_label
        send_marker(f'trial_{i+1}_label_onset_{condition}')
        send_marker(f'trial_{i+1}_actual_{actual}')
        send_marker(f'trial_{i+1}_condition_{condition}')
        for frame in range(int(LABEL_DUR * 60)):
            label_stim.draw()
            win.flip()
        send_marker(f'trial_{i+1}_label_offset')

        # 3. VIDEO
        movie = visual.MovieStim3(win, fpath,
                                   size=(2, 2),
                                   units='norm',
                                   flipVert=False,
                                   flipHoriz=False,
                                   loop=False)

        t_onset = int(ttl.get_time_stamp()['timestamp'])
        send_marker(f'trial_{i+1}_video_onset_{fname}')

        while movie.status != visual.FINISHED:
            movie.draw()
            win.flip()
            if event.getKeys(['escape']):
                raise KeyboardInterrupt('Aborted by user.')

        t_offset = int(ttl.get_time_stamp()['timestamp'])
        send_marker(f'trial_{i+1}_video_offset_{fname}')

        # Find media_id
        media_id = None
        fname_no_ext = fname.rsplit('.', 1)[0]
        for m in media_info:
            if fname_no_ext == m['media_name']:
                media_id = m['media_id']
                break

        is_last = (i == len(trials) - 1)
        ttl.send_stimulus_event(
            rec['recording_id'],
            str(t_onset),
            media_id,
            end_timestamp=str(t_offset) if is_last else None
        )

        # 4. LIKERT SCALE
        likert_scale.reset()
        send_marker(f'trial_{i+1}_rating_onset')

        while likert_scale.noResponse:
            question_stim.draw()
            likert_scale.draw()
            win.flip()
            if event.getKeys(['escape']):
                raise KeyboardInterrupt('Aborted by user.')

        rating = likert_scale.getRating()
        rt     = likert_scale.getRT()
        send_marker(f'trial_{i+1}_rating_{rating}')
        print(f'  Rating: {rating}  (RT: {rt:.2f} s)')
        responses.append({
            'trial':         i + 1,
            'video':         fname,
            'actual_type':   actual,
            'display_label': display_label,
            'condition':     condition,
            'group':         group,
            'rating':        rating,
            'rt':            rt
        })

        # 5. PAUSE
        win.flip()
        core.wait(PAUSE_DUR)

    # --------------------------------------------------
    # EXPERIMENT END
    # --------------------------------------------------
    send_marker('experiment_offset')

    # --------------------------------------------------
    # RESTING BASELINE POST
    # --------------------------------------------------
    instruction_stim.text = (
        'Thank you! Please relax for 2 minutes.\n\n\n'
        '+'
    )
    instruction_stim.draw()
    win.flip()
    send_marker('resting_baseline_post_onset')
    core.wait(BASELINE_DUR)
    send_marker('resting_baseline_post_offset')

    # --------------------------------------------------
    # END SCREEN
    # --------------------------------------------------
    instruction_stim.text = (
        'Thank you for participating!\n\n'
        'Please wait for the experimenter\n'
        'who will give you a short questionnaire.'
    )
    instruction_stim.draw()
    win.flip()
    core.wait(5.0)

    ttl.stop_recording()

except KeyboardInterrupt as e:
    print(f'\nStopped: {e}')
except Exception as e:
    print(f'\n--- ERROR ---\n{e}\n-------------')
    try:
        ttl.stop_recording()
    except Exception:
        pass

finally:
    win.close()

if rec is not None:
    try:
        ttl.finalize_recording(rec['recording_id'])
        print('Recording finalized. Click OK in Pro Lab.')
    except Exception as e:
        print(f'Could not finalize: {e}')

ttl.disconnect()

# ============================================================
# Save responses to CSV
# ============================================================
csv_filename = os.path.join(participant_dir, f'{participant_id}_responses.csv')
with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=[
        'trial', 'video', 'actual_type', 'display_label',
        'condition', 'group', 'rating', 'rt'
    ])
    writer.writeheader()
    writer.writerows(responses)

print(f'\nResponses saved to: {csv_filename}')
print('Done.')