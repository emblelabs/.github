"""Synthetic data only. Run directly with Python 3.9 or newer."""
import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from audit import audit

ROOT=Path(__file__).resolve().parents[1]
SAMPLE=ROOT/'examples'


class TestHandover(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.folder=Path(td.name)
        for f in (SAMPLE/'checked').glob('*.csv'):
            (self.folder/f.name).write_bytes(f.read_bytes())

    def replace(self,name,old,new):
        path=self.folder/(name+'.csv')
        data=path.read_text()
        self.assertIn(old,data)
        path.write_text(data.replace(old,new,1))

    def reasons(self):
        return [r[2] for r in audit(self.folder)[0]]

    def test_sample(self):
        rows, calls, tasks, calendar = audit(SAMPLE)
        with (SAMPLE/'expected.csv').open() as f:
            expected=list(csv.reader(f))[1:]
        self.assertEqual((8,5,4,13,8),(calls,tasks,calendar,len(rows),len(set(r[0] for r in rows))))
        self.assertEqual(rows,[tuple(r) for r in expected])

    def test_open_failed_before_deadline(self):
        self.assertEqual(audit(self.folder),([],8,5,4))
        self.assertEqual((SAMPLE/'calls.csv').read_bytes(),(self.folder/'calls.csv').read_bytes())

    def test_changed_due_does_not_hide_breach(self):
        self.replace('tasks','15:45,closed,reached,15:42','16:05,open,failed,')
        self.assertCountEqual(self.reasons(),['due_mismatch','overdue_unreached'])

    def test_late_acceptance_after_contact(self):
        self.replace('tasks','15:15','15:47')
        self.assertCountEqual(self.reasons(),['accepted_late','accepted_after_contact'])

    def test_repeated_task(self):
        self.replace('tasks','T003,C003','T002,C002')
        self.assertCountEqual(self.reasons(),['multiple_tasks','reused_task_id','reused_task_id',
                                              'missing_task','due_mismatch'])

    def test_calendar_orphan_and_reused_event(self):
        self.replace('calendar','E007,C007','E004,C099')
        self.assertCountEqual(self.reasons(),['missing_event','reused_event_id','reused_event_id','orphan_event'])

    def test_unpromised_event_and_task(self):
        self.replace('tasks','T003,C003','T003,C005')
        self.replace('calendar','E006,C006','E006,C002')
        self.assertCountEqual(self.reasons(),['unpromised_event','unpromised_task','missing_event','missing_task'])

    def test_blank_owner_late_contact(self):
        self.replace('tasks','D01,15:15',',')
        self.replace('tasks','15:42','15:46')
        self.assertCountEqual(self.reasons(),['no_accepted_owner','reached_late'])

    def test_closed_with_no_contact(self):
        self.replace('tasks','open,none','closed,none')
        self.assertEqual(self.reasons(),['closed_without_contact'])

    def test_deadline_boundary(self):
        self.replace('tasks','16:15','16:00')
        self.replace('calls','16:15','16:00')
        self.assertEqual(self.reasons(),[])

    def test_reject_duplicate_commitment(self):
        self.replace('calls','C003','C002')
        with self.assertRaises(ValueError):
            audit(self.folder)

    def test_invalid_fields(self):
        p=self.folder/'tasks.csv'
        original=p.read_bytes()
        for old,new in [('D01','not-a-desk'),('15:15','16:01'),('15:15','24:00'),
                        ('15:15','15:60'),('15:42',''),('T001','=1+2'),('T001','T001,extra')]:
            with self.subTest(value=new):
                p.write_bytes(original)
                self.replace('tasks',old,new)
                with self.assertRaises(ValueError):
                    audit(self.folder)

    def test_fail_without_partial_output(self):
        self.replace('calendar','E006','invalid-private-value')
        p=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/audit.py'),str(self.folder)],capture_output=True)
        self.assertEqual(p.returncode,2)
        self.assertEqual(p.stdout,b'')
        self.assertNotIn(b'invalid-private-value',p.stderr)

    def test_missing_calendar(self):
        (self.folder/'calendar.csv').unlink()
        with self.assertRaises(ValueError):
            audit(self.folder)


if __name__=='__main__':
    unittest.main()
