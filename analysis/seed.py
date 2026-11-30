"""
Builds the seed dataset for the CampusFest Delhi NCR 2027 Growth Center.
2025 actuals come from the RISA source pack. The 2026-27 campaign-to-date is
simulated (clearly flagged) off those same per-channel rates, with realistic
mid-flight variance so the dashboard and copilot have genuine problems to find.
"""
import json, random, math
from datetime import date, timedelta
random.seed(42)

EVENT_START = date(2027,1,23); EVENT_END = date(2027,1,24)
CAMP_START  = date(2026,9,7)
TODAY       = date(2026,11,30)
WEEKS_TOTAL = 20
week_of = lambda d: (d - CAMP_START).days // 7
WEEK_NOW = week_of(TODAY)                      # 12 -> we are in week 13 (0-indexed 12)

M = json.load(open('data/model.json'))
HIST = M['historical']['channels']
PLAN = {c['campaign_id']: c for c in M['base']['channels']}
STR  = {c['campaign_id']: c for c in M['stretch']['channels']}

OWNERS = {
 'T03': dict(name='Meera Iyer',    role='Partnerships Lead'),
 'T04': dict(name='Arjun Verma',   role='Performance Marketing'),
 'T05': dict(name='Nisha Rao',     role='Community & Creators'),
 'T06': dict(name='Dev Malhotra',  role='Growth / Referrals'),
 'T07': dict(name='Kavya Nair',    role='Lifecycle & Retention'),
}
OWNER_OF = {'C04':'T03','C01':'T03','C05':'T06','C07':'T05','C02':'T04','C06':'T04','C03':'T05'}

# per-campaign mid-flight performance index vs plan (the story the data tells)
#            pace    cpl_idx  i2r_idx r2c_idx c2a_idx   note
PERF = {
 'C04': dict(pace=1.14, cpl=0.93, i2r=1.02, r2c=1.01, c2a=1.03),  # ahead on every stage
 'C01': dict(pace=0.71, cpl=1.18, i2r=0.96, r2c=0.99, c2a=0.97),  # ambassador activation problem
 'C05': dict(pace=0.82, cpl=1.04, i2r=0.93, r2c=0.98, c2a=1.01),  # k-factor below threshold
 'C07': dict(pace=1.03, cpl=0.97, i2r=1.01, r2c=1.00, c2a=1.02),
 'C02': dict(pace=1.26, cpl=1.22, i2r=0.91, r2c=0.96, c2a=0.88),  # overspending, converting badly
 'C06': dict(pace=0.95, cpl=0.88, i2r=1.03, r2c=1.01, c2a=1.02),
 'C03': dict(pace=0.88, cpl=1.15, i2r=0.94, r2c=0.97, c2a=0.92),
}

# S-curve share of total campaign volume landing by week w (registrations ramp late)
def scurve(w, k=0.40, mid=12.5):
    return 1/(1+math.exp(-k*(w-mid)))
NORM = scurve(WEEKS_TOTAL-1) - scurve(-1)
def share(w): return (scurve(w) - scurve(-1))/NORM

