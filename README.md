# AI Labels — A Psychophysiological Study of AI Disclosure in Digital Advertising

This repository contains materials, analysis scripts and stimuli for the master's thesis examining how AI-generated labels influence visual attention and psychophysiological responses during exposure to advertisement videos.

**Aalborg University, Spring 2026**  
**Authors:** Lucia Šupová, Nikola Hergelová  
**Supervisor:** Luis Emilio Bruni  

---

## Repository Structure

```MED 10 AI Labels - A Psychophysiological Study of AI Disclosure in Digital Advertising
├── analysis/
│   ├── data/           # Processed CSV data files from statistical analyses
│   ├── figures/        # Interaction plots generated from the analyses
│   └── scripts/        # Python analysis scripts
├── experiment/
│   └── experiment.py   # PsychoPy experiment script
├── questionnaire/       # Pre- and post-experiment questionnaire materials
└── stimuli/
    ├── videos/
    │   ├── AI-generated/  # AI-generated advertisement videos (Kling AI)
    │   └── human-made/    # Human-made advertisement videos (Ads of the World)
    ├── prompts/           # Video generation prompts used for AI-generated videos
    └── counterbalancing/  # Stimulus counterbalancing tables for Group A and Group B

## Analysis Scripts

| Script | Description |
|--------|-------------|
| `xdf_analysis.py` | Processes raw XDF files and extracts EDA and HRV per trial for all participants |
| `anova.py` | Runs 2x2 RM-ANOVA for EDA, SCR, HRV and subjective ratings |
| `anova_eyetracking.py` | Runs 2x2 RM-ANOVA for eye-tracking fixation durations across AOIs and generated descriptive statistics|
| `descriptive_stats_eda_hrv_ratings.py` | Generates descriptive statistics (mean and SD) for HRV, EDA, Ratings |
| `anova_graphs.py` | Generates interaction plots for all dependent variables |

## Requirements

- Python 3.8
- PsychoPy v2022.1.3
- neurokit2 v0.2.7
- pingouin
- pandas
- seaborn
- matplotlib
- pyxdf

## Notes
Raw XDF files and individual participant data are not included in this repository due to GDPR considerations. Only aggregated and anonymised data is shared.