import subprocess, sys, os
def run(*a): return subprocess.run([sys.executable, *a], capture_output=True, text=True, cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def test_end_to_end(tmp_path):
    assert run("gen_synthetic.py").returncode == 0
    r = run("run_analysis.py", "--trades", "data/trades_BTC.csv", "--market", "data/market_state_BTC.csv", "--out", str(tmp_path))
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "report.md").exists()
    r = run("run_tuning.py", "--grid", "data/grid_results.csv", "--out", str(tmp_path))
    assert r.returncode == 0, r.stderr
