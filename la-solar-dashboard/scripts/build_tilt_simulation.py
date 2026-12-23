# Builds tilt_simulation_offpeak.json for the dashboard: extra sunlight on south-facing panels
# tilted 34 or 50 degrees vs a typical 20-degree roof, October-March, Los Angeles (34.05 N).
# 100 cloudy days (15-20% cloud cover) fall at random in October-March; simulated 2,000 times.
import sys, json, numpy as np, pandas as pd
out, me = sys.argv[1], sys.argv[0]
rng = np.random.default_rng(7)
LAT = np.radians(34.05)
days = pd.date_range('2010-01-01', '2010-12-31'); N = len(days); month = days.month.values
OFF = [10, 11, 12, 1, 2, 3]
offidx = np.where(np.isin(month, OFF))[0]
g = 2*np.pi/365*(days.day_of_year.values-1)
dec = (0.006918-0.399912*np.cos(g)+0.070257*np.sin(g)-0.006758*np.cos(2*g)
       +0.000907*np.sin(2*g)-0.002697*np.cos(3*g)+0.00148*np.sin(3*g))
H = np.radians(np.arange(-180, 180, 2.5))                       # every 10 minutes
D, HH = np.meshgrid(dec, H, indexing='ij')
sinalt = np.sin(LAT)*np.sin(D) + np.cos(LAT)*np.cos(D)*np.cos(HH)
up = sinalt > 0.02
am = 1/np.clip(sinalt, 0.02, 1)
DNI = np.where(up, 1361*0.7**(am**0.678), 0)                   # clear-sky direct beam (Meinel)
DHI = 0.1*DNI                                                    # clear-sky scattered light
GHI = DNI*np.clip(sinalt, 0, None) + DHI
ALB = 0.2                                                        # ground reflectance
TILTS = list(range(20, 71, 5)) + [34]
TILTS = sorted(set(TILTS))
cosi = {t: np.clip(np.sin(LAT-np.radians(t))*np.sin(D) + np.cos(LAT-np.radians(t))*np.cos(D)*np.cos(HH), 0, None) for t in TILTS}
def plane(dni, dhi, ghi, t):
    b = np.radians(t)
    return (dni*cosi[t] + dhi*(1+np.cos(b))/2 + ALB*ghi*(1-np.cos(b))/2).sum(axis=1)
runs = []
for _ in range(2000):
    c = np.zeros(N); pick = rng.choice(offidx, 100, replace=False); c[pick] = rng.uniform(0.15, 0.20, 100)
    C = c[:, None]
    ghi = GHI*(1 - 0.75*C**3.4)                                  # Kasten-Czeplak cloud factor
    dni = DNI*(1 - C)                                            # direct beam blocked in proportion to cover
    dhi = np.clip(ghi - dni*np.clip(sinalt, 0, None), 0, None)
    m = pd.DataFrame({t: plane(dni, dhi, ghi, t) for t in TILTS}).groupby(month).sum()
    row = {}
    for t in TILTS:
        for mo in OFF: row[(t, mo)] = m.loc[mo, t]/m.loc[mo, 20]-1
        row[(t, 0)] = m.loc[OFF, t].sum()/m.loc[OFF, 20].sum()-1
    runs.append(row)
R = pd.DataFrame(runs)
names = {10: 'Oct', 11: 'Nov', 12: 'Dec', 1: 'Jan', 2: 'Feb', 3: 'Mar', 0: 'Oct–Mar'}
rows = []
for i, mo in enumerate(OFF + [0]):
    r = {'order': i + 1, 'period': names[mo], 'month': mo}
    for t in (34, 50):
        s = R[(t, mo)]*100
        r[f'gain_{t}_pct'] = round(float(s.median()), 2)
        r[f'gain_{t}_p5'] = round(float(s.quantile(.05)), 2)
        r[f'gain_{t}_p95'] = round(float(s.quantile(.95)), 2)
    med = {t: float(R[(t, mo)].median()) for t in TILTS}
    r['best_tilt'] = int(max(med, key=med.get))
    r['best_tilt_gain_pct'] = round(med[r['best_tilt']]*100, 2)
    rows.append(r)
code = open(me, encoding='utf-8').read()
meta = [{'label': 'build_tilt_simulation.py', 'value': code, 'type': 'code', 'lang': 'python'},
        {'label': 'Method', 'value': 'Clear-sky sunlight from standard formulas, 100 random cloudy days in October-March at 15-20% cover, 2,000 runs; gains are the median, with the 5th-95th percentile range'},
        {'label': 'Baseline', 'value': 'A south-facing panel tilted 20 degrees, a typical roof pitch'}]
json.dump({'rows': rows, 'meta': meta}, open(out, 'w', encoding='utf-8'), indent=1)
print(pd.DataFrame(rows).to_string())
