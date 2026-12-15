# Causilo 1.5 on NeuralBench

**Results and continuation guide · 15 December 2026**

**81 of 161 task–dataset pairs have results for all three seeds.** The remaining 80 pairs need 239 evaluations. One has a partial result. The fastest place to resume is EEG audiovisual stimulus on Mne2013SampleEeg (pair 072), which needs only seeds 34 and 35.

Of the 80 unfinished pairs, 17 are candidates for an initial run, 25 warrant memory or runtime checks, 14 need data or evaluation fixes, and 24 require access or missing files. These groups describe the next step for each pair. The coverage table below describes the outcome of the previous attempt.

## Coverage

| Modality | Complete | Cancelled | Failed | Not started | Blocked | Total |
|---|---:|---:|---:|---:|---:|---:|
| EEG | 57 | 19 | 7 | 5 | 4 | 92 |
| fNIRS | 14 | 1 | 1 | 1 | 0 | 17 |
| MEG | 6 | 2 | 1 | 3 | 6 | 18 |
| iEEG | 4 | 3 | 2 | 0 | 1 | 10 |
| ECG | 0 | 1 | 1 | 0 | 2 | 4 |
| fMRI | 0 | 0 | 9 | 0 | 11 | 20 |
| **Total** | 81 | 26 | 21 | 9 | 24 | 161 |

The scope includes 18 pairs requiring manual data preparation. Another 13 candidate pairs lacked compatible data loaders and are outside the 161 reported here. Each three-digit ID refers to a task–dataset pair in this evaluation. Dataset names follow the benchmark, so the modality column or heading identifies the signal actually evaluated.

## Evaluation protocol

- **Model and software.** Causilo 1.5 in default mode (package 1.5.1), NeuralBench 0.5.0, NeuralSet 0.5.0 and NeuralTrain 0.5.0.
- **Inputs.** Task-specific features with a 256-feature budget. When needed, fit PCA on the fitting partition only. The fitting sample limit was 20,000, with up to 4,096 context rows per ensemble member.
- **Repetitions.** Seeds 33, 34 and 35 control both the benchmark and estimator. Each completed row reports the arithmetic mean and sample standard deviation (SD) of those three scores. SD describes variation across seeds. It is not a confidence interval.
- **Metrics.** BA is balanced accuracy. Full BA preserves the benchmark’s separate `test/full/bal_acc` result. Both use percentages, with SD in percentage points. Higher BA and Pearson correlation (r) are better. Lower BMAE (balanced mean absolute error) is better. Pearson r and BMAE retain their original scales.

## Completed results

The tables group results by modality. EEG accounts for 57 of the 81 completed pairs. ECG and fMRI have no completed pairs, so the results cannot establish performance across all six modalities.

### EEG · 57 pairs