campaigns, weekly, = [], []
for cid, p in PLAN.items():
    h = HIST[cid]; perf = PERF[cid]; oid = OWNER_OF[cid]
    plan_spend = p['spend']
    cpl   = p['cpl'] * perf['cpl']
    i2r   = min(p['id2reg']/100   * perf['i2r'], 0.96)
    r2c   = min(p['reg2conf']/100 * perf['r2c'], 0.98)
    c2a   = min(p['conf2att']/100 * perf['c2a'], 0.95)
    campaigns.append(dict(
        id=cid, name=p['campaign'], channel=p['channel'],
        owner_id=oid, owner=OWNERS[oid]['name'], status='active',
        planned_budget=plan_spend,
        plan_identified=p['identified'], plan_registered=p['registered'],
        plan_confirmed=p['confirmed'], plan_attended=p['attended'],
        stretch_attended=STR[cid]['attended'],
        hist_2025=dict(spend=h['spend'], identified=h['ident'], registered=h['reg'],
                       confirmed=h['conf'], attended=h['att'],
                       cpl=round(h['cpl']), cpa=round(h['cpa']),
                       id2reg=round(h['id2reg']*100,1), reg2conf=round(h['reg2conf']*100,1),
                       conf2att=round(h['conf2att']*100,1)),
        start_week=0, end_week=WEEKS_TOTAL-1))

    for w in range(WEEK_NOW+1):
        s_prev = share(w-1) if w else 0.0
        inc = share(w) - s_prev
        # spend is the driver; identified people fall out of spend at the
        # channel's realised CPL, so pace and burn tell a consistent story.
        spend_factor = perf['pace'] * perf['cpl']
        spend = plan_spend * inc * spend_factor * random.uniform(0.90, 1.10)
        ident = spend / cpl * random.uniform(0.93, 1.07)
        # registrations lag identification by ~1 week, attendance only materialises at the event
        reg  = ident * i2r * random.uniform(0.94,1.06)
        conf = reg * r2c
        weekly.append(dict(campaign_id=cid, week=w,
            week_start=(CAMP_START+timedelta(days=7*w)).isoformat(),
            spend=round(spend), identified=round(ident),
            registered=round(reg), confirmed=round(conf),
            impressions=round(ident*random.uniform(110,190)),
            clicks=round(ident*random.uniform(5.5,9.5)),
            sessions=round(ident*random.uniform(3.0,4.6)),
            form_starts=round(reg*random.uniform(1.35,1.65))))

# ---------------- experiments (the five bets) ----------------
experiments = [
 dict(id='B1', name='College Partnership Engine', bet_rank=1, campaign_id='C04', owner_id='T03',
  hypothesis='60 partner college clubs with group ("squad") registration deliver the cheapest attendee and the highest show-up rate, because people arrive with a group they already committed to.',
  evidence='2025: College Partnerships was best-in-class on both ends - Rs62 CPL, 90.0% identified->registered, 91.7% confirmed->attended, vs Rs274 CPA and 58.6% show-up for Paid Social.',
  metric='identified_per_partner', unit='students',
  scale_at=60, stop_below=30, current=68.4, plan_contrib=2262, stretch_contrib=2290,
  status='scale', reading_note='68.4 identified per partner across 41 signed partners, above the 60 scale threshold.'),
 dict(id='B2', name='Show-up Engine (no-show fix)', bet_rank=2, campaign_id=None, owner_id='T07',
  hypothesis='A commitment ladder (personal schedule builder, squad check-in, T-48h metro route + QR pass, T-4h squad nudge) lifts confirmed->attended, because commitment artifacts - not more email - are what correlate with showing up.',
  evidence='2025: brochure downloaders showed up at 74.7% vs 61.9% without (+12.8pp); question submitters 79.4% vs 68.0% (+11.4pp). Nurture email produced 69.0% vs 68.7% - no measurable lift across 1,400 sends.',
  metric='showup_lift_vs_holdout_pp', unit='pp',
  scale_at=5.0, stop_below=2.0, current=3.4, plan_contrib=691, stretch_contrib=1038,
  status='watch', reading_note='+3.4pp vs holdout on schedule-builder completers, n=1,240. Between thresholds - hold and re-read at T-21 days.'),
 dict(id='B3', name='Referral Flywheel (reward on check-in)', bet_rank=3, campaign_id='C05', owner_id='T06',
  hypothesis='Giving every confirmed registrant 4 invite codes and paying the perk on the invitee\'s verified check-in - not on their registration - grows attendance without rewarding junk sign-ups.',
  evidence='2025: Referrals were the cheapest channel at Rs46 CPL / Rs69 CPA with 85.9% confirmed->attended, on only 7% of budget.',
  metric='k_factor', unit='invites converting per registrant',
  scale_at=0.35, stop_below=0.20, current=0.24, plan_contrib=1700, stretch_contrib=1837,
  status='change', reading_note='k=0.24, above the stop floor but below the 0.35 scale bar. Perk is being redesigned from a discount to priority entry.'),
 dict(id='B4', name='Ambassadors on Output Pay', bet_rank=4, campaign_id='C01', owner_id='T03',
  hypothesis='Paying 200 NCR ambassadors per verified check-in delivered, rather than per registration, fixes the gap between volume and attendance.',
  evidence='2025: Ambassadors produced the most identified people (600) but the worst show-up of the relationship channels (81.2% confirmed->attended vs 91.7% for partnerships).',
  metric='active_ambassador_pct', unit='%',
  scale_at=75.0, stop_below=50.0, current=59.0, plan_contrib=1510, stretch_contrib=1707,
  status='change', reading_note='118 of 200 ambassadors active (59%). Below the 75% scale bar; the bottom decile has produced zero identified students in 3 weeks.'),
 dict(id='B5', name='Gate-side & Last-mile Capture', bet_rank=5, campaign_id=None, owner_id='T05',
  hypothesis='A 60-second QR registration at the gate plus activation at the three nearest Metro stations converts walk-up demand that currently arrives unprompted.',
  evidence='2025: 125 verified external visitors attended with no registration and no attributed campaign - 6.1% of attendance at zero acquisition cost. Day-1 admissions spiked to 400 in the 18:00 hour vs a 160-180 baseline.',
  metric='gate_qr_conversion_pct', unit='%',
  scale_at=35.0, stop_below=20.0, current=None, plan_contrib=500, stretch_contrib=1000,
  status='not_started', reading_note='Runs on event days only. No reading yet; dry run scheduled at the T-14 day campus preview.'),
]

