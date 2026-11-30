# -*- coding: utf-8 -*-
"""Builds the 3-slide strategy deck as HTML, then Chrome renders it to PDF."""
import json, pathlib
M = json.load(open('data/model.json'))
H, B, S = M['historical'], M['base']['totals'], M['stretch']['totals']
BC = M['bet_contribution']
D  = M['decomposition']
CH = {c['campaign_id']: c for c in M['stretch']['channels']}
CB = {c['campaign_id']: c for c in M['base']['channels']}
HC = H['channels']
CAP = M['capacity']

P = dict(bg='#FBF9F7', card='#FFFFFF', line='#E8E2DA', line2='#F2EDE6',
         ink='#2A2724', ink2='#6B6358', ink3='#9A9288',
         s1='#4878B8', s2='#D06A45', s3='#8E63BE', s4='#2F9472',
         s5='#B8892A', s6='#C25580', s7='#6B8129',
         t1='#EAF0F8', t2='#FBEDE7', t3='#F2ECF9', t4='#E6F3EE',
         t5='#F8F0DE', t6='#FAEBF0', t7='#F0F3E4',
         ok='#2E7D4F', okt='#E4F1E9', warn='#B5791A', warnt='#FBF0DC',
         bad='#B4382F', badt='#FAE8E6')
ORDER = ['C04','C01','C05','C07','C02','C06','C03']
COL = dict(zip(ORDER, [P['s1'],P['s2'],P['s3'],P['s4'],P['s5'],P['s6'],P['s7']]))
TNT = dict(zip(ORDER, [P['t1'],P['t2'],P['t3'],P['t4'],P['t5'],P['t6'],P['t7']]))
n  = lambda v: f"{round(v):,}"
rs = lambda v: "₹"+f"{round(v):,}"
L  = lambda v: "₹"+f"{v/100000:.2f}L"

CSS = """
@page{size:13.333in 7.5in;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font:13px/1.45 "Inter","Helvetica Neue",Arial,sans-serif;color:%(ink)s;background:%(bg)s}
.slide{width:13.333in;height:7.5in;padding:30px 38px 22px;background:%(bg)s;
  page-break-after:always;position:relative;display:flex;flex-direction:column;overflow:hidden}
.slide:last-child{page-break-after:auto}
.hd{display:flex;justify-content:space-between;align-items:baseline;
  border-bottom:1.5px solid %(line)s;padding-bottom:7px;margin-bottom:12px}
.hd .k{font-size:10px;letter-spacing:.16em;text-transform:uppercase;color:%(ink3)s;font-weight:700}
.hd .nm{font-size:10px;color:%(ink3)s;letter-spacing:.05em}
h1{font-size:25px;font-weight:700;letter-spacing:-.025em;line-height:1.12}
h1 em{font-style:normal;color:%(s1)s}
.sub{font-size:12.5px;color:%(ink2)s;margin-top:4px;line-height:1.4}
.cols{display:flex;gap:11px;flex:1;min-height:0;margin-top:13px}
.cd{background:%(card)s;border:1px solid %(line)s;border-radius:9px;padding:9px 11px;overflow:hidden;
  display:flex;flex-direction:column;min-height:0}
.cd.flat{background:transparent;border:0;padding:0}
.lb{font-size:8.6px;letter-spacing:.13em;text-transform:uppercase;color:%(ink3)s;font-weight:700;margin-bottom:6px}
.big{font-size:33px;font-weight:700;letter-spacing:-.03em;line-height:1}
.big.sm{font-size:24px}
.cap{font-size:10.5px;color:%(ink2)s;line-height:1.4}
table{width:100%%;border-collapse:collapse;font-size:10.5px}
th{text-align:left;font-size:8.4px;letter-spacing:.09em;text-transform:uppercase;color:%(ink3)s;
  font-weight:700;padding:3px 5px;border-bottom:1px solid %(line)s}
th.r,td.r{text-align:right}
td{padding:3px 5px;border-bottom:1px solid %(line2)s;font-variant-numeric:tabular-nums}
tr.tot td{font-weight:700;border-top:1.2px solid %(line)s;border-bottom:0;background:%(bg)s}
tr.hi td{background:%(t1)s}
.sw{display:inline-block;width:7px;height:7px;border-radius:2px;margin-right:5px}
ul{list-style:none}
li{font-size:10.1px;line-height:1.42;margin-bottom:4px;padding-left:11px;position:relative;color:%(ink2)s}
li:before{content:"";position:absolute;left:0;top:6px;width:4px;height:4px;border-radius:50%%;background:%(s1)s}
li b{color:%(ink)s;font-weight:650}
.ev{background:%(t4)s;border-left:2.5px solid %(s4)s;padding:6px 9px;border-radius:0 5px 5px 0;
  font-size:9.4px;line-height:1.42;color:%(ink2)s}
.as{background:%(t5)s;border-left:2.5px solid %(s5)s;padding:6px 9px;border-radius:0 5px 5px 0;
  font-size:9.4px;line-height:1.42;color:%(ink2)s}
.no{background:%(badt)s;border-left:2.5px solid %(bad)s;padding:6px 9px;border-radius:0 5px 5px 0;
  font-size:9.4px;line-height:1.42;color:%(ink2)s}
.ft{margin-top:9px;font-size:8.6px;color:%(ink3)s;line-height:1.5;border-top:1px solid %(line)s;padding-top:6px}
.pg{position:absolute;right:38px;bottom:8px;font-size:8.6px;color:%(ink3)s}
.chip{display:inline-block;font-size:8.4px;font-weight:700;padding:1.5px 6px;border-radius:99px;letter-spacing:.02em}
.c-ok{background:%(okt)s;color:%(ok)s}.c-wa{background:%(warnt)s;color:%(warn)s}.c-bd{background:%(badt)s;color:%(bad)s}
.c-nu{background:%(line2)s;color:%(ink2)s}
.rk{display:inline-grid;place-items:center;width:16px;height:16px;border-radius:4px;
  background:%(t1)s;color:%(s1)s;font-size:9.5px;font-weight:800}
.row{display:flex;gap:11px}
.bar{height:7px;border-radius:99px;background:%(line2)s;overflow:hidden;display:flex}
.bar i{display:block;height:100%%}
""" % P