| ID | Task | Dataset | Metric | Mean | SD | Seed 33 | Seed 34 | Seed 35 |
|---|---|---|---|---:|---:|---:|---:|---:|
| 069 | Age | Getzmann2024Resting | Pearson r | 0.4062 | 0.0069 | 0.3992 | 0.4130 | 0.4064 |
| 075 | cVEP | CabreraCastillos2023BurstCvep100 | BA | 28.33% | 0.56 | 28.89% | 28.33% | 27.78% |
| 076 | cVEP | CabreraCastillos2023BurstVep100 | BA | 20.37% | 0.85 | 19.44% | 21.11% | 20.56% |
| 078 | cVEP | CabreraCastillos2023BurstCvep40 | BA | 29.07% | 0.64 | 29.44% | 28.33% | 29.44% |
| 079 | cVEP | MartinezCagigal2023Dataset | BA | 12.15% | 0.27 | 12.46% | 12.07% | 11.94% |
| 081 | Dementia diagnosis | Miltiadous2023Dice | Full BA | 60.48% | 5.56 | 54.92% | 60.48% | 66.03% |
| 083 | ERN | Kappenman2021ErpErn | BA | 67.97% | 0.87 | 68.77% | 68.12% | 67.04% |
| 084 | ERN | Chavarriaga2010Learning | BA | 75.89% | 0.17 | 75.70% | 76.03% | 75.94% |
| 085 | ERN | Kueper2024Eeg | BA | 87.38% | 0.56 | 87.94% | 87.38% | 86.81% |
| 086 | LRP | Kappenman2021ErpLrp | BA | 68.16% | 0.16 | 68.10% | 68.03% | 68.34% |
| 087 | Mental arithmetic | Zyma2019Electroencephalograms | BA | 47.75% | 2.17 | 49.68% | 48.16% | 45.41% |
| 090 | Mental workload | Hinss2023Open | BA | 73.22% | 1.91 | 71.53% | 75.30% | 72.82% |
| 091 | Mismatch negativity | Kappenman2021ErpMmn | BA | 50.00% | 0.00 | 50.00% | 50.00% | 50.00% |
| 092 | Motor execution | Srisrisawang2024Simultaneous | BA | 17.28% | 0.08 | 17.32% | 17.33% | 17.19% |
| 094 | Motor execution | Schirrmeister2017Deep | BA | 47.05% | 0.43 | 47.43% | 46.58% | 47.14% |
| 095 | Motor imagery | Dreyer2023Large | BA | 56.51% | 0.29 | 56.23% | 56.50% | 56.81% |
| 096 | Motor imagery | Barachant2012Robust | BA | 71.52% | 1.62 | 71.90% | 69.74% | 72.91% |
| 097 | Motor imagery | Dornhege2004Boosting | BA | 76.50% | 1.35 | 76.18% | 75.34% | 77.99% |
| 098 | Motor imagery | Dreyer2026Proteus | BA | 43.13% | 0.83 | 43.80% | 42.21% | 43.39% |
| 099 | Motor imagery | Faller2012Autocalibration | BA | 68.71% | 0.26 | 68.93% | 68.79% | 68.43% |
| 100 | Motor imagery | GrosseWentrup2009Beamforming | BA | 50.78% | 2.64 | 53.67% | 48.50% | 50.17% |
| 101 | Motor imagery | Leeb2007Brain | BA | 64.56% | 0.11 | 64.58% | 64.65% | 64.44% |
| 102 | Motor imagery | Scherer2012Brain | BA | 57.57% | 0.24 | 57.29% | 57.71% | 57.71% |
| 103 | Motor imagery | Schwarz2020Analyzing | BA | 51.81% | 0.23 | 51.97% | 51.92% | 51.54% |
| 107 | Motor imagery | Wei2022BeetlB | BA | 58.78% | 0.95 | 59.83% | 58.50% | 58.00% |
| 108 | Motor imagery | Zhou2016Fully | BA | 55.94% | 0.59 | 56.50% | 56.00% | 55.33% |
| 110 | N2pc | Kappenman2021ErpN2pc | BA | 53.53% | 0.33 | 53.28% | 53.91% | 53.40% |
| 111 | N2pc | Reichert2020Impact | BA | 51.19% | 1.28 | 51.78% | 52.07% | 49.71% |
| 113 | P3 | Kappenman2021ErpP3 | BA | 58.31% | 0.12 | 58.20% | 58.28% | 58.44% |
| 114 | P3 | Acqualagna2013Gaze | BA | 52.24% | 0.54 | 52.40% | 51.65% | 52.69% |
| 115 | P3 | Arico2014Influence | BA | 68.42% | 0.10 | 68.44% | 68.32% | 68.51% |
| 116 | P3 | Cattan2019Dataset | BA | 53.62% | 0.25 | 53.37% | 53.62% | 53.87% |
| 117 | P3 | Guger2009How | BA | 53.09% | 1.30 | 54.43% | 53.00% | 51.83% |
| 118 | P3 | Haufe2011Eeg | BA | 64.06% | 0.57 | 63.53% | 63.98% | 64.66% |
| 119 | P3 | Hoffmann2008Efficient | BA | 57.41% | 1.17 | 57.48% | 56.20% | 58.55% |
| 123 | P3 | Kojima2024ReplicationB | BA | 53.28% | 0.07 | 53.23% | 53.25% | 53.36% |
| 124 | P3 | Korczowski2019BrainBi2014A | BA | 51.69% | 0.19 | 51.91% | 51.63% | 51.53% |
| 127 | P3 | Korczowski2019BrainBi2015B | BA | 55.72% | 0.09 | 55.77% | 55.63% | 55.78% |
| 129 | P3 | Riccio2013Attention | BA | 63.58% | 0.69 | 63.64% | 64.23% | 62.86% |
| 130 | P3 | Romani2025Brainform | BA | 65.68% | 0.99 | 65.06% | 66.82% | 65.15% |
| 131 | P3 | Schaeff2012Exploring | BA | 51.43% | 0.33 | 51.06% | 51.69% | 51.54% |
| 132 | P3 | Schreuder2010New | BA | 50.37% | 0.20 | 50.31% | 50.59% | 50.20% |
| 133 | P3 | Sosulski2019Electroencephalogram | BA | 54.12% | 0.34 | 53.74% | 54.40% | 54.21% |
| 134 | P3 | Treder2011Gaze | BA | 57.65% | 0.18 | 57.86% | 57.52% | 57.58% |
| 135 | P3 | Treder2014Decoding | BA | 62.49% | 0.13 | 62.48% | 62.36% | 62.62% |
| 142 | Seizure | Detti2020Eeg | BA | 51.47% | 0.81 | 52.23% | 51.56% | 50.62% |
| 143 | Sex | Getzmann2024Resting | Full BA | 81.19% | 0.61 | 81.85% | 81.10% | 80.63% |
| 146 | Sleep onset | Kemp2000Analysis | BMAE | 252.58 | 1.08 | 252.44 | 253.72 | 251.57 |
| 147 | Sleep onset | Alvarez2022Haaglanden | BMAE | 247.46 | 2.20 | 249.89 | 246.93 | 245.58 |
| 149 | Sleep onset | Interaxon2026Muse | BMAE | 199.74 | 0.77 | 200.52 | 199.73 | 198.98 |
| 150 | Sleep stage | Kemp2000Analysis | BA | 50.39% | 0.26 | 50.18% | 50.31% | 50.68% |
| 151 | Sleep stage | Alvarez2022Haaglanden | BA | 49.16% | 0.39 | 48.77% | 49.54% | 49.18% |
| 154 | SSVEP | Kalunga2016Online | BA | 69.97% | 0.60 | 70.31% | 70.31% | 69.27% |
| 155 | SSVEP | Lee2019EegSsvep | BA | 67.85% | 0.34 | 67.45% | 68.09% | 68.00% |
| 158 | SSVEP | Oikonomou2016ComparativeB | BA | 54.63% | 1.60 | 52.82% | 55.20% | 55.87% |
| 159 | SSVEP | Oikonomou2016ComparativeC | BA | 38.96% | 3.50 | 41.64% | 40.24% | 35.00% |
| 160 | Typing | Levy2026NoninvasiveEeg | BA | 3.62% | 0.07 | 3.69% | 3.62% | 3.55% |

