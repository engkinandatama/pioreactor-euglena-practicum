"""
pio_tools.py - helper functions for the Pioreactor Euglena practicum.
You do not need to edit this file. The notebooks call these functions.
"""
import zipfile, io
import numpy as np
import pandas as pd

ZIP = 'export_Euglena-BioEng_20261130013849.zip'


# ---------- 1. Reading data ----------
def list_tables(zip_path=ZIP):
    """Names of all tables inside the Pioreactor export."""
    with zipfile.ZipFile(zip_path) as z:
        return sorted({n.split('/')[0] for n in z.namelist() if '/' in n})


def read_table(name, zip_path=ZIP):
    """Read one table from the export, e.g. read_table('logs')."""
    with zipfile.ZipFile(zip_path) as z:
        f = [n for n in z.namelist() if n.startswith(name + '/') and n.endswith('.csv')][0]
        df = pd.read_csv(io.BytesIO(z.read(f)))
    return df.rename(columns={'hours_since_experiment_started': 't'})


def read_od(zip_path=ZIP):
    """OD data with two columns: t (hours) and od (signal)."""
    od = read_table('od_readings', zip_path).rename(columns={'od_reading': 'od'})
    return od[['t', 'od']].sort_values('t').reset_index(drop=True)


def light_schedule(zip_path=ZIP):
    """Times when the light switched: t (hours) and on (True/False)."""
    l = read_table('led_change_events', zip_path)
    l = l[l.channel == 'C'].copy()
    l['on'] = l.intensity > 0
    return l[['t', 'on']].reset_index(drop=True)


def light_on(t, schedule):
    """True where the light is on at time t (hours)."""
    t = np.atleast_1d(t)
    i = np.searchsorted(schedule.t.values, t, side='right') - 1
    return np.where(i >= 0, schedule.on.values[np.clip(i, 0, None)], False)


def shade_dark(ax, schedule, t_end=192):
    """Shade dark periods grey on a plot."""
    edges = list(schedule.t) + [t_end]
    for i in range(len(schedule)):
        if not schedule.on[i]:
            ax.axvspan(edges[i], edges[i + 1], color='0.9', lw=0)


# ---------- 2. Cleaning ----------
def drop_start(od, hours=0.5):
    """Remove the first `hours` of data (setup phase)."""
    return od[od.t >= hours].copy()


def find_vial_out(od, threshold=0.2):
    """True where the signal drops below 20% of the running median (vial removed)."""
    med = od.od.rolling(721, center=True, min_periods=50).median()
    return od.od < threshold * med


def hampel_filter(od, n=61, k=3.0):
    """Remove outliers: points further than k x MAD from the running median. Returns (data, n_removed)."""
    m = od.od.rolling(n, center=True, min_periods=5).median()
    mad = (od.od - m).abs().rolling(n, center=True, min_periods=5).median() * 1.4826
    outlier = (od.od - m).abs() > k * mad
    return od[~outlier].copy(), int(outlier.sum())


