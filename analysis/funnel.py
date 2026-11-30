import pandas as pd, json, numpy as np
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 100)
P = "/mnt/user-data/uploads/RISA Labs/Attendee Dataset.xlsx"
xl = pd.ExcelFile(P)
ev   = xl.parse('Event'); tg = xl.parse('Targets'); cm = xl.parse('Campaigns')
dm   = xl.parse('Daily Marketing'); pe = xl.parse('People')
ie   = xl.parse('Interest and Engagement'); rg = xl.parse('Registrations')
rh   = xl.parse('Registration History'); ck = xl.parse('Check-ins')

print("### RAW vs DEDUPED (exact repeated stable IDs are import copies)")
for name, df, key in [('Daily Marketing',dm,'activity_id'),('Interest',ie,'interaction_id'),
                      ('Registrations',rg,'registration_id'),('RegHistory',rh,'history_id'),
                      ('Check-ins',ck,'event_id'),('People',pe,'person_id')]:
    d = df.drop_duplicates()
    dk = df.drop_duplicates(subset=[key])
    print(f"  {name:<16} raw={len(df):>6}  dedup_exact_rows={len(d):>6}  dedup_by_{key}={len(dk):>6}")

# apply dedupe
dm = dm.drop_duplicates(subset=['activity_id'])
ie = ie.drop_duplicates(subset=['interaction_id'])
rg = rg.drop_duplicates(subset=['registration_id'])
rh = rh.drop_duplicates(subset=['history_id'])
ck = ck.drop_duplicates(subset=['event_id'])
pe = pe.drop_duplicates(subset=['person_id'])

print("\n### PEOPLE BY TYPE");  print(pe.person_type.value_counts().to_dict())
print("### FIRST TOUCH SOURCE"); print(pe.first_touch_source.value_counts().to_dict())
ext = set(pe.loc[pe.person_type=='external','person_id'])
print(f"external people = {len(ext)}")

print("\n### CHECK-IN RESULT x VERIFICATION");  print(pd.crosstab(ck.result, ck.verification))
print("### SOURCE"); print(ck.source.value_counts().to_dict())

valid = ck[(ck.result=='admitted') & (ck.verification=='verified')]
vis_all = set(valid.person_id)
vis_ext = vis_all & ext
print(f"\nadmitted+verified rows={len(valid)}  distinct persons={len(vis_all)}  distinct EXTERNAL visitors={len(vis_ext)}")
print(f"  (naive row count would be {len(ck)}; naive distinct persons any-result {ck.person_id.nunique()})")
internal_vis = vis_all - ext
print(f"  non-external verified visitors excluded = {len(internal_vis)}")
print("  types of excluded:", pe[pe.person_id.isin(internal_vis)].person_type.value_counts().to_dict())

# walk-ins: verified external visitors with no registration
reg_people = set(rg.person_id)
print(f"\n### REGISTRATIONS  rows={len(rg)}  distinct persons={len(reg_people)}  external regs={len(reg_people&ext)}")
walkin_ext = vis_ext - reg_people
print(f"verified external visitors WITHOUT a registration (walk-ins) = {len(walkin_ext)}")

# final registration status per registration_id (latest effective_at)
rh_s = rh.sort_values('effective_at')
final = rh_s.groupby('registration_id').tail(1)
print("\n### FINAL REGISTRATION STATUS (latest version per registration)")
print(final.status.value_counts().to_dict())
fin_ext = final[final.person_id.isin(ext)]
print("external only:", fin_ext.status.value_counts().to_dict())

# attendance by final status
fin_ext = fin_ext.assign(attended=fin_ext.person_id.isin(vis_ext))
print("\n### SHOW-UP RATE BY FINAL STATUS (external)")
t = fin_ext.groupby('status').agg(regs=('registration_id','count'), attended=('attended','sum'))
t['show_rate'] = (t.attended/t.regs*100).round(1)
print(t)

confirmed = set(fin_ext.loc[fin_ext.status=='confirmed','person_id'])
print(f"\nconfirmed external people = {len(confirmed)}; of them attended = {len(confirmed & vis_ext)}")

print("\n### TARGETS")
print(tg.to_string())
tgt = tg.iloc[-1]
print(f"\nvs LATEST targets: identified {len(ext)}/{tgt.identified_external_people_goal}, "
      f"regs {len(reg_people&ext)}/{tgt.registration_goal}, visitors {len(vis_ext)}/{tgt.unique_external_visitors_goal}")

print("\n### SPEND")
print(f"total net spend = {dm.marketing_spend_inr.sum():,}  (budget {tgt.marketing_budget_inr:,})")
print("negative (credit) rows:", (dm.marketing_spend_inr<0).sum(), " sum of credits:", dm.loc[dm.marketing_spend_inr<0,'marketing_spend_inr'].sum())