### fNIRS · 14 pairs

| ID | Task | Dataset | Metric | Mean | SD | Seed 33 | Seed 34 | Seed 35 |
|---|---|---|---|---:|---:|---:|---:|---:|
| 020 | Action observation | Li2020Brain | BA | 70.85% | 0.23 | 70.84% | 71.08% | 70.62% |
| 021 | Age group | Moffat2026Longitudinal | BA | 59.66% | 0.21 | 59.89% | 59.49% | 59.62% |
| 022 | Audiovisual stimulus | Shader2021Use | BA | 43.77% | 1.02 | 44.26% | 44.44% | 42.59% |
| 023 | Auditory stimulus | Luke2021Analysis | BA | 41.67% | 0.83 | 41.67% | 42.50% | 40.83% |
| 024 | Breath hold | Goodrick2026Multimodal | BA | 77.65% | 1.56 | 76.47% | 79.41% | 77.06% |
| 026 | Mental arithmetic | Shin2017OpenFnirs | BA | 69.63% | 0.16 | 69.44% | 69.72% | 69.72% |
| 027 | Mental workload | Artemenko2026No | BA | 56.19% | 0.29 | 56.12% | 55.94% | 56.51% |
| 029 | Motor execution | Yucel2025Quantifying | BA | 62.44% | 0.40 | 62.46% | 62.83% | 62.03% |
| 030 | Motor imagery | Mokienko2026Eeg | BA | 61.39% | 0.64 | 62.04% | 61.36% | 60.77% |
| 031 | Movement | Medvedeva2026Multisession | BA | 67.64% | 0.24 | 67.83% | 67.37% | 67.74% |
| 032 | Pain | Geisler2026Profound | BA | 68.89% | 0.56 | 69.44% | 68.33% | 68.89% |
| 033 | Stroke diagnosis | Leger2026Cortical | BA | 57.78% | 1.10 | 59.03% | 56.94% | 57.36% |
| 034 | Task vs. rest | Goodrick2026Multimodal | BA | 56.71% | 0.67 | 55.95% | 57.22% | 56.95% |
| 036 | Word generation | Shin2018SimultaneousFnirs | BA | 74.35% | 0.16 | 74.17% | 74.44% | 74.44% |

### MEG · 6 pairs