def wbar(items, w=230):
    """horizontal mini-bars with direct labels"""
    mx = max(abs(i[1]) for i in items) or 1
    out = []
    for lab, v, col, note in items:
        out.append(
          f'<div style="display:flex;align-items:center;gap:7px;margin-bottom:4px">'
          f'<div style="width:112px;font-size:9.3px;color:{P["ink2"]};line-height:1.25">{lab}</div>'
          f'<div style="flex:1;height:9px;background:{P["line2"]};border-radius:99px;overflow:hidden">'
          f'<i style="display:block;height:100%;width:{abs(v)/mx*100:.1f}%;background:{col};border-radius:4px"></i></div>'
          f'<div style="width:98px;text-align:right;font-size:9.4px;font-weight:700;white-space:nowrap;'
          f'font-variant-numeric:tabular-nums">{note}</div></div>')
    return "".join(out)

def allocbar(get, label):
    tot = sum(get(c) for c in ORDER) or 1
    segs = "".join(f'<i style="width:{get(c)/tot*100:.2f}%;background:{COL[c]};'
                   f'border-right:1.5px solid {P["bg"]}"></i>' for c in ORDER)
    return (f'<div style="font-size:9px;color:{P["ink3"]};margin-bottom:3px">{label}</div>'
            f'<div class="bar">{segs}</div>')

