[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000982-blue)](https://doi.org/10.82901/nemar.nm000982)

Overview
--------
Cockx, H.M. (Helena), Oostenveld, R. (Robert), Tabor, M. (Merel), Savenco, E. (Ecaterina), Setten, A. van (Arne), Cameron, I.G.M. (Ian), Wezel, R.J.A. van (Richard) (2023).
Automatic and non-automatic finger and leg movements measured with functional near-infrared spectroscopy (fNIRS). (https://doi.org/10.34973/vesb-mh30) [Data set].

Cockx, H.M. (Helena), Oostenveld, R. (Robert), Tabor, M. (Merel), Savenco, E. (Ecaterina), Setten, A. van (Arne), Cameron, I.G.M. (Ian), Wezel, R.J.A. van (Richard) (2023).
fNIRS is sensitive to leg activity in the primary motor cortex after systemic artifact correction. NeuroImage. (https://doi.org/10.1016/j.neuroimage.2023.119880) [Paper].

Please cite both (dataset and paper) when using this dataset.

Experiment description
----------------------
This dataset includes the data of 24 participants performing automatic and non-automatic finger tapping and foot stepping movements in a block design.

For the finger tapping tasks, participants needed to tap their right-hand fingers in the order of a 12-digit sequence on a numeric key pad, with 1, 2, 3, and 4 representing the index, middle, ring, and little finger respectively. For the foot stepping tasks, participants needed to step with their right foot on four floor pads in the order of a 12-digit sequence, with 1, 2, 3, and 4 representing a step in the middle, to the front, to the back, and to the side, respectively. Two different sequences of similar difficulty were learned (A:434141243212 and B:212321324241). One of the two was practiced 7 days before the experiment for 5 minutes a day each limb (considered the automatic sequences). The other sequence was only practiced for 5 minutes on the day of the experiment (considered the non-automatic sequence). Participants were pseudo-randomly assigned to start learning either sequence A or B in advance. Participants performed all four task under two conditions: either with or without a dual-task. The dual-task entailed performing the sequence while simultaneously counting the letter 'G' from a list of randomly appearing letters on the screen.

fNIRS data was sampled with a multichannel fNIRS device (24 long and 12 short separation channels) over the left primary motor cortex, the left premotor cortex, the left and right dorsolateral prefrontal cortex, and the left and right posterior parietal cortex.
The 3D positions of the optodes and anatomical landmarks were extracted from 3D scans of the participants head (made with a Structure Sensor, Occipital). Positions were extracted by manually selecting the optodes and anatomical landmarks in the 3D Viewer of MATLAB with the help of the FieldTrip toolbox (Homolle and Oostenveld, 2019).

Note for events.json
--------------------
During the dual-task conditions a random sequence of 8 letters (C, G, Q, or O) is shown (e.g. QGCQOGCG). The exact sequence of displayed letters is coded as 'shown_stimulus' in the events.tsv files.
However, the number of potential letter combinations was too high to report them all in the events.json file. We therefore only reported one example of a letter string as level for the 'shown_stimulus' column (QGCQOGCG).

NEMAR BIDS-NIRS Mirror & Changes (CC-BY-SA-4.0)
-----------------------------------------------
- Source repository: Radboud Data Repository, https://doi.org/10.34973/vesb-mh30
- Associated paper: Cockx et al. (2023), NeuroImage 269:119880, https://doi.org/10.1016/j.neuroimage.2023.119880
- Acknowledgement: Data were provided (in part) by the Radboud University, Nijmegen, The Netherlands.
- Licence: Distributed under Creative Commons Attribution-ShareAlike 4.0 International (CC-BY-SA-4.0; full text in `LICENSE`), matching `LICENSE.txt` of the source Radboud Data Repository release.
- Ethics approval: Research Ethics Committee (REC) of the Faculty of Science of the Radboud University (REC21012).
- Changes made for BIDS 1.10 validation and privacy compliance (2026-11-25):
  1. Fixed JSON syntax/field names in `dataset_description.json` (missing comma, string `HowToAcknowledge`, `License` set to `CC-BY-SA-4.0`, `BIDSVersion` 1.10.0, added `SourceDatasets` and `GeneratedBy`).
  2. Normalized `short_channel` column values from `True`/`False` to lowercase `true`/`false` across all 192 `*_channels.tsv` files (matching `ShortChannelCount: 24`).
  3. Deduplicated repeated rows in `sub-*_scans.tsv` (225 -> 192 unique scan rows across 24 files; de-identified `1920-01-01` timestamps preserved).
  4. Updated `participants.json` (`haircolor` and `skincolor` levels to match exact spellings in `participants.tsv`), `events.json` (removed single-example `Levels` enum on `shown_stimulus`), and `.bidsignore` (added `phenotype/practicelogbook.json` alongside `phenotype/practicelogbook.tsv`).
  5. Updated `/nirs/metaDataTags` in all 192 SNIRF files (`SubjectID` set to BIDS label; `MeasurementDate` reduced to `YYYY-MM-01`). All signal arrays (`dataTimeSeries`), time vectors, 3D optode coordinates, and events are byte-for-byte unchanged.
  6. Omitted `optode_layout.pdf` (47.9 MB schematic) and `stimuli/*.m` (MATLAB presentation scripts containing local author directory paths); both remain available at https://doi.org/10.34973/vesb-mh30.
- Known upstream data notes:
  - `sub-10` is flagged `included=0` in `participants.tsv` (`more than half of the channels with SCI < 0.7`) and kept as released.
  - In `sub-69`, short-channel pair `S21_D9` has identical source and detector coordinates (zero distance) as released.

## Data type
- DatasetType set to derivative: the files hold processed data as released by the authors, not raw light intensity.