| ID | Task | Dataset | Metric | Mean | SD | Seed 33 | Seed 34 | Seed 35 |
|---|---|---|---|---:|---:|---:|---:|---:|
| 053 | Audiovisual stimulus | Mne2013Sample | BA | 91.19% | 0.00 | 91.19% | 91.19% | 91.19% |
| 055 | Feedback valence | Pirrung2025Hypoactivation | BA | 54.41% | 0.36 | 54.71% | 54.00% | 54.50% |
| 056 | Go/no-go | Nugent2022NimhGonogo | BA | 57.74% | 0.74 | 57.94% | 58.36% | 56.91% |
| 063 | Object position | Teichmann2022Nature | BA | 33.90% | 0.05 | 33.85% | 33.89% | 33.96% |
| 064 | P3 | Nugent2022NimhOddball | BA | 70.10% | 0.31 | 70.33% | 69.74% | 70.22% |
| 067 | Sustained processing negativity | Fadeev2024Attenuated | BA | 34.82% | 1.19 | 33.72% | 34.66% | 36.08% |

### iEEG · 4 pairs

| ID | Task | Dataset | Metric | Mean | SD | Seed 33 | Seed 34 | Seed 35 |
|---|---|---|---|---:|---:|---:|---:|---:|
| 037 | Age | Duan2026OmniIeeg | Pearson r | 0.5552 | 0.0024 | 0.5569 | 0.5562 | 0.5524 |
| 039 | Attention direction | Hammer2024Antagonistic | BA | 45.52% | 0.40 | 45.15% | 45.46% | 45.95% |
| 044 | Seizure | Duan2026OmniIeeg | BA | 69.95% | 0.16 | 70.05% | 69.76% | 70.05% |
| 046 | Syllable | Bouchard2013Functional | BA | 1.80% | 0.20 | 1.63% | 1.76% | 2.02% |

## How to continue

1. **Resume pair 072.** Seed 33 scored **85.71% BA** (raw score 0.8571428656578064). Keep that result and run seeds 34 and 35. For every other unfinished pair, run all three seeds. Pairs 077 and 156 are small follow-up tests for covariance and spectral features.
2. **Preserve comparability.** Use the same dataset version, task definition, splits, feature pipeline and model settings. Fit xDAWN, scaling and PCA separately on each seed’s fitting partition. Keep the test data out of those steps. Record any changes to the protocol.
3. **Measure resource needs.** Record download, preprocessing and prediction times separately, along with peak memory. Reuse verified source data across tasks when permitted. For large recordings, batch or stream trials before assembling a training array. The covariance pipeline applies its sample limit after collecting trials.
4. **Record results.** Store one raw score per pair, metric and seed. Check for duplicate seeds and missing or nonfinite values. Compute the mean and sample SD only after all three scores are available.

The CPU work below is inferred from the configured feature pipeline. Some attempts stopped before feature extraction. Memory failures were recorded for batches of evaluations, so the precise cause for an individual pair can be uncertain.

### Initial evaluations · 17 pairs


No known access or data integrity issue prevents a first attempt. For untested datasets, validate one recording before loading the full study.

