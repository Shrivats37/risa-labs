import pandas as pd, numpy as np
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 100)
P = "/mnt/user-data/uploads/RISA Labs/Attendee Dataset.xlsx"
xl = pd.ExcelFile(P)
dm = xl.parse('Daily Marketing').drop_duplicates(subset=['activity_id'])
pe = xl.parse('People').drop_duplicates(subset=['person_id'])
ie = xl.parse('Interest and Engagement').drop_duplicates(subset=['interaction_id'])
rg = xl.parse('Registrations').drop_duplicates(subset=['registration_id'])
rh = xl.parse('Registration History').drop_duplicates(subset=['history_id'])
ck = xl.parse('Check-ins').drop_duplicates(subset=['event_id'])
ext = set(pe.loc[pe.person_type=='external','person_id'])
valid = ck[(ck.result=='admitted') & (ck.verification=='verified')]
vis = set(valid.person_id) & ext
final = rh.sort_values('effective_at').groupby('registration_id').tail(1)

print("### A. DAY-1 vs DAY-2 ATTENDANCE (capacity)")
v = valid[valid.person_id.isin(ext)].copy(); v['day'] = v.occurred_at.dt.date
print(v.groupby('day').person_id.nunique())
print("peak hour load:"); v['hr']=v.occurred_at.dt.hour
print(v.groupby(['day','hr']).person_id.nunique().unstack(0).fillna(0).to_string())
both = v.groupby('person_id').day.nunique()
print("visitors attending both days:", (both==2).sum(), " one day:", (both==1).sum())

print("\n### B. NURTURE EMAIL EFFECT ON SHOW-UP (external registrants)")
rgx = rg[rg.person_id.isin(ext)].copy(); rgx['att']=rgx.person_id.isin(vis)
for et in ['nurture_email_sent','nurture_email_opened','nurture_email_clicked','brochure_download','event_question_submitted','opted_out']:
    s = set(ie.loc[ie.event_type==et,'person_id'])
    grp = rgx.person_id.isin(s)
    a = rgx[grp]; b = rgx[~grp]
    print(f"  {et:<26} n={len(a):>5} show={a.att.mean()*100:>5.1f}%   |  without n={len(b):>5} show={b.att.mean()*100:>5.1f}%")

print("\n### C. CANCELLATION / WAITLIST TIMING vs EVENT")
f = final[final.person_id.isin(ext)].copy()
f['days_before'] = (pd.Timestamp('2025-04-12') - f.effective_at).dt.days
print(f.groupby('status').days_before.describe()[['count','mean','50%','min','max']].round(1))
# churn: ever cancelled then reconfirmed
seq = rh[rh.person_id.isin(ext)].sort_values('effective_at').groupby('registration_id').status.apply(list)
rec = seq.apply(lambda s: 'cancelled' in s[:-1] and s[-1]=='confirmed').sum()
print("registrations that cancelled then re-confirmed:", rec)
print("avg status versions per registration:", round(rh.groupby('registration_id').size().mean(),2))

print("\n### D. PAID SOCIAL SATURATION — CPA by spend level")
dmx = dm.copy(); dmx['mon'] = dmx.activity_date.dt.to_period('M')
for cid in ['C02','C03','C01','C04']:
    d = dmx[dmx.campaign_id==cid]
    g = d.groupby('mon').agg(spend=('marketing_spend_inr','sum'), imp=('impressions','sum'),
        clk=('clicks','sum'), ses=('landing_page_sessions','sum'), rs=('registration_starts','sum'))
    g['CPM'] = (g.spend/g.imp*1000).round(1); g['CPC']=(g.spend/g.clk).round(1)
    g['CTR%']=(g.clk/g.imp*100).round(2); g['sess→start%']=(g.rs/g.ses*100).round(1)
    print(f"\n  {cid}:"); print(g.to_string())

print("\n### E. ATTRIBUTED vs ACTUAL — reach inflation check")
print("sum reported_reach =", f"{dm.reported_reach.sum():,}", " vs distinct identified external people =", len(ext))
print("sum landing sessions =", f"{dm.landing_page_sessions.sum():,}", " sum registration_starts =", f"{dm.registration_starts.sum():,}")
print("identified registration_start interactions =", ie[ie.event_type=='registration_start'].person_id.nunique())
print("actual distinct external registrations =", rg[rg.person_id.isin(ext)].person_id.nunique())

print("\n### F. OWNER / TEAM VIEW")
o = rg[rg.person_id.isin(ext)].copy(); o['att']=o.person_id.isin(vis)
ow = o.groupby('owner_name').agg(regs=('person_id','nunique'), att=('att','sum'))
sp = dm.groupby('owner_name').marketing_spend_inr.sum().rename('spend')
ow = ow.join(sp); ow['CPA']=(ow.spend/ow.att).round(0); ow['show%']=(ow.att/ow.regs*100).round(1)
print(ow.to_string())

print("\n### G. FUNNEL SUMMARY")
idr=len(ext); regs=rg[rg.person_id.isin(ext)].person_id.nunique()
conf=final[(final.status=='confirmed')&(final.person_id.isin(ext))].person_id.nunique()
print(f"identified {idr} -> registered {regs} ({regs/idr*100:.1f}%) -> confirmed {conf} ({conf/regs*100:.1f}%) -> attended {len(vis)}")
print(f"confirmed->attended {len(vis & set(final[(final.status=='confirmed')].person_id))/conf*100:.1f}%  incl walk-ins total {len(vis)}")
print(f"end-to-end identified->attended {len(vis)/idr*100:.1f}%")
print(f"blended CPA = {dm.marketing_spend_inr.sum()/len(vis):.0f} INR")
