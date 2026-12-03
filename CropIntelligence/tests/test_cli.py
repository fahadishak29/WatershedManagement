import subprocess
import sys
import json

def run_cli(*args):
    cmd = [sys.executable, "-m", "crop_intelligence.cli"] + list(args)
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return res

def test_cli_catalog():
    res = run_cli("catalog", "--json")
    assert res.returncode == 0
    data = json.loads(res.stdout)
    assert len(data) >= 13

def test_cli_caution():
    res = run_cli("caution", "--json")
    assert res.returncode == 0
    data = json.loads(res.stdout)
    assert len(data) >= 3

def test_cli_evaluate():
    res = run_cli("evaluate", "--water-stress", "70", "--tds", "600", "--slope", "4.0", "--json")
    assert res.returncode == 0
    data = json.loads(res.stdout)
    assert data["water_summary"]["water_stress_score"] == 70.0
    assert len(data["recommended_crops"]) >= 13

def test_cli_mws():
    res = run_cli("mws", "4D4F2m3", "--json")
    assert res.returncode == 0
    data = json.loads(res.stdout)
    assert data["MWS"] == "4D4F2m3"
