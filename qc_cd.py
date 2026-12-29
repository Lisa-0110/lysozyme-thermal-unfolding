from zipfile import ZipFile
from pathlib import Path
import numpy as np
from audit import parse_cd, write_csv

def at_222(lines, channel):
    start = lines.index(channel)
    assert lines[start + 1] == "Wavelength,Temperature"
    grid = np.array([[float(v) for v in row.split(",") if v.strip()]
                     for row in lines[start + 3:start + 79]])
    assert grid.shape == (76, 22)
    return grid[grid[:, 0] == 222, 1:][0]

rows = []
with ZipFile("data/bath_data.zip") as z:
    for name in sorted(z.namelist()):
        if "/CD spectra/" not in name or not name.endswith(".csv"):
            continue
        if "/native/" not in name and "/released/" not in name:
            continue
        group = "native" if "/native/" in name else "released"
        run = Path(name).name.split("_")[0]
        raw = z.read(name)
        temp, wl, cd, warning = parse_cd(raw)
        lines = raw.decode("latin1").splitlines()
        hv, absorbance, se = [at_222(lines, k) for k in ("HV", "Absorbance", "SE")]
        rows.append([group, run, warning, hv.min(), hv.max(),
                     absorbance.min(), absorbance.max(), se.min(), se.max()])
        print(f"{group:8} {run} | HV {hv.min():.1f}-{hv.max():.1f}"
              f" | A {absorbance.min():.3f}-{absorbance.max():.3f}"
              f" | SE {se.min():.3f}-{se.max():.3f} | warning={warning}")

write_csv(Path("results/cd_qc_222nm.csv"),
          ["condition", "run", "warning", "HV_min", "HV_max",
           "absorbance_min", "absorbance_max", "SE_min", "SE_max"], rows)
