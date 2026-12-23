# Builds monthly_sun_and_solar.json for the dashboard: one row per month.
# Inputs: la_solar_hourly_profile_by_geo.csv (estimated hourly split of 2010 solar_pot).
# Sun angles come from standard solar-position formulas for Los Angeles (34.05 N, 118.24 W).
import sys, json, numpy as np, pandas as pd
src, out, me = sys.argv[1], sys.argv[2], sys.argv[0]
LAT = 34.05
d = pd.read_csv(src)
co = d[d.area_type == 'county']                      # Los Angeles County, the only county row
m = co.groupby('month').agg(kwh=('est_kwh_month_hour', 'sum'), days=('days_in_month', 'first'))
year_kwh = m.kwh.sum()
m['output_gwh'] = m.kwh / 1e6
m['share_of_year_pct'] = m.kwh / year_kwh * 100
m['output_per_day_index'] = (m.kwh / m.days) / (year_kwh / 365) * 100   # year-average day = 100
days = pd.date_range('2010-01-01', '2010-12-31')
g = 2 * np.pi / 365 * (days.day_of_year.values - 1)
dec = np.degrees(0.006918 - 0.399912*np.cos(g) + 0.070257*np.sin(g) - 0.006758*np.cos(2*g)
                 + 0.000907*np.sin(2*g) - 0.002697*np.cos(3*g) + 0.00148*np.sin(3*g))
phi, dr = np.radians(LAT), np.radians(dec)
def hours_above(alt):
    c = (np.sin(np.radians(alt)) - np.sin(phi)*np.sin(dr)) / (np.cos(phi)*np.cos(dr))
    return 2 * np.degrees(np.arccos(np.clip(c, -1, 1))) / 15
sun = pd.DataFrame({'month': days.month, 'noon': 90 - LAT + dec,
                    'daylight': hours_above(-0.833), 'above30': hours_above(30)})
s = sun.groupby('month').agg(noon_angle=('noon', 'mean'), noon_min=('noon', 'min'), noon_max=('noon', 'max'),
                             daylight_hours=('daylight', 'mean'), hours_above_30=('above30', 'mean'))
names = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
rows = []
for i in range(1, 13):
    rows.append({'month': i, 'month_name': names[i-1],
                 'noon_angle': round(float(s.noon_angle[i]), 2), 'noon_min': round(float(s.noon_min[i]), 2),
                 'noon_max': round(float(s.noon_max[i]), 2), 'hours_above_30': round(float(s.hours_above_30[i]), 2),
                 'daylight_hours': round(float(s.daylight_hours[i]), 2), 'output_gwh': round(float(m.output_gwh[i]), 1),
                 'share_of_year_pct': round(float(m.share_of_year_pct[i]), 2),
                 'output_per_day_index': round(float(m.output_per_day_index[i]), 2)})
code = open(me, encoding='utf-8').read()
meta = [{'label': 'build_dashboard_data.py', 'value': code, 'type': 'code', 'lang': 'python'},
        {'label': 'Input', 'value': 'la_solar_hourly_profile_by_geo.csv (Los Angeles County rows), built from the LA Energy Atlas 2016 solar_pot (2010) and CAISO Daily Renewables Watch hourly solar PV, 2013-2017'},
        {'label': 'Sun angle', 'value': 'Calculated for Los Angeles, 34.05 N, for each day of 2010, then averaged by month'}]
json.dump({'rows': rows, 'meta': meta}, open(out, 'w', encoding='utf-8'), indent=1)
print(pd.DataFrame(rows).to_string())
