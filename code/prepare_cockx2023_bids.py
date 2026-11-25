#!/usr/bin/env python3
"""Prepare a BIDS-valid, privacy-screened NEMAR copy of Cockx et al. (2023) under CC-BY-SA-4.0.

Source:
    Cockx, H.M., Oostenveld, R., Tabor, M., Savenco, E., van Setten, A.,
    Cameron, I.G.M., & van Wezel, R.J.A. (2023). Automatic and non-automatic
    finger and leg movements measured with functional near-infrared spectroscopy
    (fNIRS). Radboud Data Repository. https://doi.org/10.34973/vesb-mh30
    Paper: NeuroImage 269 (2023) 119880, https://doi.org/10.1016/j.neuroimage.2023.119880

License:
    Creative Commons Attribution-ShareAlike 4.0 International (CC-BY-SA-4.0),
    preserved verbatim in root LICENSE per LICENSE.txt of the source release.
    All modifications to BIDS metadata/sidecars are documented in README & CHANGES.
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import h5py

STR_DTYPE = h5py.string_dtype("utf-8")


def sanitize_snirf_metadata(snirf_path: Path, subject_label: str) -> None:
    """Update only SubjectID and de-identify MeasurementDate (YYYY-MM-01) in /nirs/metaDataTags.

    Signal arrays, time vectors, probe geometry, stimuli, and auxiliary groups are untouched.
    """
    with h5py.File(snirf_path, "r+") as f:
        md = f["nirs/metaDataTags"]
        if "SubjectID" in md:
            del md["SubjectID"]
        md.create_dataset("SubjectID", data=subject_label, dtype=STR_DTYPE)

        if "MeasurementDate" in md:
            raw_date = md["MeasurementDate"][()]
            if hasattr(raw_date, "ravel") and raw_date.size:
                raw_date = raw_date.ravel()[0]
            if isinstance(raw_date, bytes):
                raw_date = raw_date.decode("utf-8", "replace")
            s = str(raw_date).strip()
            new_date = f"{s[:7]}-01" if len(s) >= 7 and s[4] == "-" else "unknown"
            del md["MeasurementDate"]
            md.create_dataset("MeasurementDate", data=new_date, dtype=STR_DTYPE)


def fix_channels_tsv(path: Path) -> int:
    """Normalize short_channel boolean values False/True -> false/true (BIDS 1.10 requirement)."""
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    changed = 0
    for row in rows:
        val = (row.get("short_channel") or "").strip()
        if val in ("True", "False"):
            row["short_channel"] = val.lower()
            changed += 1
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return changed


def deduplicate_scans_tsv(path: Path) -> tuple[int, int]:
    """Deduplicate identical filename rows in sub-*_scans.tsv preserving first appearance order."""
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    seen: set[str] = set()
    kept: list[dict[str, str]] = []
    for row in rows:
        fn = (row.get("filename") or "").strip()
        if fn and fn not in seen:
            seen.add(fn)
            kept.append(row)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(kept)
    return len(rows), len(kept)


def prepare(extracted_root: Path, out_bids: Path) -> None:
    src_bids = extracted_root / "bids_raw"
    src_license = extracted_root / "LICENSE.txt"
    if not src_bids.is_dir():
        raise FileNotFoundError(f"Expected {src_bids}")
    if not src_license.is_file():
        raise FileNotFoundError(f"Expected {src_license}")

    if out_bids.exists():
        shutil.rmtree(out_bids)
    shutil.copytree(src_bids, out_bids)

    # Remove 47.9 MB Illustrator PDF & stimuli/*.m scripts (containing local author paths);
    # both remain available at the source Radboud Data Repository DOI.
    (out_bids / "optode_layout.pdf").unlink(missing_ok=True)
    stim_dir = out_bids / "stimuli"
    if stim_dir.is_dir():
        shutil.rmtree(stim_dir)

    # Copy official CC-BY-SA-4.0 LICENSE text to BIDS root
    shutil.copy2(src_license, out_bids / "LICENSE")

    # 1. Fix dataset_description.json (upstream had missing comma, list HowToAcknowledge, British 'Licence')
    dd = {
        "Name": "Automatic and non-automatic finger and leg movements measured with fNIRS (Cockx et al. 2023)",
        "BIDSVersion": "1.10.0",
        "DatasetType": "raw",
        "License": "CC-BY-SA-4.0",
        "Authors": [
            "Helena Cockx",
            "Robert Oostenveld",
            "Merel Tabor",
            "Ecaterina Savenco",
            "Arne van Setten",
            "Ian Cameron",
            "Richard van Wezel",
        ],
        "Acknowledgements": (
            "Data were provided (in part) by the Radboud University, Nijmegen, The Netherlands."
        ),
        "HowToAcknowledge": (
            "Data were provided (in part) by the Radboud University, Nijmegen, The Netherlands. "
            "When using this dataset, please cite https://doi.org/10.34973/vesb-mh30 and "
            "https://doi.org/10.1016/j.neuroimage.2023.119880 (Cockx et al., NeuroImage, 2023)."
        ),
        "Funding": [
            "Operational Program European Regional Development Fund (OP ERDF) (PROMPT project, PROJ-00872)"
        ],
        "EthicsApprovals": [
            "Research Ethics Committee (REC) of the Faculty of Science of the Radboud University (REC21012)"
        ],
        "ReferencesAndLinks": [
            "https://doi.org/10.34973/vesb-mh30",
            "https://doi.org/10.1016/j.neuroimage.2023.119880",
        ],
        "GeneratedBy": [
            {
                "Name": "prepare_cockx2023_bids.py",
                "Version": "1.0.0",
                "Description": (
                    "BIDS 1.10 validation and metadata hygiene pass on the Radboud Data Repository "
                    "BIDS-NIRS release (doi:10.34973/vesb-mh30) under CC-BY-SA-4.0; signal arrays, "
                    "time vectors, probe coordinates, and events are unmodified."
                ),
            }
        ],
        "SourceDatasets": [
            {
                "DOI": "doi:10.34973/vesb-mh30",
                "URL": "https://doi.org/10.34973/vesb-mh30",
            }
        ],
        "Version": "1.0.0",
    }
    (out_bids / "dataset_description.json").write_text(
        json.dumps(dd, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # 2. Update participants.json to include exact upstream haircolor/skincolor spellings
    pjson_path = out_bids / "participants.json"
    pjson = json.loads(pjson_path.read_text(encoding="utf-8"))
    pjson["haircolor"]["Levels"]["completely black"] = "completely black"
    pjson["skincolor"]["Levels"]["light intermidiate"] = (
        "light intermediate (exact spelling in upstream participants.tsv)"
    )
    pjson_path.write_text(json.dumps(pjson, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 3. Update events.json: remove single-example Levels on shown_stimulus (move example to Description)
    ejson_path = out_bids / "events.json"
    ejson = json.loads(ejson_path.read_text(encoding="utf-8"))
    if "shown_stimulus" in ejson and "Levels" in ejson["shown_stimulus"]:
        desc = ejson["shown_stimulus"].get("Description", "").rstrip()
        ejson["shown_stimulus"]["Description"] = (
            f"{desc} Random 8-letter sequences of C, G, Q, O (e.g., QGCQOGCG); "
            "all combinations are not enumerated as fixed Levels."
        ).strip()
        del ejson["shown_stimulus"]["Levels"]
    ejson_path.write_text(json.dumps(ejson, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4. Update .bidsignore so phenotype/practicelogbook.{tsv,json} are both ignored consistently
    (out_bids / ".bidsignore").write_text(
        "phenotype/practicelogbook.tsv\nphenotype/practicelogbook.json\n", encoding="utf-8"
    )

    # 5. Normalize short_channel casing in all *_channels.tsv
    ch_files = sorted(out_bids.rglob("*_channels.tsv"))
    total_ch_fixed = sum(fix_channels_tsv(p) for p in ch_files)

    # 6. Deduplicate rows in all sub-*_scans.tsv
    scan_files = sorted(out_bids.rglob("*_scans.tsv"))
    scan_before = scan_after = 0
    for sp in scan_files:
        b, a = deduplicate_scans_tsv(sp)
        scan_before += b
        scan_after += a

    # 7. De-identify SNIRF metaDataTags (SubjectID & MeasurementDate only; signals untouched)
    snirf_files = sorted(out_bids.rglob("*.snirf"))
    for sf in snirf_files:
        sub_label = sf.parents[1].name
        sanitize_snirf_metadata(sf, sub_label)

    # 8. Append CC-BY-SA-4.0 change-log & NEMAR mirror notes to README and CHANGES
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    orig_readme = (out_bids / "README").read_text(encoding="utf-8").replace("\r\n", "\n").rstrip()
    nemar_note = f"""