| ID | Modality | Task | Dataset | Status | Expected CPU work | Next step or observed issue |
|---|---|---|---|---|---|---|
| 072 | EEG | Audiovisual stimulus | Mne2013SampleEeg | Cancelled | Fit xDAWN filters and project trial covariances | Keep seed 33 (85.71% BA). Run seeds 34 and 35. |
| 077 | EEG | cVEP | CabreraCastillos2023BurstVep40 | Cancelled | Estimate trial covariances and project to tangent space | Small pilot with 12 listed timelines. Measure feature time before scaling. |
| 156 | EEG | SSVEP | Nakanishi2015Comparison | Cancelled | Estimate cross-spectra for each frequency bin | Small pilot with nine listed timelines and eight channels. |
| 025 | fNIRS | Cognitive state | Ajra2026Multimodal | Cancelled | Compute channel means and slopes for each window | Check the 519 timelines in batches. |
| 074 | EEG | cVEP | Thielen2021From | Not started | Estimate trial covariances and project to tangent space | Check memory when segmenting long 8-channel recordings. |
| 088 | EEG | Mental arithmetic | Shin2017OpenB | Cancelled | Estimate trial covariances and project to tangent space | Verify the EEG download separately from the completed Shin fNIRS run. |
| 089 | EEG | Mental imagery | Scherer2015Individually | Not started | Estimate trial covariances and project to tangent space | Pilot on the 18 listed timelines before caching trial features. |
| 093 | EEG | Motor execution | Ofner2017UpperExecution | Cancelled | Estimate trial covariances and project to tangent space | Batch the 61-channel movement trials. |
| 105 | EEG | Motor imagery | Tangermann2012Review | Cancelled | Estimate trial covariances and project to tangent space | Check session boundaries when forming motor imagery trials. |
| 106 | EEG | Motor imagery | Wei2022BeetlA | Not started | Estimate trial covariances and project to tangent space | Check subject splits before extracting the six listed timelines. |
| 109 | EEG | N170 | Kappenman2021ErpN170 | Cancelled | Fit xDAWN filters and project trial covariances | Verify all 40 timelines before fitting event-related filters. |
| 120 | EEG | P3 | Hubner2016Eeg | Cancelled | Fit xDAWN filters and project trial covariances | The previous attempt stopped during data preparation. Verify 360 timelines. |
| 121 | EEG | P3 | Hubner2017Learning | Cancelled | Fit xDAWN filters and project trial covariances | Check all 342 timelines before combining sessions. |
| 122 | EEG | P3 | Kojima2024ReplicationA | Not started | Fit xDAWN filters and project trial covariances | Profile the 64-channel epochs before scaling to all recordings. |
| 125 | EEG | P3 | Korczowski2019BrainBi2014B | Cancelled | Fit xDAWN filters and project trial covariances | Verify the participant and session counts before fitting. |
| 136 | EEG | P3 | VanVeen2019Building | Cancelled | Fit xDAWN filters and project trial covariances | Use the 25 listed timelines as a small event-related pilot. |
| 153 | EEG | SSVEP | Wang2017Benchmark | Cancelled | Estimate cross-spectra for each frequency bin | Limit simultaneous frequency bins for the 64-channel recordings. |

### Profile CPU, storage and memory first · 25 pairs

Isolate the large studies so a slow transfer or memory failure cannot hold up unrelated tasks. Shared data can reduce repeat downloads even when the targets differ.

| ID | Modality | Task | Dataset | Status | Expected CPU work | Next step or observed issue |
|---|---|---|---|---|---|---|
| 035 | fNIRS | Visual hemifield | Fogarty2025Functional | Not started | Compute channel means and slopes for each window | Check the unusually wide recordings before expanding windows. |
| 038 | iEEG | Anatomical region | Duan2026OmniIeeg | Failed | Compute and average time–frequency spectra | The batch exceeded available memory. Batch channel and region windows. |
| 040 | iEEG | Clinical event | Nejedly2020MulticenterMayo | Cancelled | Load events and compute per-channel time averages | Process the 155,182 listed timelines incrementally to limit file and memory overhead. |
| 042 | iEEG | Motor execution | Miller2019Library | Cancelled | Compute and average time–frequency spectra | MRI registration took over three hours. Persist the transforms for 043. |
| 043 | iEEG | Motor imagery | Miller2019Library | Cancelled | Compute and average time–frequency spectra | Reuse the Miller registration from 042 before extracting imagery trials. |
| 045 | iEEG | Seizure onset zone | Duan2026OmniIeeg | Failed | Compute and average time–frequency spectra | The batch exceeded available memory. Limit concurrent recordings and spectral arrays. |
| 050 | ECG | Sleep stage | Ghassemi2018You | Cancelled | Estimate trial covariances and project to tangent space | A parallel process failed and the retry stopped during a roughly 309 GB download. Cache once for all four sleep tasks. |
| 145 | EEG | Sleep arousal | Ghassemi2018You | Failed | Estimate trial covariances and project to tangent space | A parallel process failed. Stream overnight windows from the shared Ghassemi cache. |
| 148 | EEG | Sleep onset | Ghassemi2018You | Failed | Estimate trial covariances and project to tangent space | A parallel process failed. Check onset labels and batch the overnight windows. |
| 152 | EEG | Sleep stage | Ghassemi2018You | Failed | Estimate trial covariances and project to tangent space | A parallel process failed. Reuse the Ghassemi download and bound stage windows in RAM. |
| 051 | MEG | Acoustic change | McNabb2025Wand | Not started | Fit xDAWN filters and project trial covariances | Cache the McNabb recordings across 051, 052 and 057. Batch the 302-channel trials. |
| 052 | MEG | Age | McNabb2025Wand | Not started | Estimate trial covariances and project to tangent space | Reuse McNabb recordings. Measure peak RAM before pooling the 302-channel trials. |
| 057 | MEG | LRP | McNabb2025Wand | Not started | Fit xDAWN filters and project trial covariances | Reuse the McNabb recordings and refit spatial filters for this target. |
| 054 | MEG | Depression diagnosis | Pirrung2025Hypoactivation | Failed | Estimate trial covariances and project to tangent space | The batch exceeded available memory. Test a bounded set of 306-channel windows first. |
| 059 | MEG | Mental imagery | Rathee2021Magnetoencephalography | Cancelled | Estimate trial covariances and project to tangent space | Fitting began with 5,200 trials × 306 channels × 360 samples. Measure the matrix operations separately. |
| 068 | MEG | Typing | Levy2026NoninvasiveMeg | Cancelled | Estimate trial covariances and project to tangent space | Processing stopped unexpectedly. Check RAM while assembling high-channel-count typing trials. |
| 070 | EEG | Age | Shirazi2024Hbn | Cancelled | Estimate trial covariances and project to tangent space | The HBN download ran for over four hours. Stage all releases once for 070, 139, 140 and 144. |
| 139 | EEG | Psychopathology | Shirazi2024Hbn | Cancelled | Estimate trial covariances and project to tangent space | Reuse the HBN download and check target availability before forming trials. |
| 140 | EEG | Reaction time | Shirazi2024Hbn | Cancelled | Estimate trial covariances and project to tangent space | Reuse HBN files and align response events with trial windows. |
| 144 | EEG | Sex | Shirazi2024Hbn | Cancelled | Estimate trial covariances and project to tangent space | Reuse HBN files and verify the subject split before fitting. |
| 104 | EEG | Motor imagery | Stieger2021Continuous | Cancelled | Estimate trial covariances and project to tangent space | Loading stopped partway through the participant sessions. Cache the 598 timelines incrementally. |
| 128 | EEG | P3 | Lee2019EegErp | Cancelled | Fit xDAWN filters and project trial covariances | Cache the 216 long recordings and bound the number of simultaneous epochs. |
| 138 | EEG | Perception vs. imagination | Wilson2023Eeg | Cancelled | Estimate trial covariances and project to tangent space | Segment long 124-channel recordings in batches. |
| 141 | EEG | Seizure | Dan2023Bids | Not started | Estimate trial covariances and project to tangent space | Stream long recordings and check seizure window counts before fitting. |
| 157 | EEG | SSVEP | Oikonomou2016ComparativeA | Failed | Estimate cross-spectra for each frequency bin | The batch exceeded available memory. Profile the 256-channel matrices one band at a time. |

