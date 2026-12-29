"""Exploratory normalization of published CD traces, not a thermodynamic fit.

Four single-spectrum buffer blanks are supplied; exact matching to all runs
and temperatures cannot be verified. Treat them as constant-offset scenarios.
Endpoint scaling cancels any constant blank offset algebraically.
No concentration, pathlength, or temperature-dependent blank correction is
claimed. No run excluded, no data clipped, no uncertainty estimate inferred.
"""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from audit import parse_cd, write_csv, plt

out = Path("results")
out.mkdir(exist_ok=True)
blank_rows, normalized_rows, summary = [], [], []
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5))

def normalize(y):
    low = np.mean(y[:3])    # average 60–62 °C
    high = np.mean(y[-3:])   # average 78–80 °C
    if np.isclose(low, high):
        raise ValueError("Endpoint contrast too small")
    return (y-low)/(high-low), low, high

with ZipFile("data/bath_data.zip") as z:
    for name in sorted(z.namelist()):
        if "/CD spectra/buffer blanks/" in name and name.endswith(".csv"):
            lines = z.read(name).decode("latin1").splitlines()
            start = lines.index("CircularDichroism")
            data = [row.split(",") for row in lines[start+1:start+77]]
            assert len(data) == 76
            x, y = zip(*[(float(a), float(b)) for a,b in data])
            assert list(x) == list(range(260,184,-1))
            signal = y[x.index(222)]
            blank_rows.append([Path(name).name, signal])
    assert len(blank_rows) == 4
    blanks = np.array([r[1] for r in blank_rows])
    mean_blank = blanks.mean()
    print("Buffer blanks at 222 nm:", blanks)
    print("Mean blank (exploratory offset):", round(mean_blank, 4))
    for name in sorted(z.namelist()):
        if "/CD spectra/" not in name or not name.endswith(".csv"):
            continue
        if "/native/" not in name and "/released/" not in name:
            continue
        group = "native" if "/native/" in name else "released"
        run = Path(name).name.split("_")[0]
        temp, wl, data, warning = parse_cd(z.read(name))
        y = data[wl == 222][0]
        y_corr = y-mean_blank
        norm, low, high = normalize(y_corr)
        diffs = [np.max(np.abs(norm-normalize(y-b)[0])) for b in blanks]
        max_diff = max(diffs)
        assert np.allclose(norm, normalize(y)[0])
        assert max_diff < 1e-10
        summary.append([group, run, low, high, high-low, max_diff])
        normalized_rows.extend([group,run,t,v,c,u,warning] for t,v,c,u in zip(temp,y,y_corr,norm))
        color = "#2c718e" if group=="native" else "#b36832"
        style = {"001":"-", "002":"--", "003":":"}[run]
        marker = {"001":"o", "002":"s", "003":"^"}[run]
        label=f"{group} {run}"
        ax1.plot(temp, y_corr, color=color, linestyle=style, marker=marker, ms=3, label=label)
        ax2.plot(temp, norm, color=color, linestyle=style, marker=marker, ms=3, label=label)
        print(f"{label}: endpoint contrast {high-low:.3f}; blank sensitivity {max_diff:.2e}")

assert len(summary)==6 and len(normalized_rows)==126
ax1.set(title="Exploratory mean-blank correction", xlabel="Temperature (°C)", ylabel="CD signal (unverified units)")
ax2.set(title="Endpoint-scaled CD at 222 nm", xlabel="Temperature (°C)", ylabel="Scaled signal (not unfolded fraction)")
ax2.axhline(.5, color="gray", lw=.9, ls="--", alpha=.6)
for ax in (ax1,ax2):
    ax.grid(alpha=.22)
ax2.legend(fontsize=8, loc="best")
fig.text(.1,.02,"Exploratory only: no confirmed run-matched blank; HV warning unresolved; all six runs retained.", fontsize=9, color="#7a2525")
fig.tight_layout(rect=(0,.06,1,1))
fig.savefig(out/"cd_normalized_222nm.png",dpi=180)
plt.close(fig)
write_csv(out/"cd_blanks_222nm.csv",["blank_file","CD_at_222nm"],blank_rows)
write_csv(out/"cd_normalized_222nm.csv",["condition","run","temperature_C","raw_CD","mean_blank_corrected_CD","endpoint_scaled_CD","export_warning"],normalized_rows)
write_csv(out/"cd_normalization_summary.csv",["condition","run","mean_60_62","mean_78_80","endpoint_contrast","max_constant_blank_sensitivity"],summary)
print("Saved results/cd_normalized_222nm.png and three CSV tables.")
