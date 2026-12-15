"""Offline reproductions of download failures."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import dataset_recovery as recovery


class DatasetRecoveryTests(unittest.TestCase):
    def test_physionet_versioned_directories_are_visible_to_readers(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for study, prefix, leaf in [
                ("Detti2020Eeg", "siena-scalp-eeg/1.0.0", "PN00"),
                ("Alvarez2022Haaglanden", "hmc-sleep-staging/1.1", "recordings"),
            ]:
                source = folder / prefix / leaf
                source.mkdir(parents=True)
                for _ in range(2):
                    recovery.link_physionet(study, folder)
                    self.assertTrue((folder / leaf).samefile(source))

    def test_missing_subject_rebuilds_index_and_does_not_weaken_counts(self):
        from neuralfetch.studies.moabb2025 import Kojima2024ReplicationB

        def download(study, overwrite=False):
            study.path.mkdir(exist_ok=True)
            runs = 180 if overwrite else 168
            rows = [f"{i // 12},0,{i % 12}\n" for i in range(runs)]
            (study.path / "timelines.csv").write_text("subject,session,run\n" + "".join(rows))

        with tempfile.TemporaryDirectory() as tmp:
            source = {"name": "Kojima2024ReplicationB", "path": tmp}
            config = {"data": {"study": {"source": source}}}
            with patch.object(Kojima2024ReplicationB, "download", download), patch("time.sleep") as sleep:
                recovery.download_dataset(config)
                sleep.assert_called_once()
            with patch.object(Kojima2024ReplicationB, "download", lambda self, **kw: download(self)), patch("time.sleep"):
                with self.assertRaises(recovery.IncompleteDownload):
                    recovery.download_dataset(config)
