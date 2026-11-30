"""
CampusFest Delhi NCR 2026 - Attendee Growth Model
Every rate is derived from the CampusFest 2025 source pack (corrected for
import-retry duplicates, unverified admissions, and non-external person types).
Assumptions are flagged ASSUMPTION in the notes column.
"""
import json, math
import pandas as pd

# ------------------------------------------------------------------ #
# 1. HISTORICAL BASELINE  (computed from Attendee Dataset.xlsx)
# ------------------------------------------------------------------ #
HIST = {
    # id            spend   identified  reg  conf  att   name                channel
    'C04': dict(spend=31000, ident=500, reg=450, conf=420, att=385, name='College Partnerships', ch='college_partners'),
    'C05': dict(spend=19000, ident=410, reg=350, conf=320, att=275, name='Student Referrals',    ch='referrals'),
    'C06': dict(spend=14000, ident=290, reg=250, conf=225, att=195, name='Organic Search',       ch='organic'),
    'C07': dict(spend=16000, ident=250, reg=200, conf=185, att=165, name='Community Groups',     ch='community'),
    'C01': dict(spend=42000, ident=600, reg=520, conf=480, att=390, name='Campus Ambassadors',   ch='ambassadors'),
    'C02': dict(spend=93000, ident=960, reg=680, conf=580, att=340, name='Paid Social',          ch='paid_social'),
    'C03': dict(spend=59000, ident=490, reg=350, conf=290, att=175, name='Creator Partners',     ch='creators'),
}
HIST_WALKIN = 125
HIST_SPEND  = sum(v['spend'] for v in HIST.values())      # 274,000
HIST_IDENT  = sum(v['ident'] for v in HIST.values()) + HIST_WALKIN   # 3,625
HIST_REG    = sum(v['reg']   for v in HIST.values())      # 2,800
HIST_ATT    = sum(v['att']   for v in HIST.values()) + HIST_WALKIN   # 2,050

for k, v in HIST.items():
    v['cpl']     = v['spend'] / v['ident']
    v['id2reg']  = v['reg']  / v['ident']
    v['reg2conf']= v['conf'] / v['reg']
    v['conf2att']= v['att']  / v['conf']
    v['cpa']     = v['spend'] / v['att']

# ------------------------------------------------------------------ #
# 2. PLAN PARAMETERS
# ------------------------------------------------------------------ #
BUDGET = 900_000          # INR marketing budget, Delhi NCR edition (3.3x of 2.74L spent)

# allocation  (base, stretch share of budget)
ALLOC = {
    'C04': 0.28,   # College Partnerships  - best CPA + best show-up, unsaturated
    'C01': 0.23,   # Campus Ambassadors    - highest volume engine
    'C05': 0.18,   # Student Referrals     - cheapest, scales off the registered base
    'C07': 0.12,   # Community Groups      - good show-up, small
    'C02': 0.09,   # Paid Social           - 34% -> 9%; absolute cut vs 2025
    'C06': 0.05,   # Organic Search        - cheap but demand-capped, cannot buy demand
    'C03': 0.05,   # Creator Partners      - 22% -> 5%, performance-only deals
}
assert abs(sum(ALLOC.values()) - 1.0) < 1e-9

# saturation exponent a: CPL_new = CPL_base * (spend_multiple ^ a)
# evidence: C02 CTR decayed 2.72->1.67->1.33% as cumulative spend grew (steep);
#           C04 CTR rose 4.05->4.67% across the same period (no saturation yet).
SAT = {'C04':0.18, 'C01':0.22, 'C05':0.20, 'C07':0.22, 'C06':0.55, 'C02':0.45, 'C03':0.45}

# hard supply ceilings on identified people (Delhi NCR capacity to execute)
CAP = {
    'C04': 4200,   # 60 partner college clubs x ~70 identified (ASSUMPTION)
    'C01': 4400,   # 200 ambassadors x ~22 identified each     (ASSUMPTION)
    'C05': 3300,   # ~0.30 referred identified per registrant  (ASSUMPTION)
    'C07': 1400,   # finite number of active NCR interest groups
    'C06':  900,   # search demand ceiling ~3.1x of 2025       (ASSUMPTION)
    'C02': 2600,
    'C03': 1000,
}