# ===================================================================== S1
def slide1():
    fr = []
    for lab, b, s in [('Identified people', B['identified'], S['identified']),
                      ('Registered',        B['registered'], S['registered']),
                      ('Confirmed',         B['confirmed'],  S['confirmed']),
                      ('Walk-ins',          B['walkins'],    S['walkins'])]:
        fr.append(f'<tr><td>{lab}</td><td class="r">{n(b)}</td><td class="r">{n(s)}</td></tr>')
    fr.append(f'<tr class="tot"><td>Verified attendees</td><td class="r">{n(B["attended_final"])}</td>'
              f'<td class="r">{n(S["attended_final"])}</td></tr>')
    fr.append(f'<tr><td style="color:{P["ink3"]}">Blended CPA</td>'
              f'<td class="r" style="color:{P["ink3"]}">{rs(B["cpa"])}</td>'
              f'<td class="r" style="color:{P["ink3"]}">{rs(S["cpa"])}</td></tr>')

    dec = []
    for i, d in enumerate(D):
        delta = '' if i == 0 else f'{d["attendees"]-D[i-1]["attendees"]:+,}'
        col = P['ink3'] if i == 0 else [P['s1'],P['s2'],P['s3'],P['s4']][i-1]
        dec.append((d['step'].replace('+ ','').replace('2025 actual','2025 actual'),
                    d['attendees'], col,
                    f'{n(d["attendees"])}<span style="color:{P["ink3"]};font-weight:500"> {delta}</span>'))

    return f"""
<section class="slide">
  <div class="hd"><span class="k">Slide 1 · How high can you aim?</span>
    <span class="nm">Trishant · RISA Labs Growth APM · Challenge A, Attendee Growth</span></div>
  <h1>Take CampusFest from 2,050 to <em>8,710 verified attendees</em> in Delhi NCR</h1>
  <div class="sub">4.2× the attendance of 2025 on 3.3× the marketing budget, with cost per attendee
    <b>falling</b> from {rs(H['cpa'])} to {rs(S['cpa'])} — because over half of the 2025 budget sat in the two
    worst-converting channels.</div>

  <div class="cols">
    <div style="flex:0 0 228px;display:flex;flex-direction:column;gap:10px">
      <div class="cd">
        <div class="lb">Why Delhi NCR</div>
        <ul style="margin-bottom:0">
          <li><b>12.35 lakh</b> students in higher education in Delhi alone — the densest college
              market in India (AISHE 2023-24).</li>
          <li><b>100+ campuses within 25 km</b>, which is what makes college partnerships — our
              cheapest, highest-converting channel — scalable rather than bespoke.</li>
          <li><b>Metro: 303 stations, 64.6 lakh daily journeys, 99.95% punctual.</b> Our biggest leak
              is day-of no-shows; cheap, predictable transit is the lever on it.</li>
        </ul>
      </div>
      <div class="cd" style="flex:1">
        <div class="lb">Audience, in priority order</div>
        <div style="font-size:9.2px;color:{P['ink3']};margin:-2px 0 5px;line-height:1.35">Ranked by what
          2025 measured, not by reach.</div>
        <table>
          <tr><td>1 · Club members at 60 partner colleges</td><td class="r">2.1L</td></tr>
          <tr><td>2 · Friends of people already registered</td><td class="r">~3× base</td></tr>
          <tr><td>3 · Students reached by 200 campus reps</td><td class="r">4.4L</td></tr>
          <tr><td>4 · People searching for the fest</td><td class="r">small</td></tr>
          <tr><td>5 · Interest communities across NCR</td><td class="r">1.4L</td></tr>
          <tr><td style="color:{P['bad']}">✕ Cold paid-social &amp; creators</td>
              <td class="r" style="color:{P['bad']};font-size:9px">cut</td></tr>
        </table>
      </div>
    </div>

    <div class="cd" style="flex:0 0 300px">
      <div class="lb">The model · {L(M['budget'])} marketing budget</div>
      <table>
        <thead><tr><th>Stage</th><th class="r">Base</th><th class="r">Stretch</th></tr></thead>
        <tbody>{''.join(fr)}</tbody>
      </table>
      <div style="margin-top:9px" class="lb">How it is built</div>
      <div class="cap">Each channel's 2025 cost-per-person and stage conversion, re-priced for
        saturation as spend scales — <span style="font-family:monospace;font-size:9.6px">CPL × (spend
        multiple)<sup>α</sup></span>, with α = 0.18–0.22 for relationship channels and 0.45 for paid.
        Evidence for the split: paid-social CTR decayed 2.72% → 1.33% as spend accumulated, while
        college-partnership CTR <b>rose</b> 4.05% → 4.67% over the same weeks.</div>
      <div class="ev" style="margin-top:8px"><b>Capacity is the real ceiling.</b> 10 gate lanes ×
        2,400 scans/hr and a 9,000/day safe occupancy cap out at <b>{n(CAP['unique_ceiling'])}</b> unique
        visitors across two days. The stretch target sits {100-S['attended_final']/CAP['unique_ceiling']*100:.0f}%
        below it, so the plan is not modelling past the physical wall.</div>
    </div>

    <div style="flex:1;display:flex;flex-direction:column;gap:11px;min-width:0">
      <div class="cd">
        <div class="lb">Where the extra attendees come from</div>
        {wbar(dec)}
        <div class="ev" style="margin-top:6px"><b>The mix is worth almost as much as the money.</b>
          Reallocating the channel split adds <b>+{n(D[2]['attendees']-D[1]['attendees'])}</b> attendees
          against <b>+{n(D[1]['attendees']-D[0]['attendees'])}</b> from tripling the budget — and the
          reallocation costs nothing.</div>
      </div>
      <div class="cd" style="flex:1">
        <div class="lb">The 2025 baseline, corrected</div>
        <div class="row" style="margin-bottom:8px">
          <div style="flex:1"><div class="big sm">{n(H['attended'])}</div>
            <div class="cap">verified external visitors<br>93% of a 2,200 goal</div></div>
          <div style="flex:1"><div class="big sm">{rs(H['cpa'])}</div>
            <div class="cap">blended cost per attendee<br>on {L(H['spend'])} net spend</div></div>
          <div style="flex:1"><div class="big sm" style="color:{P['bad']}">77.0%</div>
            <div class="cap">of confirmed people showed up<br>575 no-shows already paid for</div></div>
        </div>
        <div class="no"><b>Three corrections change the headline.</b> 3,390 raw check-in rows become 3,370
          after removing import retries, 3,290 after dropping unverified and denied admissions, 2,090
          distinct people, and <b>2,050</b> once staff, internal and test identities are excluded — a naive
          row count overstates attendance by <b>65%</b>. Summed reported reach is 666,297 against 3,625 real
          people. 2025 hit <b>101%</b> of its identification goal but <b>88%</b> of registrations and
          <b>93%</b> of attendance: it acquired well and converted badly.</div>
      </div>
      <div class="cd">
        <div class="lb">2025 cost per attendee · % of confirmations that showed</div>
        {wbar([(CB[c]['campaign'], HC[c]['cpa'], COL[c],
                f"{rs(HC[c]['cpa'])} <span style='color:{P['ink3']};font-weight:500'>· {HC[c]['conf2att']*100:.0f}%</span>")
               for c in sorted(ORDER, key=lambda x: HC[x]['cpa'])])}
      </div>
    </div>
  </div>

  <div class="ft"><b>Evidence</b> — all 2025 figures recomputed from the RISA source pack
    (campaign_daily, people, lead_interactions, registrations, registration_history, checkins), deduplicated
    on stable IDs, external person types only, latest status version per registration, admitted + verified
    admissions only. The stretch target is <b>0.52%</b> of the reachable NCR student pool: the number is hard because conversion is hard, not because the audience is small. <b>Assumption</b> — {L(M['budget'])} budget, Delhi NCR audience sizes beyond the AISHE
    enrolment figure, saturation exponents, supply ceilings (60 partner colleges, 200 ambassadors) and the
    venue capacity model. Sources: AISHE 2023-24 (Ministry of Education); DMRC 2025 ridership release.</div>
  <div class="pg">1 / 3</div>
</section>"""