# ---------------- tasks ----------------
T = lambda d: (TODAY+timedelta(days=d)).isoformat()
tasks = [
 ('Sign remaining 19 partner college clubs','T03','C04',T(9),'in_progress','high','B1'),
 ('Ship squad registration (group of 4-15) on the reg form','T03','C04',T(4),'in_progress','high','B1'),
 ('Cut bottom-decile ambassadors and reallocate their perk budget','T03','C01',T(2),'todo','high','B4'),
 ('Run ambassador re-activation call with the 82 inactive reps','T03','C01',T(6),'todo','high','B4'),
 ('Rebuild referral perk: priority entry instead of discount','T06','C05',T(5),'in_progress','high','B3'),
 ('Instrument k-factor by invite cohort in the dashboard','T06','C05',T(8),'todo','medium','B3'),
 ('Cap Paid Social daily budget at Rs2,400 and move to retargeting only','T04','C02',T(1),'todo','high',None),
 ('Rewrite Paid Social creative - current set is 7 weeks old','T04','C02',T(7),'todo','medium',None),
 ('Move Creator deals to pay-per-verified-check-in','T05','C03',T(12),'todo','medium',None),
 ('Kill the nurture email sequence, migrate list to the show-up engine','T07',None,T(3),'in_progress','high','B2'),
 ('Build personal schedule builder (pick 3 acts)','T07',None,T(10),'in_progress','high','B2'),
 ('Set up T-48h metro route + QR pass send','T07',None,T(14),'todo','high','B2'),
 ('Define the 50/50 holdout and lock the read-out date at T-21d','T07',None,T(2),'done','high','B2'),
 ('Shorten registration form from 9 fields to 3','T04',None,T(-4),'done','high',None),
 ('Agree gate throughput plan with ops: 10 lanes, 2,400 scans/hr','T05',None,T(16),'todo','medium','B5'),
 ('Book Metro station activation permits (3 stations, both days)','T05',None,T(20),'todo','medium','B5'),
 ('Dry-run gate QR flow at the T-14d campus preview','T05',None,T(40),'todo','medium','B5'),
 ('Weekly pace review: projected vs 7,671 base target','T04',None,T(1),'todo','high',None),
 ('Negotiate day-2 programming to close the day-1/day-2 gap','T05',None,T(18),'todo','medium',None),
 ('Audit check-in dedupe logic before the event','T04',None,T(30),'todo','high',None),
]
tasks = [dict(id=f'TK{i+1:03d}', title=t[0], owner_id=t[1], owner=OWNERS[t[1]]['name'],
              campaign_id=t[2], due=t[3], status=t[4], priority=t[5], experiment_id=t[6],
              created=TODAY.isoformat()) for i, t in enumerate(tasks)]