### Repair downloads or evaluation logic first · 14 pairs

Check event alignment and dataset counts before allocating a full run. The fMRI spatial pooling adapter is exploratory.

| ID | Modality | Task | Dataset | Status | Expected CPU work | Next step or observed issue |
|---|---|---|---|---|---|---|
| 000 | fMRI | ADHD diagnosis | Brown2012Adhd200 | Failed | Read 4D scans, average windows and pool spatial bins | No events after filtering. Check the spatial representation and event query. |
| 002 | fMRI | ASD diagnosis | DiMartino2014Autism | Failed | Read 4D scans, average windows and pool spatial bins | Fix the sidecards file and directory collision before downloading again. |
| 003 | fMRI | Cognitive state | King2019Functional | Failed | Read 4D scans, average windows and pool spatial bins | Reproduce the segmentation failure on one recording. |
| 006 | fMRI | Emotion | Pinho2018Individual | Failed | Read 4D scans, average windows and pool spatial bins | Recover the missing Pinho timelines (2,671 of 2,811 present). Reuse verified volumes across six tasks. |
| 007 | fMRI | Face perception | Pinho2018Individual | Failed | Read 4D scans, average windows and pool spatial bins | Recover the missing Pinho timelines (2,671 of 2,811 present). Reuse verified volumes across six tasks. |
| 011 | fMRI | Linguistic structure | Pinho2018Individual | Failed | Read 4D scans, average windows and pool spatial bins | Recover the missing Pinho timelines (2,671 of 2,811 present). Reuse verified volumes across six tasks. |
| 012 | fMRI | Mental arithmetic | Pinho2018Individual | Failed | Read 4D scans, average windows and pool spatial bins | Recover the missing Pinho timelines (2,671 of 2,811 present). Reuse verified volumes across six tasks. |
| 013 | fMRI | Mental workload | Pinho2018Individual | Failed | Read 4D scans, average windows and pool spatial bins | Recover the missing Pinho timelines (2,671 of 2,811 present). Reuse verified volumes across six tasks. |
| 015 | fMRI | Object position | Pinho2018Individual | Failed | Read 4D scans, average windows and pool spatial bins | Recover the missing Pinho timelines (2,671 of 2,811 present). Reuse verified volumes across six tasks. |
| 028 | fNIRS | Motor execution | MoralesCervantes2025Exploring | Failed | Compute channel means and slopes for each window | Zenodo timed out. Retry the download before extraction. |
| 048 | ECG | Mental workload | Hinss2023Open | Failed | Estimate trial covariances and project to tangent space | Zenodo metadata lookup failed. Verify the release before loading the recordings. |
| 080 | EEG | cVEP | MartinezCagigal2024Dataset | Failed | Estimate trial covariances and project to tangent space | Resolve 640 timelines versus 600 expected. Confirm the intended cohort before scoring. |
| 112 | EEG | N400 | Kappenman2021ErpN400 | Failed | Fit xDAWN filters and project trial covariances | Only 39 of 40 timelines downloaded. Recover the missing recording. |
| 126 | EEG | P3 | Korczowski2019BrainBi2015A | Failed | Fit xDAWN filters and project trial covariances | Only 111 of 129 timelines were present. Repair the download. |