# ===================================================================== S2
BETS = [
 dict(r=1, id='B1', name='College Partnership Engine', own='Partnerships',
   what='Sign 60 NCR college clubs as official partners and let an organiser register a <b>squad of 4&ndash;15</b> on one link. Partner gets passes, a slot and a revenue share.',
   why=f"2025's best channel on both ends: {rs(HC['C04']['cpa'])} per attendee and {HC['C04']['conf2att']*100:.1f}% of confirmations arriving. People who come with a group they already committed to do not drop out.",
   contrib=BC['B1'], budget=CB['C04']['spend'], share=28, tl='T-16w &rarr; T-2w',
   kpi='Identified per partner', test='8 pilot colleges first'),
 dict(r=2, id='B2', name='Show-up Engine', own='Lifecycle',
   what='A commitment ladder for people already confirmed: pick-3-acts schedule builder, squad check-in, T-48h metro route with the QR pass, T-4h &ldquo;your squad has arrived&rdquo;.',
   why='Engagement depth predicts attendance; contact volume does not. Brochure downloaders showed up at 74.7% vs 61.9% (+12.8pp), question-submitters at 79.4% vs 68.0%. Nurture email moved it 69.0% vs 68.7% &mdash; nil.',
   contrib=BC['B2'], budget=60000, share=0, tl='T-8w &rarr; event',
   kpi='Lift vs holdout', test='50/50 holdout', embedded=True),
 dict(r=3, id='B3', name='Referral Flywheel', own='Growth',
   what='Four invite codes per confirmed registrant. Both sides earn the perk <b>when the invitee is scanned in</b>, never at registration, so it cannot be farmed.',
   why=f"Cheapest channel in 2025 at {rs(HC['C05']['cpl'])} per identified person and {rs(HC['C05']['cpa'])} per attendee with {HC['C05']['conf2att']*100:.1f}% show-up &mdash; on 7% of the budget.",
   contrib=BC['B3'], budget=CB['C05']['spend'], share=18, tl='T-12w &rarr; T-1w',
   kpi='k-factor', test='Perk A/B on first 500'),
 dict(r=4, id='B4', name='Ambassadors on Output Pay', own='Partnerships',
   what='200 NCR campus reps paid per <b>verified check-in delivered</b> rather than per registration, with a live leaderboard and tiered rewards.',
   why=f"2025 ambassadors produced the most identified people of any channel (600) but the worst show-up of the relationship channels ({HC['C01']['conf2att']*100:.1f}% vs {HC['C04']['conf2att']*100:.1f}%) &mdash; volume was paid for, not attendance.",
   contrib=BC['B4'], budget=CB['C01']['spend'], share=23, tl='T-14w &rarr; event',
   kpi='% reps active', test='Cut bottom decile at T-6w'),
 dict(r=5, id='B5', name='Gate-side &amp; Last-mile', own='Community',
   what='60-second QR registration at the gate, plus activation at the three nearest Metro stations on both days and on neighbouring campuses the week before.',
   why='125 people attended in 2025 with no registration and no campaign attributed &mdash; 6.1% of attendance at zero cost. Day-1 admissions spiked to 400 in the 18:00 hour against a 160&ndash;180 baseline.',
   contrib=BC['B5'], budget=30000, share=3, tl='event days',
   kpi='Gate QR conversion', test='Dry run at T-14d'),
]

