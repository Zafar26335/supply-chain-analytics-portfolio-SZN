"""Local value of an extra capacity unit for the base fixed-footprint LP."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog

root = Path(__file__).resolve().parents[1]
def load(table):
    return pd.read_csv(root / '01_Data' / (table + '.csv'))

def base(table):
    return load(table).query("scenario == 'Base' and plan == 'LP'")

rules = load('constraints').set_index('rule').limit
dc = load('dc_costs').query('baseline_open == 1')
p = load('paths')
p = p[(p.dc.isna() | p.dc.isin(dc.dc)) & (p.hours <= (p.zone + ' service').map(rules))]
zones = base('zone_coverage').set_index('zone')
n = len(zones)
cost = np.r_[p[['production','freight','handling','holding']].sum(axis=1), np.full(n,38000)]
demand_rows = np.column_stack([np.array([p.zone.eq(z) for z in zones.index]), np.eye(n)])
rows, bounds, labels = [], [], []
def upper(name, coeff, limit):
    rows.append(np.r_[np.asarray(coeff,dtype=float),np.zeros(n)])
    bounds.append(limit)
    labels.append(name)

for r in base('utilisation').query("kind == 'Plant dispatch'").itertuples():
    upper(r.node+' effective tonnes', p.plant.eq(r.node), r.capacity)
for h in dc.itertuples():
    upper(h.dc+' throughput tonnes', p.dc.eq(h.dc), h.throughput_t)
    upper(h.dc+' storage tonnes', p.dc.eq(h.dc)*p.stock_factor, h.storage_t)
for mode in ['Direct','Linehaul','Final mile']:
    upper(mode+' truck equivalents', p[mode], rules[mode+' fleet'])
upper('Negative Karachi direct minimum', -(p.plant.eq('KHI') & p.dc.isna()).astype(float), -600)
fit = linprog(cost,A_ub=rows,b_ub=bounds,A_eq=demand_rows,b_eq=zones.demand_t,method='highs')
assert fit.success,fit.message
fixed = dc.fixed_monthly_pkr.sum() + p.groupby('zone').dealer_buffer_monthly_pkr.first().sum()
assert abs(fit.fun + fixed - base('plan_summary').total_pkr.iloc[0]) < 1
pd.DataFrame({'constraint':labels,'upper_bound':bounds,'slack':fit.ineqlin.residual,'pkr_cost_change_per_extra_rhs_unit':fit.ineqlin.marginals}).round(5).to_csv(Path(__file__).with_name('lp_shadow_prices.csv'),index=False)
