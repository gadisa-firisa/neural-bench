"""Compatibility fixes for neuralfetch 0.5 data staging in private worker scratch."""
import csv
import os
from pathlib import Path
import time
from urllib.error import URLError

from requests.exceptions import RequestException


ACCESS = {
    "Duan2026OmniIeegHfo": "Omni-iEEG deposit plus author-provided derivatives/extra annotations",
    "Schoffelen2019TwoRest": "Manually staged MOUS dataset",
    "Mokienko2026Eeg": "NITRC archive requires interactive verification",
    "Poldrack2016Phenome": "Precomputed derivatives/fmriprep-24.1.1 required by task",
    "Shin2017OpenFnirs": "Explicit Shin2017 licence acceptance required",
    "Chen2023Large": "Synapse credentials required",
}


def access_requirements(studies):
    missing = []
    for name in studies:
        if name == "Shin2017OpenFnirs" and os.getenv("SHIN2017_ACCEPT_LICENCE", "").lower() in ("1", "true", "yes"):
            continue
        if name == "Mokienko2026Eeg" and os.getenv("MOKIENKO_BIDS_DIR"):
            continue
        if name == "Chen2023Large" and os.getenv("NEURALFETCH_SYNAPSE_TOKEN"):
            continue
        if name in ACCESS:
            missing.append(ACCESS[name])
    return missing


def link_physionet(name, folder):
    # The downloader preserves the release prefix. These two readers omit it.
    if name == "Detti2020Eeg":
        sources = sorted((folder / "siena-scalp-eeg/1.0.0").glob("PN*"))
    elif name == "Alvarez2022Haaglanden":
        sources = [folder / "hmc-sleep-staging/1.1/recordings"]
    else:
        return
    if not sources:
        raise FileNotFoundError(f"No subject directories in {folder}")
    for source in sources:
        if not source.is_dir():
            raise FileNotFoundError(source)
        target = folder / source.name
        if not target.exists():
            target.symlink_to(source.relative_to(folder), target_is_directory=True)


class IncompleteDownload(RuntimeError):
    pass


def download_source(study, name, attempt):
    folder = study.path / "download"
    if name == "Mokienko2026Eeg" and os.getenv("MOKIENKO_BIDS_DIR"):
        import shutil
        source = Path(os.environ["MOKIENKO_BIDS_DIR"])
        recordings = list(source.glob("sub-*/ses-*/nirs/*.snirf"))
        if not (source / "participants.tsv").is_file() or len(recordings) != study._info.num_timelines:
            raise IncompleteDownload("Expected participants.tsv and 69 Mokienko fNIRS recordings")
        destination = study._bids_root()
        if source.resolve() != destination.resolve():
            shutil.copytree(source, destination, dirs_exist_ok=True)
    if name == "Rathee2021Magnetoencephalography" and not (folder / "MEG_BIDS").exists():
        # Figshare's neuralfetch 0.5 client buffers the 52 GB response in RAM.
        # Stream the published file and verify it before the study extracts it.
        from neuralfetch.download import download_file
        download_file(
            "https://api.figshare.com/v2/file/download/26723708",
            folder / "MEG_BIDS.zip",
            file_hash="md5:153c190d19a633cad92e6f94a0abc00a",
            show_progress=False,
        )
    if name == "Romani2025Brainform" and not study._bids_root().exists():
        from neuralfetch.download import Zenodo
        Zenodo(study=name, record_id="17225966", dset_dir=study.path,
               folder="download/MNE-RomaniBF2025ERP-data", include=["BIDS.zip"]).download(
                   overwrite=attempt > 0)
    # MOABB can save an incomplete timelines.csv after a subject request fails.
    check_counts = name in {"Kojima2024ReplicationB", "Korczowski2019BrainBi2014A",
                            "Cattan2019Dataset", "Romani2025Brainform",
                            "Kappenman2021ErpN400", "Kappenman2021ErpN170",
                            "Korczowski2019BrainBi2014B"}
    study.download(overwrite=check_counts and attempt > 0)
    link_physionet(name, folder)
    if check_counts:
        with (study.path / "timelines.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        observed = (len(rows), len({r["subject"] for r in rows}))
        expected = (study._info.num_timelines, study._info.num_subjects)
        if observed != expected:
            raise IncompleteDownload(f"{name}: timelines and subjects {observed}, expected {expected}")


def download_dataset(config):
    import neuralset as ns
    from neuralbench.experiment_config import source_studies

    for source in source_studies(config["data"]["study"]["source"]):
        name = source["name"]
        study = ns.Study(**{**source, "path": Path(source["path"]) / name})
        study.path.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(3):
            try:
                download_source(study, name, attempt)
                break
            except (IncompleteDownload, RequestException, URLError, TimeoutError, ConnectionError) as error:
                if attempt == 2:
                    raise
                print(f"Retrying {name} after {error}", flush=True)
                time.sleep(10 * (attempt + 1))