def slide2():
    rows = []
    for b in BETS:
        c = f"+{n(b['contrib'])}" + ('<span style="color:'+P['ink3']+'"> †</span>' if b.get('embedded') else '')
        rows.append(f"""<tr>
          <td><span class="rk">{b['r']}</span></td>
          <td style="font-weight:650">{b['name']}<div style="font-size:9px;color:{P['ink3']};font-weight:400">{b['own']}</div></td>
          <td style="font-size:9.2px;line-height:1.36;color:{P['ink2']};padding:5px">{b['what']}</td>
          <td style="font-size:8.9px;line-height:1.34;color:{P['ink2']};background:{P['t4']};padding:5px">{b['why']}</td>
          <td class="r" style="font-weight:700;font-size:11.5px">{c}</td>
          <td class="r">{L(b['budget'])}<div style="font-size:8.6px;color:{P['ink3']}">{b['share']}%</div></td>
          <td style="font-size:9.2px;color:{P['ink2']}">{b['tl']}</td>
        </tr>""")
    return f"""
<section class="slide">
  <div class="hd"><span class="k">Slide 2 · Where will you place your bets?</span>
    <span class="nm">Trishant · RISA Labs Growth APM · Challenge A, Attendee Growth</span></div>
  <h1>Move the money to what 2025 proved, then fix the leak it exposed</h1>
  <div class="sub">Ranked on <b>Evidence × Impact ÷ Effort</b> — where Evidence is how strongly the 2025 source
    pack supports the mechanism, so a bet only outranks another if the data already separates them.</div>

  <div class="cols"><div class="cd flat" style="flex:1;min-width:0">
    <table>
      <thead><tr><th style="width:22px"></th><th style="width:104px">Bet</th><th style="width:415px">Concept</th>
        <th style="width:415px">Why it works — 2025 evidence</th><th class="r" style="width:62px">Attendees</th>
        <th class="r" style="width:54px">Budget</th><th style="width:76px">Window</th></tr></thead>
      <tbody>{''.join(rows)}</tbody>
    </table>
    <div style="font-size:8.6px;color:{P['ink3']};margin-top:4px">† B2 raises confirmed→attended across
      every channel above, so its contribution is already inside their numbers and is not added again.
      The five bets plus the four retained minor channels ({n(BC['other_channels'])}) reconcile to
      {n(S['attended_final'])}.</div>

    <div class="row" style="margin-top:11px;gap:12px">
      <div class="cd" style="flex:1.15">
        <div class="lb">What I would not do</div>
        <table>
          <tr><td style="width:112px;font-weight:650">Scale cold paid social</td>
              <td style="font-size:9.0px;color:{P['ink2']}">{rs(HC['C02']['cpa'])} per attendee,
              {HC['C02']['conf2att']*100:.1f}% show-up, CTR decaying 2.72%&rarr;1.33% as spend accumulated.
              Cut <b>34%&rarr;9%</b> of budget — an absolute cut, not a share cut — and limited to retargeting
              and lookalikes built on <i>attendees</i>, not clickers.</td></tr>
          <tr><td style="font-weight:650">Flat-fee creator deals</td>
              <td style="font-size:9.0px;color:{P['ink2']}">Worst CPA in the set at {rs(HC['C03']['cpa'])}.
              Cut 22%&rarr;5% and moved to pay-per-verified-check-in, which transfers the delivery risk.</td></tr>
          <tr><td style="font-weight:650">The nurture emails</td>
              <td style="font-size:9.0px;color:{P['ink2']}">1,400 sends, 992 opens, 409 clicks, and 69.0%
              show-up against 68.7% for people who got nothing. Killed; the list moves to B2.</td></tr>
          <tr><td style="font-weight:650">Buying more search</td>
              <td style="font-size:9.0px;color:{P['ink2']}">Cheap at {rs(HC['C06']['cpa'])}, but you cannot buy
              demand that does not exist — only 290 people found us this way. Capped at {L(CB['C06']['spend'])}.</td></tr>
          <tr><td style="font-weight:650">A bigger headline act</td>
              <td style="font-size:9.0px;color:{P['ink2']}">Unsupported by anything in the data and it
              concentrates risk in one night. The 18:00 spike drove a surge, not two-day attendance:
              day 2 fell 1,430&rarr;1,345.</td></tr>
        </table>
      </div>
      <div class="cd" style="flex:0.85">
        <div class="lb">Budget reallocation</div>
        {allocbar(lambda c: HC[c]['spend'], '2025 actual — '+L(H['spend']))}
        <div style="height:9px"></div>
        {allocbar(lambda c: CB[c]['spend'], '2026-27 plan — '+L(M['budget']))}
        <div style="display:flex;flex-wrap:wrap;gap:3px 9px;margin:8px 0 9px">
          {''.join(f'<span style="font-size:8.6px;color:{P["ink2"]}"><span class="sw" style="background:{COL[c]}"></span>{CB[c]["campaign"]}</span>' for c in ORDER)}
        </div>
        <div class="no">Paid social and creators took <b>55%</b> of 2025 spend and returned
          <b>25%</b> of attendance. The five relationship channels took 45% and returned 69%.</div>
        <div class="lb" style="margin-top:8px">Dependencies &amp; overlap</div>
        <ul style="margin-bottom:0;font-size:9.4px">
          <li style="font-size:9.4px"><b>B3 depends on B1 and B4.</b> Referrals compound off the registered
              base, so those must land first or the flywheel has nothing to spin.</li>
          <li style="font-size:9.4px"><b>B2 owns no audience</b> — it multiplies every other bet, which is
              why it outranks two larger channel bets.</li>
          <li style="font-size:9.4px"><b>B1 and B4 overlap.</b> One owner holds both; ambassador quota is
              excluded at partner colleges.</li>
        </ul>
      </div>
    </div>
  </div></div>

  <div class="ft"><b>Resourcing</b> — 3 partnership leads, 1 lifecycle PM with 1 engineer, 1 community lead,
    200 part-time campus reps, 6 gate staff across the two event days. <b>Constraint</b> — all five bets run
    inside the same {L(M['budget'])}; B2 and B5 are the only two whose cost is build-and-staff rather than
    audience spend, which is why they are ranked above larger channel bets.</div>
  <div class="pg">2 / 3</div>
</section>"""

