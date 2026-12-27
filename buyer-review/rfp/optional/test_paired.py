"""Test the supplier exercise without contacting a supplier."""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile

import paired


class TrialTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.packet = self.root / 'new trial'
        paired.run_tool('prepare', self.packet, '--seed', '44')
        self.reply = self.root / 'first provider'
        expected = json.loads((self.packet / 'evaluator.json').read_text())['expected']
        for case in paired.CASES:
            folder = self.reply / case
            folder.mkdir(parents=True)
            with (folder / 'snapshots.csv').open('w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['step','type','visit_id','appointment_utc'])
                for step, rows in expected[case].items():
                    for kind in paired.KINDS:
                        writer.writerows([step,kind,*r] for r in rows[::-1])
        self.first = self.reply / 'case-1/snapshots.csv'

    def score(self, code):
        p = subprocess.run([sys.executable, '-B', paired.TRIAL, 'score', '--require-match',
                            self.packet, self.reply], text=True, capture_output=True)
        self.assertEqual(p.returncode, code, p.stderr)
        rows = list(csv.DictReader(io.StringIO(p.stdout)))
        if code == 2:
            self.assertEqual(rows, [])
            return
        self.assertEqual(len(rows),12)
        self.assertIn('HOLD' if code else '12/12 matched',p.stderr)
        return [r['verdict'] for r in rows]

    def test_zip_is_just_the_supplier_inputs(self):
        with zipfile.ZipFile(self.packet/'supplier.zip') as z:
            files = ['brief.md']+[c+'/'+n+'.csv' for c in paired.CASES
                                 for n in ['start','requests','snapshots']]
            self.assertCountEqual(z.namelist(),files)
            for name in files:
                self.assertEqual(z.read(name),(self.packet/'supplier'/name).read_bytes())
            for case in paired.CASES:
                self.assertEqual(len(z.read(case+'/snapshots.csv').splitlines()),1)
        with self.assertRaises(RuntimeError):
            paired.run_tool('prepare',self.packet)
        self.assertEqual(self.score(0),['MATCH']*12)

    def test_duplicates_and_missing_records_count_separately(self):
        lines = self.first.read_text().splitlines()
        lines = [r for r in lines if not r.startswith('B,reminder,')]
        self.first.write_text('\n'.join(lines+[lines[1]])+'\n')
        result = self.score(1)
        self.assertEqual(result.count('FAIL'),1)
        self.assertEqual(result.count('UNKNOWN'),1)

    def test_explicit_empty_is_evidence_and_bad_id_is_unknown(self):
        self.first.write_text('step,type,visit_id,appointment_utc\nA,visit,EMPTY,\nA,reminder,=1,invalid\n')
        self.assertEqual(self.score(1),['FAIL']+['UNKNOWN']*5+['MATCH']*6)

    def test_missing_case_does_not_get_credit(self):
        self.first.unlink()
        self.assertEqual(self.score(1), ['UNKNOWN']*6+['MATCH']*6)

    def test_modified_input_stops_scoring(self):
        (self.packet/'supplier/case-1/requests.csv').write_text('changed')
        self.score(2)

    def test_key_from_different_seed_stops_scoring(self):
        p=self.packet/'evaluator.json'
        data=json.loads(p.read_text())
        data['seed']+=1
        p.write_text(json.dumps(data))
        self.score(2)


if __name__ == '__main__':
    unittest.main()