# ------------------------------------------------------------------ #
# 3. THE FIVE BETS -> conversion-rate uplifts  (pp = percentage points)
# ------------------------------------------------------------------ #
#  B1 Partner-led group registration + 3-field form  -> id2reg
#  B2 Show-up engine (schedule builder, squad check-in, metro bundle, T-48h/T-4h) -> conf2att
#  B4 Reconfirm-or-release waitlist cycle            -> reg2conf
UPLIFT = {
    'none':    dict(id2reg=0.0,  reg2conf=0.0,   conf2att=0.0),   # for gain decomposition
    'base':    dict(id2reg=0.03, reg2conf=0.015, conf2att=0.05),
    'stretch': dict(id2reg=0.07, reg2conf=0.035, conf2att=0.11),
}
CEIL = dict(id2reg=0.93, reg2conf=0.96, conf2att=0.92)

# B5 Walk-in capture: gate-side + last-mile metro activation
# 2025 produced 125 (6.1% of attendees) with zero effort.
# base = hold that rate at scale; stretch = double it with an explicit bet.
WALKIN = dict(none=0, base=500, stretch=1000)
HIST_WALKIN_RATE = HIST_WALKIN / (HIST_ATT - HIST_WALKIN)   # 125 / 1925 = 6.5%

# ------------------------------------------------------------------ #
# 4. VENUE CAPACITY  (hard physical ceiling)
# ------------------------------------------------------------------ #
GATE_LANES, SCANS_PER_LANE_HR, OPEN_HOURS = 10, 240, 10
DAILY_VISIT_CAP = 9000            # safe occupancy / ops-constrained day-visits
BOTH_DAY_RATE   = 725/2050        # 35.4% of 2025 visitors came both days
CAPACITY_UNIQUE = int(DAILY_VISIT_CAP * 2 / (1 + BOTH_DAY_RATE))

# ------------------------------------------------------------------ #
def run(case):
    up = UPLIFT[case]
    rows = []
    for cid, a in ALLOC.items():
        h = HIST[cid]
        spend = BUDGET * a
        mult  = spend / h['spend']
        cpl   = h['cpl'] * (mult ** SAT[cid])
        ident = min(spend / cpl, CAP[cid])
        capped = ident >= CAP[cid] - 0.5
        if capped:                      # don't pay for volume we cannot absorb
            spend = min(spend, CAP[cid] * cpl)
        i2r = min(h['id2reg']   + up['id2reg'],   CEIL['id2reg'])
        r2c = min(h['reg2conf'] + up['reg2conf'], CEIL['reg2conf'])
        c2a = min(h['conf2att'] + up['conf2att'], CEIL['conf2att'])
        reg  = ident * i2r
        conf = reg   * r2c
        att  = conf  * c2a
        rows.append(dict(campaign_id=cid, campaign=h['name'], channel=h['ch'],
            spend=round(spend), spend_mult=round(mult,2), cpl=round(cpl),
            identified=round(ident), registered=round(reg), confirmed=round(conf),
            attended=round(att), id2reg=round(i2r*100,1), reg2conf=round(r2c*100,1),
            conf2att=round(c2a*100,1), cpa=round(spend/att) if att else None,
            capped=capped))
    df = pd.DataFrame(rows)
    wk = WALKIN[case]
    tot = dict(
        spend=int(df.spend.sum()),
        identified=int(df.identified.sum()) + wk,
        registered=int(df.registered.sum()),
        confirmed=int(df.confirmed.sum()),
        attended=int(df.attended.sum()) + wk,
        walkins=wk,
    )
    tot['capacity_capped'] = tot['attended'] > CAPACITY_UNIQUE
    tot['attended_final']  = min(tot['attended'], CAPACITY_UNIQUE)
    tot['cpa']             = round(tot['spend'] / tot['attended_final'])
    tot['id2att']          = round(tot['attended_final'] / tot['identified'] * 100, 1)
    tot['peak_gate_hr']    = round(tot['attended_final'] * (1+BOTH_DAY_RATE) / 2 * 0.28)
    return df, tot