### Await data access or manual staging · 24 pairs

**20 pairs have provider access requirements, one needs authentication and three lack files.** These are the prerequisites the loaders and run records identify. Check existing access before applying again.

#### Provider access and terms · 20 pairs

Start with HCP and TUH. Together they cover 15 of the 24 blocked pairs. Access still leaves data staging and validation before evaluation. Confirm the provider permits the intended storage and team access before copying restricted files.

| Provider | Pair IDs | Count | Access and preparation |
|---|---|---:|---|
| [HCP Young Adult on BALSA](https://balsa.wustl.edu/project?project=HCP_YA) | 001, 004, 008, 010, 014, 016, 018, 058, 060, 061, 062, 065 | 12 | Confirm acceptance of the WU-Minn HCP Open Access Data Use Terms. Stage resting-state fMRI and non-restricted phenotype metadata for seven pairs, plus task MEG recordings and events for five. |
| [Temple University Hospital EEG](https://isip.piconepress.com/projects/nedc/html/tuh_eeg/) | 071, 073, 137 | 3 | If needed, send the signed access request following Temple’s instructions. Obtain TUAR, TUEV and TUAB with their labels. |
| [Brainclinics TDBRAIN](https://brainclinics.com/resources/) | 047, 049 | 2 | Follow the provider’s access process, then extract the protected archive manually. Check ECG channels and participant metadata for age and sex. |
| [ADNI](https://adni.loni.usc.edu/data-samples/adni-data/) | 005 | 1 | Confirm approval under the data use agreement or apply with affiliation and proposed use. Prepare imaging files and diagnostic labels. |
| [Natural Scenes Dataset](https://naturalscenesdataset.org/NSD_Data_Manual_v1.5.pdf#page=20) | 019 | 1 | Accept the terms and complete the data access form before enabling the loader. |
| [Donders MOUS](https://data.ru.nl/collections/di/dccn/DSC_3011020.09_236) | 066 | 1 | Sign in to the Donders Repository, accept the collection agreement and stage resting-state MEG. |

#### Authentication and missing files · 4 pairs

| Dataset | Pair IDs | What is missing |
|---|---|---|
| [Chen2023Large on Synapse](https://www.synapse.org/Synapse:syn50614194/files/) | 082 | Confirm project access and supply a Synapse token through a secure credential store. |
| Poldrack2016Phenome | 009, 017 | The loader requires fMRIPrep 24.1.1 derivatives. Raw scans alone are insufficient. |
| [Omni-iEEG HFO](https://huggingface.co/datasets/Dadaism6/Omni-iEEG-Raw-Event-EDF) | 041 | The public deposit lacks additional annotations required by this loader. Request them from the authors. |

**Previously obtained data.** [Shin2017](https://doc.ml.tu-berlin.de/hBCI/) fNIRS (026) completed with 69.63% balanced accuracy. [Mokienko2026](https://www.nitrc.org/projects/eeg_nirs_fes) fNIRS (030) completed with 61.39%. Anyone repeating these evaluations should confirm their own access. The separate Shin EEG pair 088 was cancelled and remains in the initial evaluation group.

#### Blocked tasks and expected CPU work

Confirm access and validate the required files before starting these evaluations.

| ID | Modality | Task | Dataset | Status | Expected CPU work | Next step or observed issue |
|---|---|---|---|---|---|---|
| 001 | fMRI | Age group | VanEssen2012HumanRest | Blocked | Read 4D scans, average windows and pool spatial bins | Stage the HCP resting-state files once for seven targets. |
| 004 | fMRI | Crystallized intelligence | VanEssen2012HumanRest | Blocked | Read 4D scans, average windows and pool spatial bins | Stage the HCP resting-state files once for seven targets. |
| 005 | fMRI | Dementia diagnosis | Jack2008Alzheimers | Blocked | Read 4D scans, average windows and pool spatial bins | Stage the Alzheimer’s imaging data and diagnostic labels. |
| 008 | fMRI | Fluid reasoning | VanEssen2012HumanRest | Blocked | Read 4D scans, average windows and pool spatial bins | Stage the HCP resting-state files once for seven targets. |
| 009 | fMRI | Go/no-go | Poldrack2016Phenome | Blocked | Read 4D scans, average windows and pool spatial bins | Supply the fMRIPrep 24.1.1 derivatives. |
| 010 | fMRI | Inhibitory control | VanEssen2012HumanRest | Blocked | Read 4D scans, average windows and pool spatial bins | Stage the HCP resting-state files once for seven targets. |
| 014 | fMRI | Neuroticism | VanEssen2012HumanRest | Blocked | Read 4D scans, average windows and pool spatial bins | Stage the HCP resting-state files once for seven targets. |
| 016 | fMRI | Openness | VanEssen2012HumanRest | Blocked | Read 4D scans, average windows and pool spatial bins | Stage the HCP resting-state files once for seven targets. |
| 017 | fMRI | Risk feedback | Poldrack2016Phenome | Blocked | Read 4D scans, average windows and pool spatial bins | Supply the fMRIPrep 24.1.1 derivatives. |
| 018 | fMRI | Sex | VanEssen2012HumanRest | Blocked | Read 4D scans, average windows and pool spatial bins | Stage the HCP resting-state files once for seven targets. |
| 019 | fMRI | Visual category | Allen2022MassiveRaw | Blocked | Read 4D scans, average windows and pool spatial bins | Complete NSD terms and the data access agreement. |
| 041 | iEEG | High-frequency oscillation | Duan2026OmniIeegHfo | Blocked | Compute and average time–frequency spectra | Obtain the Omni-iEEG deposit and author-supplied annotations. |
| 047 | ECG | Age | VanDijk2022Two | Blocked | Estimate trial covariances and project to tangent space | Stage the VanDijk recordings once for both targets. |
| 049 | ECG | Sex | VanDijk2022Two | Blocked | Estimate trial covariances and project to tangent space | Stage the VanDijk recordings once for both targets. |
| 058 | MEG | Mental arithmetic | LarsonPrior2013AddingStoryMath | Blocked | Estimate trial covariances and project to tangent space | Stage the correct HCP MEG task recordings and event files. |
| 060 | MEG | Mental workload | LarsonPrior2013AddingWorkingMemory | Blocked | Estimate trial covariances and project to tangent space | Stage the correct HCP MEG task recordings and event files. |
| 061 | MEG | Motor execution | LarsonPrior2013AddingMotor | Blocked | Estimate trial covariances and project to tangent space | Stage the correct HCP MEG task recordings and event files. |
| 062 | MEG | N170 | LarsonPrior2013AddingWorkingMemory | Blocked | Fit xDAWN filters and project trial covariances | Stage the correct HCP MEG task recordings and event files. |
| 065 | MEG | Reaction time | LarsonPrior2013AddingWorkingMemory | Blocked | Estimate trial covariances and project to tangent space | Stage the correct HCP MEG task recordings and event files. |
| 066 | MEG | Sex | Schoffelen2019TwoRest | Blocked | Estimate trial covariances and project to tangent space | Stage the MOUS recordings manually. |
| 071 | EEG | Artifact | Hamid2020Tuar | Blocked | Estimate trial covariances and project to tangent space | Stage the required TUH corpus and its labels. |
| 073 | EEG | Clinical event | Harati2015Tuev | Blocked | Estimate trial covariances and project to tangent space | Stage the required TUH corpus and its labels. |
| 082 | EEG | Emotion | Chen2023Large | Blocked | Estimate trial covariances and project to tangent space | Configure authorized Synapse access before downloading. |
| 137 | EEG | Pathology | Lopez2017Tuab | Blocked | Estimate trial covariances and project to tangent space | Stage the required TUH corpus and its labels. |