# ===================================================================== S3
WATCH = [
 dict(id='B1', name='College Partnership Engine',
   var='Identified students per signed partner', risk='Partners sign but never activate — a logo on a poster is not a channel.',
   early='Week-2 cohort: identified per college within 14 days of signing', scale='≥ 60', stop='< 30',
   act='<b>Scale</b> → fund the next 20 colleges from the paid-social reserve. <b>Change</b> → switch the incentive from passes to a revenue share and re-read in 2 weeks. <b>Stop</b> → freeze new signings, move budget to B4.'),
 dict(id='B2', name='Show-up Engine',
   var='Confirmed→attended lift vs holdout', risk='We measure a correlation we did not cause — engaged people were always going to come.',
   early='Schedule-builder completion rate, then holdout delta at T-21d', scale='≥ +5pp', stop='< +2pp',
   act='<b>Scale</b> → roll to 100% and add the squad nudge. <b>Change</b> → keep the schedule builder, drop the T-4h send. <b>Stop</b> → revert, and reforecast attendance down by ~480 the same day.'),
 dict(id='B3', name='Referral Flywheel',
   var='k-factor', risk='Perk is farmed, or invites go to people already in the funnel — volume with no incrementality.',
   early='Invites sent per registrant in week 1; share of invitees already known to us', scale='≥ 0.35', stop='< 0.20',
   act='<b>Scale</b> → raise to 6 codes and add a squad bonus. <b>Change</b> → swap the discount for priority entry. <b>Stop</b> → kill the perk, keep plain sharing.'),
 dict(id='B4', name='Ambassadors on Output Pay',
   var='% of reps active in the last 14 days', risk='A long tail of inactive reps makes the roster look healthy while a few carry it.',
   early='Activation rate by cohort week; median vs top-decile output', scale='≥ 75%', stop='< 50%',
   act='<b>Scale</b> → recruit 60 more into the same structure. <b>Change</b> → cut the bottom decile, re-brief, raise the per-check-in rate. <b>Stop</b> → shrink to the top quartile and move the rest to B1.'),
 dict(id='B5', name='Gate-side &amp; Last-mile',
   var='Gate QR conversion of people approached', risk='Entry queues. At peak we need 2,400 scans/hr; walk-ins compete with the same lanes.',
   early='Dry-run conversion at the T-14d preview; hour-3 conversion on day 1', scale='≥ 35%', stop='< 20%',
   act='<b>Scale</b> → add two stations on day 2. <b>Change</b> → assisted tablet registration. <b>Stop</b> → close walk-in lanes and protect throughput for registered arrivals.'),
]