print("="*108)
print("HISTORICAL BASELINE - CampusFest 2025 (corrected)")
print("="*108)
hb = pd.DataFrame(HIST).T
hb['cpl']=hb.cpl.round(0); hb['cpa']=hb.cpa.round(0)
for c in ['id2reg','reg2conf','conf2att']: hb[c]=(hb[c]*100).round(1)
print(hb[['name','ch','spend','ident','reg','conf','att','cpl','cpa','id2reg','reg2conf','conf2att']].to_string())
print(f"\nTOTAL  spend {HIST_SPEND:,}  identified {HIST_IDENT:,}  registered {HIST_REG:,}  attended {HIST_ATT:,}"
      f"  (+{HIST_WALKIN} walk-ins)   blended CPA {HIST_SPEND/HIST_ATT:.0f}")
print(f"end-to-end identified->attended = {HIST_ATT/HIST_IDENT*100:.1f}%")

out = {'historical': {'spend':HIST_SPEND,'identified':HIST_IDENT,'registered':HIST_REG,
                      'confirmed':2500,'attended':HIST_ATT,'walkins':HIST_WALKIN,
                      'cpa':round(HIST_SPEND/HIST_ATT),
                      'channels':{k:{**{kk:(round(vv,4) if isinstance(vv,float) else vv)
                                        for kk,vv in v.items()}} for k,v in HIST.items()}},
       'capacity':{'daily_visit_cap':DAILY_VISIT_CAP,'both_day_rate':round(BOTH_DAY_RATE,3),
                   'unique_ceiling':CAPACITY_UNIQUE,
                   'gate_throughput_hr':GATE_LANES*SCANS_PER_LANE_HR},
       'budget':BUDGET}

for case in ['base','stretch']:
    df, tot = run(case)
    print("\n" + "="*108)
    print(f"{case.upper()} CASE  - budget {BUDGET:,} INR")
    print("="*108)
    print(df.to_string(index=False))
    print(f"\nTOTAL  spend {tot['spend']:,}  identified {tot['identified']:,}  registered {tot['registered']:,}"
          f"  confirmed {tot['confirmed']:,}  attended {tot['attended']:,} (incl {tot['walkins']} walk-ins)")
    print(f"       capacity ceiling {CAPACITY_UNIQUE:,} -> final {tot['attended_final']:,}"
          f"   blended CPA {tot['cpa']}   id->att {tot['id2att']}%")
    print(f"       vs 2025: {tot['attended_final']/HIST_ATT:.2f}x attendees on {tot['spend']/HIST_SPEND:.2f}x spend")
    print(f"       peak-hour gate load {tot['peak_gate_hr']:,}/hr vs throughput {GATE_LANES*SCANS_PER_LANE_HR:,}/hr")
    out[case] = {'totals':tot, 'channels':df.to_dict('records')}

# ------------------------------------------------------------------ #
# 5. GAIN DECOMPOSITION: where do the extra attendees actually come from?
# ------------------------------------------------------------------ #
print("\n" + "="*108)
print("GAIN DECOMPOSITION  2,050 -> stretch")
print("="*108)

# (a) budget only: 2025 mix, 2025 rates, 3.28x money, with saturation
mult_all = BUDGET / HIST_SPEND
att_budget_only = 0
for cid, h in HIST.items():
    sp = h['spend'] * mult_all
    cpl = h['cpl'] * (mult_all ** SAT[cid])
    ident = min(sp / cpl, CAP[cid])
    att_budget_only += ident * h['id2reg'] * h['reg2conf'] * h['conf2att']
att_budget_only *= (1 + HIST_WALKIN_RATE)

# (b) + mix shift, still 2025 conversion rates
df_mix, _ = run('none')
att_mix = df_mix.attended.sum() * (1 + HIST_WALKIN_RATE)

_, tb = run('base'); _, ts = run('stretch')

steps = [
    ('2025 actual',                       HIST_ATT),
    ('+ 3.28x budget, 2025 mix',          round(att_budget_only)),
    ('+ reallocated channel mix',         round(att_mix)),
    ('+ leak repair (base case)',         tb['attended_final']),
    ('+ full bets (stretch case)',        ts['attended_final']),
]
prev = None
for label, v in steps:
    d = f"{v-prev:+,}" if prev is not None else ""
    print(f"  {label:<34} {v:>8,}   {d:>9}")
    prev = v
out['decomposition'] = [{'step':l,'attendees':int(v)} for l, v in steps]

