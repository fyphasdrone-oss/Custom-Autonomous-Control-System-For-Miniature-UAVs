# SPNN simulation on a Jetson Nano

Python simulator for PID / LQG / PID+SPNN / LQG+SPNN path tracking. Everything runs on the CPU (the arrays are small, a GPU would not help).

## 1. Check your system
```
cat /etc/nv_tegra_release        # JetPack / L4T version
python3 --version                # Jetson Nano with JetPack 4.x: Python 3.6
```
These files are written to run on Python 3.6 and newer.

## 2. Install the packages (once)
```
sudo apt update
sudo apt install -y python3-pip python3-numpy python3-scipy python3-pandas python3-matplotlib python3-sklearn libopenblas-dev libopenmpi-dev libomp-dev
```
**PyTorch** must be NVIDIA's Jetson build (the normal pip version does not work on the Nano). For JetPack 4.x with Python 3.6, NVIDIA provides
PyTorch 1.10.0 (the last release for Python 3.6). Take the exact wheel link from NVIDIA's page "PyTorch for Jetson"
(forums.developer.nvidia.com/t/pytorch-for-jetson/72048), then:
```
wget <link-from-that-page> -O torch-1.10.0-cp36-cp36m-linux_aarch64.whl
pip3 install Cython "numpy<1.20"
pip3 install torch-1.10.0-cp36-cp36m-linux_aarch64.whl
python3 -c "import torch; print(torch.__version__)"
```
On a newer Jetson (JetPack 5/6, Python 3.8+) use the matching wheel on the same page. If `pip3 install` of scipy/pandas/scikit-learn is needed instead of apt, expect a very long build on the Nano: prefer the apt packages above.

## 3. Run (from this folder)
```
python3 run_python_pipeline.py     # tune Gamma, evaluate, stress test, adaptation demo   (first run also tunes PID and LQG)
python3 effect_sizes.py            # effect sizes with confidence intervals
python3 ablation_basis.py          # basis ablation (add --base LQG for the LQG version)
python3 spnn_vs_disturbance.py gust
python3 make_latex_tables.py       # LaTeX tables from the CSV files
```
No `plant_lag.json` is included, so the simulator uses its default plant (velocity-loop lag 0.1 s), the same one used for the main results.
`params.json` and `gamma.json` are created by the first run.

## 4. Speed
The Nano is much slower than a laptop. The stress test (3 scenario types x 3000 runs x 4 controllers) took only a few minutes on a laptop; expect it to be many times longer here.
To get a quick check first, open `stress_test.py` and change `TOTAL, BATCH = 3000, 500` to `TOTAL, BATCH = 500, 250`.
Set `export OMP_NUM_THREADS=4` and run `sudo nvpmodel -m 0` and `sudo jetson_clocks` for maximum speed. Use a good power supply and cooling.
If the board runs out of memory, add swap or lower BATCH.

## 5. What each file does
| File | Purpose |
|---|---|
| `path.py` | Mission path |
| `sim.py` | 3-axis simulator (lag, drag, mass change, gusts, noise) |
| `controllers.py` | PID, LQG and the SPNN compensator |
| `lqg_design.py` | LQG design |
| `build.py` | Builds the four controllers |
| `tune_gamma.py` | Chooses the adaptation rate |
| `evaluate.py` | 100-run evaluation and plots |
| `stress_test.py` | Thousands of runs, win rates, clustering |
| `effect_sizes.py`, `ablation_basis.py`, `spnn_vs_disturbance.py`, `adaptation_demo.py` | Analyses and figures |
| `run_python_pipeline.py` | Runs the main steps in order |
| `make_latex_tables.py` | CSV to LaTeX tables |