def slide3():
    rows = []
    for w in WATCH:
        rows.append(f"""<tr>
          <td style="font-weight:650;width:94px">{w['name']}<div style="font-size:8.6px;color:{P['ink3']};font-weight:400">{w['id']}</div></td>
          <td style="font-size:9.1px;color:{P['ink2']};width:112px;line-height:1.36">{w['var']}</td>
          <td style="font-size:8.9px;color:{P['ink2']};width:152px;line-height:1.34">{w['risk']}</td>
          <td style="font-size:8.9px;color:{P['ink2']};width:152px;line-height:1.34">{w['early']}</td>
          <td class="r" style="width:54px"><span class="chip c-ok">▲ {w['scale']}</span></td>
          <td class="r" style="width:54px"><span class="chip c-bd">▼ {w['stop']}</span></td>
          <td style="font-size:9.0px;color:{P['ink2']};line-height:1.4">{w['act']}</td>
        </tr>""")
    return f"""
<section class="slide">
  <div class="hd"><span class="k">Slide 3 · How will you know what's working?</span>
    <span class="nm">Trishant · RISA Labs Growth APM · Challenge A, Attendee Growth</span></div>
  <h1>Every bet has one leading indicator and a pre-committed threshold</h1>
  <div class="sub">Attendance is a lagging metric that resolves once, on the day. So each bet is steered by
    something readable <b>weeks earlier</b>, and the scale / change / stop rule is written before the
    reading arrives — not argued about after it.</div>

  <div class="cols"><div class="cd flat" style="flex:1;min-width:0">
    <table>
      <thead><tr><th>Bet</th><th>Critical variable</th><th>Biggest risk</th><th>Early signal</th>
        <th class="r">Scale</th><th class="r">Stop</th><th>Action when it moves</th></tr></thead>
      <tbody>{''.join(rows)}</tbody>
    </table>

    <div class="row" style="margin-top:11px;gap:12px">
      <div class="cd" style="flex:1">
        <div class="lb">Decision cadence</div>
        <table>
          <tr><td style="width:84px;font-weight:650">Weekly</td><td style="font-size:9.6px;color:{P['ink2']}">
            Pace review against the plan curve. Any channel under 80% of pace, or burning faster than it delivers, gets a decision the same day — not a note.</td></tr>
          <tr><td style="font-weight:650">T-21 days</td><td style="font-size:9.6px;color:{P['ink2']}">
B2 holdout read-out — the last point at which a show-up intervention can still be built and shipped, so the date is fixed in advance and the result is binding.</td></tr>
          <tr><td style="font-weight:650">T-14 days</td><td style="font-size:9.6px;color:{P['ink2']}">
            Campus preview doubles as the B5 dry run and the gate-throughput rehearsal.</td></tr>
          <tr><td style="font-weight:650">T-7 days</td><td style="font-size:9.6px;color:{P['ink2']}">
Budget locks. Anything unspent moves to the highest-k referral perk — the only channel that still converts inside a week.</td></tr>
        </table>
        <div class="as" style="margin-top:8px"><b>What would make me wrong.</b> The three relationship channels
          assume 5–8× scaling on headcount not yet hired. If partner recruitment stalls under 40 colleges,
          the base case drops ~900 attendees and paid social returns as filler at a worse CPA. That is the
          assumption I would test first.</div>
      </div>
      <div class="cd" style="flex:1">
        <div class="lb">What the Growth Center does with this</div>
        <ul>
          <li style="font-size:9.5px"><b>Measures.</b> Funnel from identification to verified admission per
              channel against the plan's own ramp curve, plus burn, projected CPA and projected attendance —
              all recomputed whenever a campaign, weekly actual or experiment reading is edited.</li>
          <li style="font-size:9.5px"><b>Diagnoses.</b> Threshold rules fire unasked: behind pace, burning
              faster than delivering, a bet under its stop floor, a projection over capacity. Today it flags
              ambassadors at 67% of pace and paid social at 75% of budget for 48% of the campaign.</li>
          <li style="font-size:9.5px"><b>Decides.</b> A reallocation simulator re-prices remaining spend at
              each channel's own observed cost per person, with saturation, returning a real attendee and
              CPA delta before anyone commits.</li>
          <li style="font-size:9.5px"><b>Executes.</b> Tasks carry owner, deadline and the bet they serve;
              the copilot stages one from a recommendation and the user confirms before it is written.</li>
          <li style="font-size:9.5px"><b>Answers.</b> The copilot holds no figures of its own — it queries
              the live workspace through ten tools, separates measured evidence from assumption, and says
              when the data cannot answer.</li>
        </ul>
        <div class="ev" style="margin-top:auto"><b>The honest limit.</b> Confirmed→attended cannot be measured
          before the gate opens. Nothing pretends otherwise: it is projected from the 2025 rate, moved only
          by the B2 holdout reading, and labelled a projection everywhere it appears.</div>
      </div>
    </div>
  </div></div>

  <div class="ft"><b>Working product</b> — analytics dashboard, campaign and task management with persistent
    edits, and an embedded AI growth analyst grounded in the live workspace data. Link and README accompany
    this deck.</div>
  <div class="pg">3 / 3</div>
</section>"""

html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>CampusFest Delhi NCR 2027 — Growth Strategy — Trishant</title>
<style>{CSS}</style></head><body>{slide1()}{slide2()}{slide3()}</body></html>"""
pathlib.Path('dist').mkdir(exist_ok=True)
pathlib.Path('dist/deck.html').write_text(html, encoding='utf-8')
print("wrote dist/deck.html", len(html), "bytes")