NEMAR BIDS-NIRS Mirror & Changes (CC-BY-SA-4.0)
-----------------------------------------------
- Source repository: Radboud Data Repository, https://doi.org/10.34973/vesb-mh30
- Associated paper: Cockx et al. (2023), NeuroImage 269:119880, https://doi.org/10.1016/j.neuroimage.2023.119880
- Acknowledgement: Data were provided (in part) by the Radboud University, Nijmegen, The Netherlands.
- Licence: Distributed under Creative Commons Attribution-ShareAlike 4.0 International (CC-BY-SA-4.0; full text in `LICENSE`), matching `LICENSE.txt` of the source Radboud Data Repository release.
- Ethics approval: Research Ethics Committee (REC) of the Faculty of Science of the Radboud University (REC21012).
- Changes made for BIDS 1.10 validation and privacy compliance ({today}):
  1. Fixed JSON syntax/field names in `dataset_description.json` (missing comma, string `HowToAcknowledge`, `License` set to `CC-BY-SA-4.0`, `BIDSVersion` 1.10.0, added `SourceDatasets` and `GeneratedBy`).
  2. Normalized `short_channel` column values from `True`/`False` to lowercase `true`/`false` across all {len(ch_files)} `*_channels.tsv` files (matching `ShortChannelCount: 24`).
  3. Deduplicated repeated rows in `sub-*_scans.tsv` ({scan_before} -> {scan_after} unique scan rows across {len(scan_files)} files; de-identified `1920-01-01` timestamps preserved).
  4. Updated `participants.json` (`haircolor` and `skincolor` levels to match exact spellings in `participants.tsv`), `events.json` (removed single-example `Levels` enum on `shown_stimulus`), and `.bidsignore` (added `phenotype/practicelogbook.json` alongside `phenotype/practicelogbook.tsv`).
  5. Updated `/nirs/metaDataTags` in all {len(snirf_files)} SNIRF files (`SubjectID` set to BIDS label; `MeasurementDate` reduced to `YYYY-MM-01`). All signal arrays (`dataTimeSeries`), time vectors, 3D optode coordinates, and events are byte-for-byte unchanged.
  6. Omitted `optode_layout.pdf` (47.9 MB schematic) and `stimuli/*.m` (MATLAB presentation scripts containing local author directory paths); both remain available at https://doi.org/10.34973/vesb-mh30.