def summarise(od, minutes=6, how='median'):
    """Reduce the 5-second data to one value per `minutes` minutes."""
    od = od.copy()
    od['bin'] = (od.t * 60 // minutes).astype(int)
    return od.groupby('bin').agg(t=('t', 'mean'), od=('od', how)).reset_index(drop=True)


def correct_jump(b, t_jump, window=1.0):
    """Shift data after t_jump by the median difference before/after. Returns (data, jump size in %)."""
    before = b[(b.t > t_jump - window) & (b.t < t_jump - 0.05)].od.median()
    after = b[(b.t > t_jump + 0.05) & (b.t < t_jump + window)].od.median()
    b = b.copy()
    b.loc[b.t > t_jump, 'od'] -= (after - before)
    return b, 100 * (after / before - 1)


def clean_data(jumps=(), zip_path=ZIP):
    """Full pipeline: drop start -> drop vial-out -> Hampel -> 6-min median -> correct jumps."""
    od = drop_start(read_od(zip_path))
    od = od[~find_vial_out(od)]
    od, _ = hampel_filter(od)
    b = summarise(od)
    for t in jumps:
        b, _ = correct_jump(b, t)
    return b


# ---------- 3. Growth rate ----------
def mu_max(t, y, blank=0.0, window=6.0, start=75.0):
    """Model-free mu max: steepest slope of ln(y - blank) in a sliding window (hours)."""
    t, y = np.asarray(t), np.asarray(y)
    keep = t >= start
    t, y = t[keep], y[keep] - blank
    if (y <= 0).any():
        return dict(mu=np.nan, r2=np.nan, window_start=np.nan)
    L = np.log(y)
    best = dict(mu=-np.inf, r2=np.nan, window_start=np.nan)
    for s in np.arange(t.min(), t.max() - window, 0.5):
        w = (t >= s) & (t < s + window)
        if w.sum() < 10:
            continue
        slope, icept = np.polyfit(t[w], L[w], 1)
        r2 = 1 - np.sum((L[w] - (slope * t[w] + icept)) ** 2) / np.sum((L[w] - L[w].mean()) ** 2)
        if slope > best['mu']:
            best = dict(mu=slope, r2=r2, window_start=s)
    return best


# ---------- 4. Carbon chemistry ----------
def dic_equilibrium(pH, ppm=420, temp_C=29):
    """Dissolved inorganic carbon (mol/L) in equilibrium with air."""
    T = temp_C + 273.15
    KH = 0.034 * np.exp(2400 * (1 / T - 1 / 298.15))   # Henry constant, mol/L/atm
    co2 = KH * ppm * 1e-6
    return co2 * (1 + 10 ** (pH - 6.35))


def molar_volume(temp_C=29):
    """Volume of one mole of gas (L/mol)."""
    return 0.082057 * (temp_C + 273.15)


# =====================================================================
# 5. Answer checking  (please don't scroll down here — try first!)
# =====================================================================
def _num(x):
    try:
        return float(x)
    except Exception:
        return None

def _close(a, b, rel=0.02, abs_=1e-9):
    return a is not None and abs(a - b) <= max(abs_, rel * abs(b))

def _str(expected, feedback):
    def f(v):
        if not isinstance(v, str):
            return False, 'This should be text inside quotes, e.g. \'abc\'.'
        return (True, 'Nice.') if v.strip().lower() == expected.lower() else (False, feedback)
    return f

def _range(lo, hi, ok_msg, low_msg, high_msg):
    def f(v):
        v = _num(v)
        if v is None:
            return False, 'This should be a number.'
        if v < lo:
            return False, low_msg
        if v > hi:
            return False, high_msg
        return True, ok_msg
    return f

def _jumps(v):
    try:
        v = [float(x) for x in v]
    except Exception:
        return False, 'Write the hours as numbers inside the list, separated by commas.'
    found = [any(abs(x - j) < 0.15 for x in v) for j in (74.29, 107.37)]
    extra = [x for x in v if all(abs(x - j) >= 0.15 for j in (74.29, 107.37))]
    if not found[0]:
        return False, 'The biggest jump happens right after the vial was taken out. Use the hour printed in step 4.'
    if not found[1]:
        return False, ('You found the vial-out jump. There is at least one more sudden step later in the run '
                       'with no vial removal. Scan the rest of the run with the zoom cell (step 6).')
    if extra:
        return True, f'Both jumps found. Check the extra value(s) {extra}: are they really sudden steps (within minutes)?'
    return True, 'Both jumps found. Remember to discuss whether they are optical artefacts or real.'

def _func(cases, feedback):
    def f(fn):
        if not callable(fn):
            return False, 'Run the cell that defines the function first.'
        try:
            for args, exp in cases:
                if not _close(_num(fn(*args)), exp, rel=1e-3):
                    return False, feedback
        except Exception as e:
            return False, f'The function raised an error: {e}'
        return True, 'Formula works.'
    return f

CHECKS = {
    '01-table':   _str('od_readings', 'Look at the list of tables: which name contains "od"? (not the filtered one)'),
    '01-keyword': _str('blank', 'You want messages about the blank (empty-medium) measurement.'),
    '01-start':   _range(0.2, 1.0, 'Good: the setup spikes are gone.', 'Too short: setup spikes are still in the data.',
                         'You are throwing away good data. The spikes end in the first ~0.5 h.'),
    '01-rpm':     _str('measured_rpm', 'Run rpm.head() and copy the name of the column with RPM values.'),
    '01-k':       _range(2.5, 4.0, 'A standard choice.', 'Too strict: you will remove real data points.',
                         'Too loose: obvious outliers will stay.'),
    '01-minutes': _range(5, 10, 'Good block size.', 'Too short to reduce noise much.', 'Too long: you may blur real changes.'),
    '01-jumps':   _jumps,
    '01-ratio':   _range(0.499, 0.501, 'Right: 1 part culture + 1 part medium halves the concentration.',
                         'Think: 1:1 dilution halves the number of cells per mL.', 'Think: 1:1 dilution halves the number of cells per mL.'),
    '02-start':   _range(70, 100, 'Valid: the analysis starts after the decline phase.',
                         'Too early: the initial decline (until ~73 h) will distort µ.', 'Too late: you miss the rise around 100 h.'),
    '02-window':  _range(2, 12, 'Valid window. You will compare widths later.', 'Too narrow: noise dominates.', 'Too wide: the steepest part is averaged away.'),
    '02-td':      _func([((0.01,), 69.3147), ((0.1,), 6.93147)], 'Doubling time = ln(2) / mu. In numpy: np.log(2) / mu.'),
    '02-ln':      _func([((np.e,), 1.0), ((1.0,), 0.0)], 'You need the natural logarithm function from numpy.'),
    '02-std':     _range(0.0007, 0.0012, 'That is the typical noise level.', 'Smaller than expected: did you use the standard deviation?',
                         'Larger than expected: did you use the standard deviation (std), not variance?'),
    '03-deg':     _range(1, 1, 'A straight line is a degree-1 polynomial.', 'A straight line: y = a·x + b. What is the highest power of x?',
                         'A straight line: y = a·x + b. What is the highest power of x?'),
    '03-start':   _range(75, 100, 'Valid. Now run the notebook again with the other start (75 or 95) and compare the AIC ranking.',
                         'Start after the vial-out jump at ~74 h.', 'Too late: the rise around 100–130 h will be cut.'),
    '03-light':   _func([((0, 2.0), 0.0), ((1, 2.0), 2.0)], 'In the dark L = 0 and growth must be 0; in the light L = 1 and growth is normal. Multiply.'),
    '03-aic':     _func([((100, 2.0, 3), 100 * np.log(0.02) + 6)], 'AIC = n·ln(RSS/n) + 2k. In numpy: n * np.log(rss / n) + 2 * k.'),
    '04-dil':     _range(0.5, 0.5, 'Right: 6 mL stock in 12 mL means half the stock density.',
                         'The vial holds 6 mL stock in 12 mL total. What fraction is stock?',
                         'The vial was not filled with pure stock: 6 mL stock + 6 mL medium.'),
    '04-ng':      _range(0.2, 1.0, 'Valid assumption; try the other ends of the range too.',
                         'Below the usual range (~0.2–1 ng per cell). Check the literature.',
                         'Above the usual range (~0.2–1 ng per cell). Check the literature.'),
    '04-y':       _range(1.9, 2.1, 'Right: if biomass is 50% carbon, 1 g C makes 2 g biomass.', 'If biomass is 50% carbon, 1 g C makes how many g biomass?',
                         'If biomass is 50% carbon, 1 g C makes how many g biomass?'),
    '04-ph':      _range(6.5, 7.5, 'OK for a roughly neutral medium.', 'The medium was roughly neutral.', 'The medium was roughly neutral.'),
    '04-mc':      _range(12, 12.02, 'Correct molar mass of carbon.', 'Look up the molar mass of carbon (g/mol).', 'Look up the molar mass of carbon (g/mol).'),
    '04-transfer': _func([((2.0, 1.0, 0.5), 1.0), ((0.1, 0.84, 0.0), 0.084)], 'Transfer = kLa × (C_star − C).'),
    '04-kla0':    lambda v: ((0 in [float(x) for x in v]), 'Included a closed vial (kLa = 0).' if 0 in [float(x) for x in v] else 'Include kLa = 0 to simulate a closed vial.'),
    '04-klamin':  _func([((0.01, 100.0, 2.0, 0.84), 0.595238)], 'kLa ≥ mu·X / (Y·C*). Divide mu*X by (Y*C_star).'),
    '05-cells':   _range(204000, 204400, 'Correct mean cell density.', 'Use all three counts from the table.', 'Use all three counts from the table.'),
    '05-dil':     _range(0.5, 0.5, 'Right: the counts are of the stock, and the vial is stock diluted 1:1.',
                         'The vial holds 6 mL stock in 12 mL total. What fraction is stock?',
                         'The counts are of the STOCK. The vial is 6 mL stock + 6 mL medium.'),
    '05-hs':      _range(0.00799, 0.00801, 'Right: 20 − 12 = 8 mL = 0.008 L.', 'Headspace = vial volume − culture volume, in LITRES.',
                         'Check the unit: the value must be in litres (8 mL = 0.008 L).'),
    '05-fc':      _range(0.4, 0.55, 'Typical carbon fraction of dry biomass.', 'Biomass is roughly half carbon.', 'Biomass is roughly half carbon.'),
    '05-fix':     _func([((0.01, 100.0, 0.5), 1.833333)], 'R = mu · X · fC · 44/12.'),
    '06-obj':     _str('BIOMASS_Ec_SynAuto', 'Pick the biomass reaction whose name says autotrophic (Auto).'),
    '06-glc':     _range(0, 0, 'No glucose: photoautotrophic.', 'Uptake is a negative bound. We want no uptake at all.', 'We want no glucose uptake at all.'),
    '06-co2':     _str('EX_co2_e', 'Copy the CO2 exchange reaction ID from the list printed above.'),
    '06-mco2':    _range(43.9, 44.1, 'Correct molar mass of CO2.', 'C = 12, O = 16. CO2 = ?', 'C = 12, O = 16. CO2 = ?'),
    '07-how':     _str('mean', 'The plain average in pandas is called...?'),
    '07-sg':      lambda v: ((int(v) % 2 == 1 and 19 <= int(v) <= 23), 'Valid odd window of ~2 h.' if (int(v) % 2 == 1 and 19 <= int(v) <= 23) else
                             '10 points per hour → 2 hours ≈ 20 points, and Savitzky–Golay needs an ODD number.'),
    '07-ma':      _range(29, 33, '≈ 3 hours of 6-minute points.', '10 points per hour → 3 hours = ?', '10 points per hour → 3 hours = ?'),
    '08-eff':     _func([((1.0, 4.0), 0.25)], 'Efficiency = absorbed / supplied.'),
}


def check(qid, value):
    """Check your answer. Prints ✅ or ❌ with feedback; never prints the answer."""
    ok, msg = CHECKS[qid](value)
    print(('✅ Correct! ' if ok else '❌ Not yet. ') + msg)
