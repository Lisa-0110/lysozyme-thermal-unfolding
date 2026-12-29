"""Explore solution microcalorimetry, using the workbook-supplied baselines.

The author's Figure 2 MATLAB script and array headings identify the sheet
traces as 3 native runs and one each released 1:20, 1:50, and 1:100.
The latter are different ratios, not triplicates. Native 2 and 3 share
the same acquisition title/temperature grid and distinct sensor channels;
independence is not assumed. Titles of some sheets name two samples.
The minimum of heat flow minus supplied baseline in 60–85 °C is
reported as a sampled apparent peak, not necessarily equilibrium Tm.
"""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from openpyxl import load_workbook
import numpy as np
from audit import plt, write_csv

out = Path("results")
out.mkdir(exist_ok=True)
sheets = [("native lyso","native 1"),("native 2","native 2"),
          ("native 3","native 3"),("1.20 released","released 1:20"),
          ("1.50 released","released 1:50"),("1.100 released ","released 1:100")]
summary, data_rows = [], []
fig, (ax1, ax2) = plt.subplots(1,2,figsize=(11,5),sharey=True)
with ZipFile("data/bath_data.zip") as z:
    name = next(n for n in z.namelist() if n.endswith("microcalorimetry_v2.xlsx"))
    book = load_workbook(BytesIO(z.read(name)),read_only=True,data_only=True)
    for i,(sheet,label) in enumerate(sheets):
        ws = book[sheet]
        rows = list(ws.values)
        hi = next(i for i,row in enumerate(rows) if row[0]=="Index")
        header=rows[hi]
        ti=header.index("Sample Temperature(°C)")
        fi=next(j for j,v in enumerate(header) if isinstance(v,str) and v.startswith("HeatFlow"))
        bi=header.index("Baseline(mW)")
        vals=np.array([[r[ti],r[fi],r[bi]] for r in rows[hi+1:]
                       if isinstance(r[0],(int,float)) and all(isinstance(r[j],(float,int)) for j in (ti,fi,bi))])
        assert vals.shape==(301,3), (sheet,vals.shape)
        temp, flow, baseline=vals.T
        # The endothermic peak in these traces is downward. Reverse sign
        # after subtracting the baseline to display the excursion upward.
        excursion=baseline-flow
        mid=(temp>=60)&(temp<=85)
        x,y=temp[mid],excursion[mid]
        assert np.all(np.diff(x)>0)
        k=int(np.argmax(y))
        assert 0<k<len(x)-1
        peak=float(x[k])
        # An alternative straight-line baseline is exploratory only:
        # fit the raw signal outside the peak, on both flanks.
        flank=((temp>=60)&(temp<=65))|((temp>=82)&(temp<=87))
        alt=np.polyval(np.polyfit(temp[flank],flow[flank],1),x)-flow[mid]
        alt_peak=float(x[np.argmax(alt)])
        summary.append([sheet,label,rows[0][0],header[fi],peak,float(y[k]),alt_peak])
        data_rows.extend([label,t,f,b,e] for t,f,b,e in zip(temp,flow,baseline,excursion))
        ax=ax1 if label.startswith("native") else ax2
        color=("#226e8e","#5c92a8","#103f5b","#bb7034","#8b4936","#d29a53")[i]
        ax.plot(x,y,label=f"{label} ({peak:.2f} °C)",color=color,linewidth=1.6)
        ax.scatter(peak,y[k],color=color,s=22,zorder=3)
        print(f"{label:15} peak {peak:.2f} C | alternative baseline {alt_peak:.2f} C")
    book.close()
assert len(summary)==6
for ax,title in ((ax1,"Native lysozyme"),(ax2,"Released lysozyme: three silica ratios")):
    ax.set(title=title,xlabel="Sample temperature (°C)")
    ax.legend(fontsize=8,loc="upper right")
    ax.grid(alpha=.22)
ax1.set_ylabel("Baseline minus heat flow (mW)")
fig.text(.1,.02,"Workbook baselines; one trace per released ratio; shared acquisition for native 2/3. Peak temperatures are descriptive.",fontsize=8,color="#7a2525")
fig.tight_layout(rect=(0,.06,1,1))
fig.savefig(out/"dsc_solution_peaks.png",dpi=180)
plt.close(fig)
write_csv(out/"dsc_solution_peaks.csv",["sheet","trace","internal_title","heat_flow_channel","sampled_peak_C","excursion_mW","alternative_linear_baseline_peak_C"],summary)
write_csv(out/"dsc_solution_traces.csv",["trace","sample_temperature_C","raw_heat_flow_mW","workbook_baseline_mW","baseline_minus_flow_mW"],data_rows)
print("Saved results/dsc_solution_peaks.png and two CSV tables.")
