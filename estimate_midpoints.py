"""Descriptive CD midpoints at 222 nm (not equilibrium Tm).

Estimate the temperature where an endpoint-scaled trace crosses 0.5 by
linear interpolation. Repeat with endpoint windows of 1, 3 and 5 points.
The 3-point estimate is the primary exploratory result, matching normalize_cd.py.
No confidence intervals, no hypothesis test, no data exclusion by default.
Native 003 has anomalous SE; show a sensitivity check without it.
All runs have unresolved export warnings; temperature range may omit plateaus.
"""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from audit import parse_cd, plt, write_csv

def midpoint(t, y, window):
    low, high = y[:window].mean(), y[-window:].mean()
    if np.isclose(low,high):
        raise ValueError("Flat endpoint contrast")
    v = (y-low)/(high-low)
    candidates = []
    for i in range(len(t)-1):
        a,b = v[i:i+2]
        if a <= .5 < b:
            candidates.append(float(t[i]+(.5-a)*(t[i+1]-t[i])/(b-a)))
    # An ambiguous crossing must not be silently selected.
    return (candidates[0] if len(candidates)==1 else float("nan")), len(candidates)

out = Path("results")
out.mkdir(exist_ok=True)
rows = []
fig,ax = plt.subplots(figsize=(8,5))
with ZipFile("data/bath_data.zip") as z:
    for name in sorted(z.namelist()):
        if "/CD spectra/" not in name or not name.endswith(".csv"): continue
        if "/native/" not in name and "/released/" not in name: continue
        group = "native" if "/native/" in name else "released"
        run = Path(name).name.split("_")[0]
        t,wl,data,warning = parse_cd(z.read(name))
        y = data[wl==222][0]
        vals = [midpoint(t,y,k) for k in (1,3,5)]
        primary = vals[1][0]
        rows.append([group,run,vals[0][0],primary,vals[2][0],
                     vals[0][1],vals[1][1],vals[2][1],warning,group=="native" and run=="003"])
        print(f"{group:8} {run}: T50 = {primary:.2f} C | windows 1/5: {vals[0][0]:.2f}/{vals[2][0]:.2f}")
for i,r in enumerate(rows):
    group,run=r[:2]
    values=np.array(r[2:5])
    col="#2c718e" if group=="native" else "#b36832"
    ax.plot([np.nanmin(values),np.nanmax(values)],[i,i],color=col,linewidth=2,alpha=.6)
    ax.scatter(r[3],i,s=65,color=col,edgecolor="black" if r[-1] else col,facecolor="white" if r[-1] else col,zorder=3)
    if r[-1]:
        ax.annotate("SE anomaly",(r[3],i),xytext=(-8,-14),textcoords="offset points",ha="right",fontsize=8)
ax.set_yticks(range(len(rows)),[f"{r[0]} {r[1]}" for r in rows])
ax.invert_yaxis()
ax.set(title="Exploratory CD T50 at 222 nm",xlabel="Temperature (°C)")
ax.grid(axis="x",alpha=.22)
fig.text(.1,.02,"Dots: 3-point endpoints; lines: 1/3/5-point sensitivity, not CIs. All runs have unresolved export warnings.",fontsize=8)
fig.tight_layout(rect=(0,.06,1,1))
fig.savefig(out/"cd_midpoints_222nm.png",dpi=180)
plt.close(fig)

summ=[]
for label, selected in [("native_all",[r for r in rows if r[0]=="native"]),
                       ("released_all",[r for r in rows if r[0]=="released"]),
                       ("native_without_003",[r for r in rows if r[0]=="native" and r[1]!="003"])]:
    vals=np.array([r[3] for r in selected])
    if not np.all(np.isfinite(vals)):
        raise ValueError("Ambiguous crossing; inspect the original traces")
    mean,sd=vals.mean(),vals.std(ddof=1)
    summ.append([label,len(vals),mean,sd])
    print(f"{label}: mean {mean:.2f} C, SD {sd:.2f} C (n={len(vals)} runs)")
print(f"Released minus native mean difference: {summ[1][2]-summ[0][2]:+.2f} C")
write_csv(out/"cd_midpoints_222nm.csv",["condition","run","T50_window1_C","T50_window3_C","T50_window5_C","crossings_window1","crossings_window3","crossings_window5","export_warning","SE_anomaly"],rows)
write_csv(out/"cd_midpoint_summary.csv",["condition","n_runs","mean_T50_C","sample_SD_C"],summ)
assert len(rows)==6
print("Saved results/cd_midpoints_222nm.png and two CSV tables.")
