"""Inventory published measurements; produce a raw CD quality-control plot."""
import argparse
import csv
import io
from pathlib import Path
from zipfile import ZipFile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import openpyxl


def parse_cd(raw):
    lines = raw.decode('latin1').splitlines()
    start = lines.index('CircularDichroism')
    assert lines[start + 1] == 'Wavelength,Temperature'
    temperatures = [float(x) for x in lines[start + 2].split(',') if x.strip()]
    rows = []
    for line in lines[start + 3:]:
        parts = line.split(',')
        try:
            vals = [float(x) for x in parts if x.strip()]
        except ValueError:
            break
        if len(vals) != len(temperatures) + 1:
            break
        rows.append(vals)
    arr = np.array(rows)
    if arr.shape != (76, 22) or not np.array_equal(arr[:, 0], np.arange(260, 184, -1)) or temperatures != list(range(60, 81)):
        raise ValueError(f'Unexpected CD grid: {arr.shape}, {temperatures}')
    return np.array(temperatures), arr[:, 0], arr[:, 1:], any('Warning:' in s for s in lines[:30])


def write_csv(path, header, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    args = p.parse_args()
    out = Path(__file__).parent / 'results'
    out.mkdir(exist_ok=True)
    inventory, raw_rows, dsc_rows = [], [], []
    fig, ax = plt.subplots(figsize=(8, 5))
    with ZipFile(args.archive) as z:
        files = sorted(n for n in z.namelist() if '/CD spectra/' in n and n.endswith('.csv') and ('/native/' in n or '/released/' in n))
        if len(files) != 6:
            raise ValueError(f'Expected 6 CD ramps; found {len(files)}')
        for n in files:
            group = 'native' if '/native/' in n else 'released'
            run = Path(n).name.split('_')[0]
            temp, wl, data, warning = parse_cd(z.read(n))
            value = data[wl == 222][0]
            inventory.append([group, run, n, len(wl), len(temp), temp.min(), temp.max(), warning])
            raw_rows.extend([group, run, t, v, warning] for t, v in zip(temp, value))
            color = '#2c718e' if group == 'native' else '#b36832'
            marker = {'001': 'o', '002': 's', '003': '^'}[run]
            style = {'001': '-', '002': '--', '003': ':'}[run]
            ax.plot(temp, value, marker=marker, linestyle=style, ms=3, lw=1.3, color=color, alpha=0.8, label=f'{group}, run {run}')
        workbook = next(n for n in z.namelist() if n.endswith('microcalorimetry_v2.xlsx'))
        w = openpyxl.load_workbook(io.BytesIO(z.read(workbook)), read_only=True, data_only=True)
        for s in w:
            title = s.cell(1, 1).value
            dsc_rows.append([s.title, title, s.max_row, s.max_column])
        w.close()
    ax.set(title='Lysozyme: exploratory CD signal at 222 nm', xlabel='Temperature (°C)', ylabel='Raw instrument CD signal (unverified units)')
    fig.text(0.13, 0.02, 'QC only — raw export, no blank correction; detector warning in all runs.', fontsize=8, color='#7a2525')
    ax.grid(alpha=0.2)
    ax.legend(ncol=2, fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(out / 'cd_raw_222nm.png', dpi=180)
    plt.close(fig)
    write_csv(out / 'cd_inventory.csv', ['condition','run','archive_path','wavelengths','temperatures','min_temp_C','max_temp_C','export_warning'], inventory)
    write_csv(out / 'cd_raw_222nm.csv', ['condition','run','temperature_C','raw_CD_signal','export_warning'], raw_rows)
    write_csv(out / 'dsc_inventory.csv', ['sheet','internal_title','sheet_rows','sheet_columns'], dsc_rows)
    print(f'Validated {len(inventory)} CD ramps, {len(raw_rows)} rows at 222 nm, {len(dsc_rows)} DSC sheets.')

if __name__ == '__main__':
    main()