- Known upstream data notes:
  - `sub-10` is flagged `included=0` in `participants.tsv` (`more than half of the channels with SCI < 0.7`) and kept as released.
  - In `sub-69`, short-channel pair `S21_D9` has identical source and detector coordinates (zero distance) as released.
"""
    (out_bids / "README").write_text(orig_readme + nemar_note, encoding="utf-8")

    orig_changes = (out_bids / "CHANGES").read_text(encoding="utf-8").replace("\r\n", "\n")
    new_changes = (
        f"1.0.0 {today}\n"
        "\t- Initial NEMAR BIDS-NIRS mirror of https://doi.org/10.34973/vesb-mh30 under CC-BY-SA-4.0.\n"
        "\t- Fixed BIDS 1.10 validation issues (dataset_description.json syntax/keys, lowercase short_channel\n"
        "\t  booleans, deduplicated scans.tsv rows, participants.json/events.json/.bidsignore) and\n"
        "\t  de-identified SNIRF metaDataTags without modifying signal data.\n\n"
        + orig_changes
    )
    (out_bids / "CHANGES").write_text(new_changes, encoding="utf-8")

    # Copy this preparation script into code/
    code_dir = out_bids / "code"
    code_dir.mkdir(exist_ok=True)
    shutil.copy2(Path(__file__).resolve(), code_dir / Path(__file__).name)

    print(
        f"Prepared {out_bids}: {len(snirf_files)} SNIRF sanitized, "
        f"{total_ch_fixed} short_channel values normalized across {len(ch_files)} files, "
        f"scans.tsv deduped {scan_before}->{scan_after}"
    )


def verify_mne(out_bids: Path) -> None:
    import mne

    snirfs = sorted(out_bids.rglob("*.snirf"))
    for sf in snirfs:
        raw = mne.io.read_raw_snirf(sf, preload=False, verbose="ERROR")
        assert len(raw.ch_names) == 72, f"{sf.name}: expected 72 ch, got {len(raw.ch_names)}"
    print(f"MNE verification PASSED: {len(snirfs)}/{len(snirfs)} SNIRF files open cleanly (72 ch each)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extracted", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--verify-mne", action="store_true")
    args = ap.parse_args()
    prepare(args.extracted, args.out)
    if args.verify_mne:
        verify_mne(args.out)


if __name__ == "__main__":
    main()
