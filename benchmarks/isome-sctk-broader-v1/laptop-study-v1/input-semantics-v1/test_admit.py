import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import admit

ROOT=Path(__file__).resolve().parent


class AdmissionTests(unittest.TestCase):
    def fixture(self,folder,body):
        spectrum=folder/"input.dat";spectrum.write_text(body)
        data={"schema_version":1,"source_url":"https://example.org/declared-source",
              "normalization":"lambda=2 integral alpha2F(Omega)/Omega dOmega; amplitude unchanged",
              "negative_policy":"reject","format":"qe-ry","energy_unit":"Ry",
              "spectrum":"input.dat","sha256":hashlib.sha256(spectrum.read_bytes()).hexdigest()}
        manifest=folder/"manifest.json";manifest.write_text(json.dumps(data))
        return manifest,data

    def test_not_material_whitelisted(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest,_=self.fixture(Path(directory),"# Frequency[Ry], a2F\n.001 0\n.002 1\n")
            result=admit.admit(manifest)
            self.assertEqual(result["rows"],2)
            self.assertEqual(result["amplitude_conversion_factor"],1)

    def test_declared_contract_refusals(self):
        for change in ({"schema_version":0},{"schema_version":True},{"energy_unit":"eV"},
                       {"normalization":None},{"sha256":"0"*64},{"negative_policy":None}):
            with self.subTest(change=change),tempfile.TemporaryDirectory() as directory:
                manifest,data=self.fixture(Path(directory),"# Frequency[Ry], a2F\n.001 0\n.002 1\n")
                data.update(change);manifest.write_text(json.dumps(data))
                with self.assertRaises((ValueError,KeyError)): admit.admit(manifest)

    def test_numeric_refusals(self):
        for rows in (".001 1\n.001 2\n",".001 NaN\n.002 1\n","0 1\n.002 1\n",
                     ".001 -1\n.002 1\n","1e307 1\n1e308 1\n",".001\n.002 1\n"):
            with self.subTest(rows=rows),tempfile.TemporaryDirectory() as directory:
                manifest,_=self.fixture(Path(directory),"# Frequency[Ry], a2F\n"+rows)
                with self.assertRaises(ValueError): admit.admit(manifest)

    def test_known_public_inputs_and_new_producer(self):
        for name,manifest in json.loads((ROOT/"EVALUATION_INPUTS.json").read_text()).items():
            with self.subTest(name=name):
                result=admit.admit(ROOT/manifest)
                self.assertEqual(result["rows"],1000 if name=="TiN" else 100)
                self.assertEqual(result["negative_ordinates_clipped"],1 if name=="SOC-Pb" else 0)

    def test_column_order_is_required(self):
        for header,fmt,unit in (("# DOS[Ry], Frequency[Ry], a2F","qe-ry","Ry"),
                                ("# a^2F E (THz) PhDOS (st/THz)","ke-thz","THz")):
            with self.subTest(header=header),tempfile.TemporaryDirectory() as directory:
                manifest,data=self.fixture(Path(directory),header+"\n.001 0\n.002 1\n")
                data.update(format=fmt,energy_unit=unit);manifest.write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError,"Header contradicts"):
                    admit.admit(manifest)

    def test_unused_columns_do_not_change_selected_spectrum(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest,_=self.fixture(Path(directory),"# Frequency[Ry], a2F, DOS\n.001 0 NaN\n.002 1 unused\n")
            self.assertEqual(admit.admit(manifest)["rows"],2)


if __name__=="__main__": unittest.main()
