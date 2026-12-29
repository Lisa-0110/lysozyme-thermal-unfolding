# Thermal Unfolding of Lysozyme
### A comparative biophysical analysis in Python

**Independent research portfolio project | Reanalysis of published experimental data**

This project investigates how native hen egg-white lysozyme and lysozyme recovered after silica encapsulation respond to heating. It combines circular dichroism (CD), differential scanning calorimetry (DSC) and thermogravimetric analysis with mass spectrometry (TGA/MS). The emphasis is on reproducible data processing, measurement quality, sensitivity to preprocessing and scientifically defensible interpretation.

**Main finding:** the exploratory CD midpoint is lower after release from silica (−1.12 °C), whereas the matched solution DSC peak is close to the native peak. The powder TGA/MS results provide additional context about volatile release, but do not establish quantitative water content or a causal hydration effect on protein stability.

## 1. Data and research question

Can temperature-dependent structural and thermal signals support similar unfolding behavior before and after silica encapsulation? How robust are the observed transition metrics to analytical choices?

The measurements come from the public University of Bath Research Data Archive, not from new laboratory experiments performed for this project.

- Doekhie et al. (2020), research dataset: [DOI 10.15125/BATH-00895](https://doi.org/10.15125/BATH-00895). Original data are licensed **CC BY 4.0**.
- Associated article: [DOI 10.1039/D0RA06412B](https://doi.org/10.1039/D0RA06412B).
- Hydration background: Phan-Xuan et al. (2021), [DOI 10.1016/j.bbrep.2021.101184](https://doi.org/10.1016/j.bbrep.2021.101184).

| Measurement | Data examined | Observable |
|---|---|---|
| CD | Six temperature ramps, four buffer spectra; 185–260 nm, 60–80 °C | CD signal at 222 nm, sensitive to secondary structure |
| DSC | Ten workbook sheets inventoried; six selected solution traces | Heat-flow peak after subtraction of workbook baseline |
| TGA/MS | Two powder conditions | Relative mass loss versus temperature; raw ion current at m/z 18 versus time |

The CD/DSC solution comparisons and TGA/MS powder comparisons are distinct experimental systems. No neutron-scattering measurements or controlled hydration series are analyzed here.

## 2. Circular dichroism: quality control and preprocessing

The raw exports contain 9,576 CD measurements across six ramps, of which 126 observations at 222 nm are used for the exploratory comparison. Each condition contains three recorded runs.

![Raw CD traces](results/cd_raw_222nm.png)

All six files carry a detector high-voltage (HV) warning. The separate HV channel contains values around 225–241 V, but the warning cannot be resolved from the exported records alone. The native run 003 has an anomalous constant SE channel value of 32801.6, and released run 001 has a markedly lower absolute signal and absorbance than the other released runs. Concentration, optical factors and instrument settings cannot be disentangled from these records.

Four buffer spectra were identified. At 222 nm their mean signal is −0.52669075 in the unverified instrument units. A run- and temperature-matched blank cannot be established. Subtracting the mean is an **exploratory offset correction**, not a validated background correction.

Each curve is also scaled to its mean at 60–62 °C (0) and 78–80 °C (1):

```text
scaled(T) = (CD(T) − mean(CD_low)) / (mean(CD_high) − mean(CD_low))
```

A constant subtraction cancels algebraically under this transformation. Repeating the analysis with each available blank confirms numerical invariance (maximum deviation ≈ 6.1 × 10⁻¹⁶). The scaled signal is not a calibrated unfolded fraction; these temperature windows are not established native/unfolded plateaus.

![CD normalization and endpoint scaling](results/cd_normalized_222nm.png)

## 3. Apparent transition midpoint (CD)

The descriptive T50 is obtained by linear interpolation at the ascending 0.5 crossing of the endpoint-scaled CD trace. The primary method uses three points at each endpoint; one- and five-point windows assess sensitivity to the normalization choice.

![CD midpoint estimates](results/cd_midpoints_222nm.png)

| Condition | Run-wise T50 (°C) | Mean ± sample SD (°C) |
|---|---|---:|
| Native | 71.62, 72.36, 72.30 | 72.09 ± 0.41 |
| Released | 70.49, 71.00, 71.41 | 70.97 ± 0.46 |
| Native excluding flagged run 003 (sensitivity only) | 71.62, 72.36 | 71.99 ± 0.52 |

The released-minus-native difference is **−1.12 °C**; excluding the flagged native run as a sensitivity check gives −1.02 °C. All six runs are retained in the primary result. SD describes run-to-run variation, not independently established biological variability. Horizontal lines in the figure indicate the range across endpoint-window choices, not confidence intervals. The detector warnings and incomplete baseline information preclude a definitive thermodynamic Tm or significance claim.

## 4. Differential scanning calorimetry (DSC)

The solution heat-flow traces were reconstructed using the workbook-supplied baselines. Peak temperatures are sampled maxima of baseline minus heat flow in the 60–85 °C window. An alternative linear baseline from flanking temperature intervals tests sensitivity.

![Solution DSC peaks](results/dsc_solution_peaks.png)

| Trace | Workbook-baseline peak (°C) | Alternative baseline (°C) |
|---|---:|---:|
| Native 1 | 72.99 | 73.26 |
| Native 2 | 72.97 | 72.97 |
| Native 3 | 72.97 | 73.24 |
| Released 1:20 | 73.29 | 73.03 |
| Released 1:50 | 73.02 | 72.76 |
| Released 1:100 | 72.77 | 72.77 |

The mean sampled native peak is 72.98 °C; the selected released 1:50 trace peaks at 73.02 °C. Their difference (+0.04 °C) is smaller than the approximate temperature sampling interval. Native 2 and 3 share acquisition metadata and a temperature grid but have different sensor channels. The three release ratios represent different conditions, not replicates. Peak heights are not directly comparable without valid mass/concentration normalization.

The CD and DSC analyses use different observables and transition definitions. Consequently, the exploratory CD shift cannot be interpreted alone as proof that released lysozyme has lower thermodynamic stability.

## 5. Powder thermogravimetry and mass spectrometry

Mass is normalized to the first recorded mass in each raw TGA trace. The ENS export's stated initial mass is inconsistent with its first recorded mass, making that explicit normalization convention important.

![Powder TGA and raw MS channel](results/tga_ms_exploratory.png)

| Powder condition | Relative mass loss near 180 °C |
|---|---:|
| Ensilicated lysozyme | 4.57% |
| Lyophilised lysozyme | 6.10% |

The raw m/z 18 channel is consistent with water release and shows a prominent signal around 30–33 minutes, particularly in the lyophilised sample. However, the MS signal is not quantitatively calibrated or aligned with TGA temperature in this analysis. The relative mass loss includes any volatile species and depends on powder composition; the silica matrix changes the denominator. The difference of 1.53 percentage points is therefore **not** an estimate of extra retained water.

## 6. Conclusion and future work

The independent reanalysis finds that both solution conditions undergo temperature-dependent changes over the investigated range. The endpoint-scaled CD curves suggest a small apparent midpoint shift after release, while DSC sampled peaks show close thermal-transition temperatures. Different observables, preprocessing choices and unresolved quality flags limit mechanistic interpretation. The powder observations motivate further hydration studies without quantifying a causal effect.

A stronger follow-up would use verified instrument settings and run-matched blanks, confirmed independent replicates, concentration-normalized structural and calorimetric measurements, wider temperature baselines, controlled hydration series, and calibrated, temperature-aligned TGA/MS. Physical unfolding models and equilibrium melting temperatures should only be reported when their assumptions are supported.

## 7. Reproduce the analysis

The repository includes Python scripts, derived CSV tables and figures. The original source archive is not redistributed in the GitHub package; obtain it from the attributed dataset.

From the project directory (macOS/Linux):

```bash
mkdir -p data
curl -L --fail 'https://researchdata.bath.ac.uk/895/1/Data%20Archive.zip' -o data/bath_data.zip
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_all.py
python verify_results.py
```

On Windows use PowerShell and activate with `.venv\Scripts\Activate.ps1`; download the original ZIP from the link above if curl is unavailable. The raw archive must remain intact at `data/bath_data.zip`.

The SHA-256 digest of the analyzed original ZIP is:

```text
276f4fa50947496891b4937ef1a25ac6fb0e8df81f2db6613bed2e89ba7ce823
```

The analysis was run on macOS with Python 3.14 and additionally verified in a clean project directory with Python 3.12.16, NumPy 2.3.5, Matplotlib 3.10.8 and openpyxl 3.1.5.

| Script | Purpose |
|---|---|
| `audit.py` | Inventory archive, verify CD grids and plot raw data |
| `qc_cd.py` | Extract detector HV, absorbance and SE quality channels |
| `normalize_cd.py` | Evaluate blank correction and endpoint normalization |
| `estimate_midpoints.py` | Estimate descriptive CD T50 and window sensitivity |
| `analyze_dsc.py` | Reconstruct DSC curves and compare baseline choices |
| `analyze_tga.py` | Analyze relative powder mass loss and raw MS signal |
| `run_all.py` | Run all processing scripts in the required order |
| `verify_results.py` | Check output completeness, numeric results and flagged observations |

All derived results are under [results/](results/), with original run identifiers and explicit processing assumptions. The source dataset remains attributed to its original authors and covered by its stated license. This is a training and portfolio project, not a new experimental paper or a claim of work performed at a research facility.
