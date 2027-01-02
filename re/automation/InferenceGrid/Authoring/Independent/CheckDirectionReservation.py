# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

"""Exercise busy release with the real charge and ledger, without a desktop."""
from contextlib import closing
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
# The Windows process identity provider is unavailable on offline test hosts.
with patch.dict(sys.modules, {"ApplicationWorkers.WindowsIdentity": unittest.mock.Mock()}):
    import DirectionFixtureDispatch as Fixture
from CaptureTools.Catalogue.SolidWorks.SolidRecovery import ORACLE_BUSY, SolidRecovery


# The retry must use the same persistent budget and output guards as the dispatcher.
class ReservationTests(unittest.TestCase):
    # Each case needs a fresh owner ledger and private output.
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()
        self.output = root / "Output"
        self.claims = root / "ProgressCapture"
        self.output.mkdir()
        self.claims.mkdir()
        config = root / "Settings.json"
        config.write_bytes(Fixture.Owned.Record({"direction_claims": str(self.claims)}))
        self.raw = b"direction plan"
        self.profile = dict(config=str(config), sha256=Fixture.Owned.Pin(config),
                            split_sha256="a"*64, plan_sha256=Fixture.sha(self.raw),
                            directory=str(self.output))
        self.ledger = Fixture.Ledger(self.claims)
        self.admission = self.charge()
        self.pin = Fixture.sha(Fixture.Owned.Record(self.admission))
        self.audit = self.claims / ("BusyDirection-" + self.pin + ".sqlite3")

    # Only the Windows process identity is replaced for offline charging.
    def charge(self):
        scope = None, None, None, self.output, self.claims, "revision"
        with patch.object(Fixture.Owned, "process_start", return_value=1234):
            return Fixture.Owned.Charge(self.profile, "snapshot", Fixture.sha(self.raw),
                                        self.raw, scope, fixture=Fixture)

    # Exit 73 is the only supported refusal before launch.
    def release(self):
        with closing(Fixture.Owned.OwnerDb(self.ledger)) as db:
            Fixture.RefusedBeforeLaunch(db, SolidRecovery(ORACLE_BUSY, "busy"), self.profile,
                                        self.output, self.claims, self.admission)

    # A fresh charge proves the output is usable after archival.
    def test_release_and_retry(self):
        self.release()
        self.assertFalse(any(self.output.iterdir()))
        self.assertFalse(self.ledger.exists())
        with closing(Fixture.Owned.OwnerDb(self.audit, read_only=True)) as audit:
            self.assertEqual(audit.execute("SELECT status FROM phases").fetchall(),
                             [("busy_before_launch",)])
        self.assertEqual(self.charge(), self.admission)

    # The launcher opens both logs before it attempts the desktop mutex.
    def test_launcher_logs_retained(self):
        for suffix in (".log", ".stderr.log"):
            (self.output / (Fixture.PHASES[0]+suffix)).write_bytes(suffix.encode())
        original = {p.name:p.read_bytes() for p in self.output.iterdir()}
        self.release()
        self.assertFalse(any(self.output.iterdir()))
        for name, data in original.items():
            (saved,) = self.claims.rglob(name)
            self.assertEqual(saved.read_bytes(), data)

    # Unexpected or altered evidence invalidates a busy release.
    def test_ambiguous_output_keeps_charge(self):
        for name in (Fixture.ADMISSION, Fixture.REQUEST, "unrelated.txt",
                     "direction-author-native.json", "Stop.json"):
            with self.subTest(name=name):
                path = self.output / name
                original = path.read_bytes() if path.exists() else None
                path.write_bytes(b"unexpected")
                self.release()
                self.assertEqual(path.read_bytes(), b"unexpected")
                self.assertTrue(self.ledger.is_file())
                self.assertFalse(self.audit.exists())
                if original is None:
                    path.unlink()
                else:
                    path.write_bytes(original)


    # A claim is irreversible even when the owner process reports a busy refusal.
    def test_existing_claim(self):
        claim = Fixture.split_claim(self.profile)
        claim.write_bytes(b"claimed")
        self.release()
        self.assertTrue(self.ledger.is_file())
        self.assertEqual(claim.read_bytes(), b"claimed")
        self.assertEqual((self.output / Fixture.REQUEST).read_bytes(), self.raw)

    # A previous audit must never be replaced by a failed second attempt.
    def test_existing_audit(self):
        self.audit.write_bytes(b"prior audit")
        with self.assertRaisesRegex(ValueError, "existing busy audit"):
            self.release()
        self.assertEqual(self.audit.read_bytes(), b"prior audit")
        self.assertTrue(self.ledger.is_file())
        self.assertEqual((self.output / Fixture.REQUEST).read_bytes(), self.raw)

    # Matching request bytes do not prove exclusive ownership of a linked file.
    def test_linked_plan(self):
        link = self.claims / "linked"
        link.hardlink_to(self.output / Fixture.REQUEST)
        with self.assertRaisesRegex(ValueError, "redirected"):
            self.release()
        self.assertEqual(link.read_bytes(), self.raw)
        self.assertTrue(self.ledger.is_file())
        self.assertFalse(self.audit.exists())

    # A committed launch blocks recovery even before the first receipt arrives.
    def test_started_phase(self):
        with closing(Fixture.Owned.OwnerDb(self.ledger)) as db:
            db.execute("UPDATE phases SET status='running'")
        with self.assertRaisesRegex(ValueError, "uncertain"):
            self.release()
        self.assertTrue(self.ledger.is_file())
        self.assertEqual((self.output / Fixture.REQUEST).read_bytes(), self.raw)


if __name__ == "__main__":
    unittest.main()