seed = dict(
  meta=dict(event='CampusFest Delhi NCR 2027', city='Delhi NCR',
            event_start=EVENT_START.isoformat(), event_end=EVENT_END.isoformat(),
            campaign_start=CAMP_START.isoformat(), today=TODAY.isoformat(),
            week_now=WEEK_NOW+1, weeks_total=WEEKS_TOTAL,
            days_to_event=(EVENT_START-TODAY).days, currency='INR',
            data_note='2025 figures are actuals from the RISA source pack (deduplicated, verified-admitted, external persons only). 2026-27 campaign-to-date is simulated for the prototype.'),
  targets=dict(budget=M['budget'], base_attendees=M['base']['totals']['attended_final'],
               stretch_attendees=M['stretch']['totals']['attended_final'],
               base_registered=M['base']['totals']['registered'],
               base_identified=M['base']['totals']['identified'],
               base_cpa=M['base']['totals']['cpa'], stretch_cpa=M['stretch']['totals']['cpa'],
               capacity_ceiling=M['capacity']['unique_ceiling'],
               gate_throughput_hr=M['capacity']['gate_throughput_hr']),
  hist2025=dict(spend=M['historical']['spend'], identified=M['historical']['identified'],
                registered=M['historical']['registered'], confirmed=M['historical']['confirmed'],
                attended=M['historical']['attended'], walkins=M['historical']['walkins'],
                cpa=M['historical']['cpa'],
                waterfall=M['leak_waterfall_2025'],
                notes=['3,390 raw check-in rows dedupe to 3,370; only 3,290 are admitted+verified; '
                       'those resolve to 2,090 distinct people, of whom 2,050 are external. '
                       'Reporting the raw row count would overstate attendance by 65%.',
                       'Summed reported_reach is 666,297 against 3,625 distinct identified people - '
                       'reach is not people.',
                       '2025 finished at 101% of the identified goal but 88% of registrations and '
                       '93% of verified visitors: the plan acquired well and converted badly.']),
  decomposition=M['decomposition'],
  owners=[dict(id=k, **v) for k, v in OWNERS.items()],
  campaigns=campaigns, weekly=weekly, experiments=experiments, tasks=tasks)

json.dump(seed, open('data/seed.json','w'), separators=(',',':'))
print("weeks of actuals:", WEEK_NOW+1, " weekly rows:", len(weekly))
print("days to event:", (EVENT_START-TODAY).days)
import os; print("seed.json bytes:", os.path.getsize('data/seed.json'))

# sanity: campaign-to-date rollup
agg = {}
for r in weekly:
    a = agg.setdefault(r['campaign_id'], dict(spend=0,identified=0,registered=0,confirmed=0))
    for k in a: a[k] += r[k]
print(f"\n{'cid':<5}{'spend':>9}{'budget':>9}{'burn%':>7}{'ident':>8}{'plan':>8}{'pace%':>7}{'reg':>8}")
tot_s=tot_i=0
for cid, a in agg.items():
    p = PLAN[cid]; exp = share(WEEK_NOW)
    tot_s+=a['spend']; tot_i+=a['identified']
    print(f"{cid:<5}{a['spend']:>9,}{p['spend']:>9,}{a['spend']/p['spend']*100:>6.0f}%"
          f"{a['identified']:>8,}{p['identified']:>8,}{a['identified']/(p['identified']*exp)*100:>6.0f}%{a['registered']:>8,}")
print(f"TOTAL spend {tot_s:,} of {M['budget']:,} ({tot_s/M['budget']*100:.0f}%)  identified {tot_i:,} of {M['base']['totals']['identified']:,}")
print(f"expected share of volume by week {WEEK_NOW+1}: {share(WEEK_NOW)*100:.0f}%")
