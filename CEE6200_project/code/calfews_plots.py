import re
import sys
from pathlib import Path
import h5py
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def load_results(path):
    with h5py.File(path, 'r') as f:
        d = f['s']
        keys = sorted((k for k in d.attrs if re.fullmatch(r'columns\d+', k)), key=lambda k: int(k[7:]))
        cols = [x.decode() if isinstance(x, bytes) else str(x) for k in keys for x in d.attrs[k]]
        start = d.attrs['start_date']
        if isinstance(start, bytes):
            start = start.decode()
        values = d[:]
    if len(cols) != values.shape[1]:
        raise ValueError('Column metadata does not match data width')
    if len(cols) != len(set(cols)):
        print('Warning: duplicate output names; using first occurrence')
        ix = pd.Index(cols)
        mask = ~ix.duplicated()
        cols = list(ix[mask])
        values = values[:, mask]
    dates = pd.date_range(pd.Timestamp(start), periods=values.shape[0], freq='D')
    return pd.DataFrame(values, columns=cols, index=dates)


def water_year(index):
    return pd.Index(index.year + (index.month >= 10).astype(int), name='WY')


def save_plot(name):
    plt.tight_layout()
    plt.savefig(name + '.png', dpi=300, bbox_inches='tight')
    plt.savefig(name + '.pdf', bbox_inches='tight')
    plt.close()
    print('Saved', name + '.png')


def plot_reservoir(base, rehab=None):
    cols = ['millerton_S', 'millerton_R', 'millerton_Q']
    titles = ['Millerton storage', 'Millerton release', 'Millerton inflow']
    fig, axes = plt.subplots(3, 1, figsize=(12, 8), sharex=True)
    for ax, col, title in zip(axes, cols, titles):
        if col not in base:
            ax.text(.5, .5, col + ' unavailable', transform=ax.transAxes, ha='center')
            continue
        ax.plot(base.index, base[col], label='Baseline', lw=1.0)
        if rehab is not None and col in rehab:
            ax.plot(rehab.index, rehab[col], label='Full rehabilitation', lw=1.0, alpha=.8)
        ax.set_ylabel(title + '\n(model units)')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(False)
    axes[0].legend(frameon=False)
    axes[-1].set_xlabel('Date')
    save_plot('fig1_millerton_timeseries')


def plot_differences(base, rehab):
    common = base.index.intersection(rehab.index)
    if common.empty:
        raise ValueError('The two simulations have no overlapping dates')
    b, r = base.loc[common], rehab.loc[common]
    if len(base) != len(rehab) or not base.index.equals(rehab.index):
        print('Warning: different simulation dates; comparing overlapping dates only')
    for suffix, filename, title in [
        ('_friant1_delivery', 'fig2_friant1_daily_change', 'Friant Class 1 delivery'),
        ('_friant2_delivery', 'fig3_friant2_daily_change', 'Friant Class 2 delivery'),
        ('_pumping', 'fig4_pumping_daily_change', 'District pumping')
    ]:
        cols = sorted(set(c for c in b if c.endswith(suffix)) & set(c for c in r if c.endswith(suffix)))
        if not cols:
            print('Skipping', suffix, '(no common columns)')
            continue
        delta = r[cols].sum(axis=1) - b[cols].sum(axis=1)
        fig, ax = plt.subplots(figsize=(11, 4))
        ax.plot(delta.index, delta, lw=.8)
        ax.axhline(0, color='gray', lw=1, ls='--')
        ax.set_title('Rehabilitation − baseline: ' + title)
        ax.set_ylabel('Daily output difference (model units)')
        ax.set_xlabel('Date')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(False)
        save_plot(filename)
    # For reservoir storage, a daily state difference is directly meaningful.
    if 'millerton_S' in b and 'millerton_S' in r:
        fig, ax = plt.subplots(figsize=(11, 4))
        ax.plot(common, r['millerton_S'] - b['millerton_S'], lw=1)
        ax.axhline(0, color='gray', ls='--', lw=1)
        ax.set_title('Millerton storage: rehabilitation − baseline')
        ax.set_ylabel('Storage difference (model units)')
        ax.set_xlabel('Date')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(False)
        save_plot('fig5_millerton_storage_change')


def main():
    if len(sys.argv) not in (2, 3):
        print('Usage: python calfews_plots.py BASELINE.hdf5 [REHAB.hdf5]')
        sys.exit(1)
    base = load_results(sys.argv[1])
    rehab = load_results(sys.argv[2]) if len(sys.argv) == 3 else None
    print('Baseline:', len(base), 'days,', base.index.min().date(), 'to', base.index.max().date())
    print('Columns:', len(base.columns))
    print('Selected output columns:')
    for c in base.columns:
        if c in ('millerton_S', 'millerton_R', 'millerton_Q') or c.endswith(('_pumping', '_friant1_delivery', '_friant2_delivery')):
            print(' ', c)
    if rehab is not None:
        print('Rehabilitation:', len(rehab), 'days,', rehab.index.min().date(), 'to', rehab.index.max().date())
    plot_reservoir(base, rehab)
    if rehab is not None:
        plot_differences(base, rehab)
    print('Note: Do not sum annual delivery/pumping until variable units and cumulative-vs-daily semantics are confirmed.')

if __name__ == '__main__':
    main()
