"""Explore raw powder TGA and MS exports dated 29 March 2018.

Use first recorded mass as the reference; the ENS export's metadata initial
mass differs from its first mass value, so do not claim absolute water content.
TGA compares silica-containing powder with lyophilised protein, not the
released aqueous 1:50 sample measured by CD and micro-DSC.
MS channel m/z 18 is consistent with water, but uncalibrated and not aligned
to TGA temperature here. No quantitative assignment of mass loss to water.
"""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from audit import plt, write_csv

out = Path("results")
out.mkdir(exist_ok=True)
samples=[
    ("Ensilicated lysozyme","ENS LSZ 29mar18 DTA.xls","ENS LSZ 29mar18 MS scan_basic_sem.asc","#b36832"),
    ("Lyophilised lysozyme","LYO LSZ 29mar18 TGA-DTA.xls","LSZ LYO 29mar18 MS scan_basic_sem.asc","#2c718e"),
]
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(11,5))
mass_rows,ms_rows,summary=[],[],[]
with ZipFile("data/bath_data.zip") as z:
    for label,tga_name,ms_name,color in samples:
        path=next(n for n in z.namelist() if n.endswith("/"+tga_name))
        rows=[r.split("\t") for r in z.read(path).decode("utf-16").splitlines()]
        header_idx=next(i for i,row in enumerate(rows) if "Sample Temperature(°C)" in row)
        header=rows[header_idx]
        ti=header.index("Sample Temperature(°C)")
        mi=next(i for i,v in enumerate(header) if v.startswith("TG ") and v.endswith("(mg)"))
        values=np.array([[float(r[ti]),float(r[mi])] for r in rows[header_idx+1:]
                         if len(r)>max(ti,mi) and r[ti] and r[mi]])
        assert values.shape==(340,2)
        temp,mass=values.T
        relative=100*mass/mass[0]
        mass_rows.extend([label,t,m,r] for t,m,r in zip(temp,mass,relative))
        ax1.plot(temp,relative,color=color,label=label,lw=1.8)
        for target in (50,100,150,180):
            i=int(np.argmin(np.abs(temp-target)))
            loss=100-relative[i]
            summary.append([label,target,float(temp[i]),float(loss),float(mass[0])])
            if target==180:
                print(f"{label}: total relative mass loss {loss:.2f}% near {temp[i]:.1f} C")
                ax1.scatter(temp[i],relative[i],color=color,s=25)
        path=next(n for n in z.namelist() if n.endswith("/"+ms_name))
        rows=[r.split("\t") for r in z.read(path).decode("ascii",errors="replace").splitlines()]
        i=next(i for i,row in enumerate(rows) if "18.00" in row)
        j=rows[i].index("18.00")
        assert rows[i+1][j]=="Ion Current [A]" and rows[i+1][j-1]=="Time Relative [s]"
        values=[]
        for r in rows[i+2:]:
            try: values.append([float(r[j-1]),float(r[j])])
            except (ValueError,IndexError): continue
        elapsed,current=np.array(values).T
        ms_rows.extend([label,t,c] for t,c in zip(elapsed,current))
        ax2.plot(elapsed/60,current*1e9,color=color,label=label,lw=1.3,marker="o",ms=2)
        print(f"{label}: {len(current)} valid m/z 18 measurements")
ax1.set(title="Powder TGA",xlabel="Sample temperature (°C)",ylabel="Mass / first recorded mass (%)")
ax2.set(title="Raw MS channel m/z 18",xlabel="Elapsed MS acquisition time (min)",ylabel="Ion current (nA)")
for ax in (ax1,ax2):
    ax.grid(alpha=.22)
    ax.legend(fontsize=8,loc="best")
fig.text(.1,.02,"Separate raw exports; MS not temperature-aligned. Total mass loss is not quantitative water content.",fontsize=8,color="#7a2525")
fig.tight_layout(rect=(0,.06,1,1))
fig.savefig(out/"tga_ms_exploratory.png",dpi=180)
plt.close(fig)
write_csv(out/"tga_mass_traces.csv",["condition","sample_temperature_C","mass_mg","mass_percent_first_record"],mass_rows)
write_csv(out/"tga_mass_loss.csv",["condition","target_C","observed_C","mass_loss_percent","first_recorded_mass_mg"],summary)
write_csv(out/"ms_mz18_traces.csv",["condition","elapsed_seconds","ion_current_A"],ms_rows)
print("Saved results/tga_ms_exploratory.png and three CSV tables.")