# 2025 leak waterfall (from source pack)
out['leak_waterfall_2025'] = [
    {'stage':'Landing-page sessions (anonymous)', 'n':24645},
    {'stage':'Registration form starts',          'n':5548},
    {'stage':'Completed registrations',           'n':2800},
    {'stage':'Confirmed',                         'n':2500},
    {'stage':'Verified attendees',                'n':1925},
]
print("\n2025 LEAK WATERFALL")
w = out['leak_waterfall_2025']
for i, s in enumerate(w):
    r = f"{s['n']/w[i-1]['n']*100:5.1f}%" if i else "     "
    print(f"  {s['stage']:<36} {s['n']:>7,}  {r}")

# ------------------------------------------------------------------ #
# 6. PER-BET CONTRIBUTION (leave-one-out against the stretch case)
# ------------------------------------------------------------------ #
def total_with(alloc=None, uplift=None, walkin=None):
    global ALLOC
    keep = ALLOC
    if alloc: ALLOC = alloc
    up = uplift or UPLIFT['stretch']
    rows = []
    for cid, a in ALLOC.items():
        h = HIST[cid]; spend = BUDGET*a; mult = spend/h['spend']
        cpl = h['cpl']*(mult**SAT[cid]); ident = min(spend/cpl, CAP[cid])
        i2r = min(h['id2reg']+up['id2reg'], CEIL['id2reg'])
        r2c = min(h['reg2conf']+up['reg2conf'], CEIL['reg2conf'])
        c2a = min(h['conf2att']+up['conf2att'], CEIL['conf2att'])
        rows.append(ident*i2r*r2c*c2a)
    ALLOC = keep
    return sum(rows) + (WALKIN['stretch'] if walkin is None else walkin)

full = total_with()
# 2025 mix at the new budget (what the three channel bets replace)
mix2025 = {k: HIST[k]['spend']/HIST_SPEND for k in ALLOC}
no_b2   = total_with(uplift={**UPLIFT['stretch'], 'conf2att':0.0})
no_b5   = total_with(walkin=round(HIST_WALKIN_RATE*(full-WALKIN['stretch'])))
no_mix  = total_with(alloc=mix2025)

print("\n" + "="*108)
print("PER-BET CONTRIBUTION (leave-one-out vs the stretch case)")
print("="*108)
_, ts2 = run('stretch')
df_s, _ = run('stretch')
ch = dict(zip(df_s.campaign_id, df_s.attended))
h25 = {k: HIST[k]['att'] for k in HIST}
print(f"  {'bet':<34}{'attendees':>11}{'vs 2025':>10}   basis")
for cid, nm in [('C04','B1 College Partnership Engine'),('C05','B3 Referral Flywheel'),
                ('C01','B4 Ambassadors on output pay')]:
    print(f"  {nm:<34}{ch[cid]:>11,.0f}{ch[cid]-h25[cid]:>+10,.0f}   channel bet — new audience")
print(f"  {'B2 Show-up Engine':<34}{full-no_b2:>11,.0f}{'':>10}   conversion bet — lifts every channel above")
print(f"  {'B5 Gate-side & last-mile':<34}{full-no_b5:>11,.0f}{'':>10}   conversion bet — walk-ins")
print(f"  {'(mix reallocation overall)':<34}{full-no_mix:>11,.0f}{'':>10}   vs keeping the 2025 channel split")
print(f"\n  stretch total {full:,.0f}   other channels (C07/C02/C06/C03) "
      f"{sum(ch[c] for c in ['C07','C02','C06','C03']):,.0f}")

out['bet_contribution'] = {
  'B1': round(ch['C04']), 'B3': round(ch['C05']), 'B4': round(ch['C01']),
  'B2': round(full-no_b2), 'B5': round(full-no_b5),
  'other_channels': round(sum(ch[c] for c in ['C07','C02','C06','C03'])),
  'mix_reallocation_overall': round(full-no_mix),
  'note':'B1/B3/B4 are channel totals and sum with the other channels to the attributed total. '
         'B2 is embedded inside those channel numbers (it raises confirmed->attended everywhere), '
         'so it is not added again. B5 is the walk-in line.'}

with open('data/model.json','w') as f: json.dump(out, f, indent=1, default=str)
print("\nwrote data/model.json")