print("\n### INTERACTION EVENT TYPES")
print(ie.event_type.value_counts().to_dict())
optouts = set(ie.loc[ie.event_type=='opted_out','person_id'])
print("opted-out people:", len(optouts), " of which external:", len(optouts & ext))

# ---------------- PER CAMPAIGN ----------------
print("\n\n### PER-CAMPAIGN FUNNEL (external people only)")
spend = dm.groupby('campaign_id').agg(spend=('marketing_spend_inr','sum'),
        impressions=('impressions','sum'), clicks=('clicks','sum'),
        reach=('reported_reach','sum'), sessions=('landing_page_sessions','sum'),
        reg_starts=('registration_starts','sum'), days=('activity_date','nunique'))

pe_ext = pe[pe.person_type=='external']
ident = pe_ext.groupby('first_campaign_id').person_id.nunique().rename('identified')
regs  = rg[rg.person_id.isin(ext)].groupby('campaign_id').person_id.nunique().rename('registrations')
# confirmed & attended by acquisition campaign
rgx = rg[rg.person_id.isin(ext)][['registration_id','person_id','campaign_id']]
fs  = final[['registration_id','status']]
m   = rgx.merge(fs, on='registration_id', how='left')
m['attended'] = m.person_id.isin(vis_ext)
conf = m[m.status=='confirmed'].groupby('campaign_id').person_id.nunique().rename('confirmed')
att  = m[m.attended].groupby('campaign_id').person_id.nunique().rename('attended')

camp = cm.set_index('campaign_id')[['campaign_name','channel','owner_name']].join(
        [spend, ident, regs, conf, att]).fillna(0)
camp['CPL']  = (camp.spend/camp.identified.replace(0,np.nan)).round(0)
camp['CPR']  = (camp.spend/camp.registrations.replace(0,np.nan)).round(0)
camp['CPA']  = (camp.spend/camp.attended.replace(0,np.nan)).round(0)
camp['id→reg%']  = (camp.registrations/camp.identified*100).round(1)
camp['reg→att%'] = (camp.attended/camp.registrations*100).round(1)
camp['CTR%'] = (camp.clicks/camp.impressions*100).round(2)
print(camp[['campaign_name','channel','spend','impressions','clicks','sessions','identified','registrations','confirmed','attended','CPL','CPR','CPA','id→reg%','reg→att%','CTR%']].to_string())

print("\nTOTALS: spend", int(camp.spend.sum()), "identified", int(camp.identified.sum()),
      "regs", int(camp.registrations.sum()), "attended", int(camp.attended.sum()))
print("unattributed external identified:", len(ext) - int(camp.identified.sum()))
print("unattributed external attended:", len(vis_ext) - int(camp.attended.sum()))

camp.to_csv('data/campaign_funnel.csv')

# ---------------- TIME SERIES ----------------
print("\n### WEEKLY PACE")
rgw = rg[rg.person_id.isin(ext)].copy(); rgw['wk'] = rgw.registered_at.dt.to_period('W').dt.start_time
w = rgw.groupby('wk').person_id.nunique()
dmw = dm.copy(); dmw['wk'] = dmw.activity_date.dt.to_period('W').dt.start_time
ws = dmw.groupby('wk').marketing_spend_inr.sum()
print(pd.concat([w.rename('regs'), ws.rename('spend')], axis=1).fillna(0).to_string())

# lead time: registration -> event
rgl = rg[rg.person_id.isin(ext)].copy()
rgl['days_before'] = (pd.Timestamp('2025-04-12') - rgl.registered_at).dt.days
rgl['att'] = rgl.person_id.isin(vis_ext)
bins = [-10,0,3,7,14,21,35,60,200]
rgl['bucket'] = pd.cut(rgl.days_before, bins)
print("\n### SHOW-UP RATE BY REGISTRATION LEAD TIME (days before event)")
lt = rgl.groupby('bucket', observed=True).agg(regs=('person_id','nunique'), att=('att','sum'))
lt['show%'] = (lt.att/lt.regs*100).round(1)
print(lt)

# engagement depth vs attendance
eng = ie[ie.person_id.isin(ext)].groupby('person_id').size().rename('actions')
rgl2 = rgl.merge(eng, left_on='person_id', right_index=True, how='left').fillna({'actions':0})
rgl2['abucket'] = pd.cut(rgl2.actions, [-1,0,1,2,3,5,8,100])
print("\n### SHOW-UP RATE BY ENGAGEMENT DEPTH (# identified actions)")
eb = rgl2.groupby('abucket', observed=True).agg(regs=('person_id','nunique'), att=('att','sum'))
eb['show%'] = (eb.att/eb.regs*100).round(1)
print(eb)
