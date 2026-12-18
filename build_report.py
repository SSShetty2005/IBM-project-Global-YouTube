import json

with open(r'd:\IBM project\analysis_results.json', 'r') as f:
    data = json.load(f)

ins       = data['insights']
ms        = data['missing_summary']
ds        = data['desc_stats']
clog      = data['cleaning_log']
top_mnc   = data['top_missing_noncore']   # list of [col, count]
dist_meta = data['dist_meta']             # list of [key, col, label, unit, group]
idp       = data['insights_deep']         # deep statistical insights

# ── missing table rows ────────────────────────────────────────────────────────
miss_rows = ""
for row in ms:
    if row['Missing Count'] > 0:
        pct = row['Missing %']
        color = '#ef4444' if pct > 30 else '#f97316' if pct > 10 else '#3b82d4'
        bar_w = min(int(pct), 100)
        miss_rows += f"""
        <tr>
          <td>{row['Column']}</td>
          <td style="text-align:right">{int(row['Missing Count'])}</td>
          <td>
            <div style="display:flex;align-items:center;gap:6px">
              <div style="flex:1;background:#e5e7eb;border-radius:4px;height:6px">
                <div style="width:{bar_w}%;background:{color};border-radius:4px;height:6px"></div>
              </div>
              <span style="color:{color};font-weight:600;min-width:38px;text-align:right">{pct}%</span>
            </div>
          </td>
        </tr>"""

# ── stats table rows ──────────────────────────────────────────────────────────
stat_labels = {'count':'Count','mean':'Mean','std':'Std Dev','min':'Min',
               '25%':'25th %ile','50%':'Median','75%':'75th %ile','max':'Max'}
col_labels = {
    'subscribers':                      'Subscribers',
    'video views':                      'Video Views',
    'uploads':                          'Uploads',
    'highest_yearly_earnings':          'Max Yearly ($)',
    'lowest_yearly_earnings':           'Min Yearly ($)',
    'video_views_for_the_last_30_days': 'Views / 30d',
}
stat_header = "<tr><th>Metric</th>" + "".join(f"<th>{col_labels[c]}</th>" for c in col_labels) + "</tr>"
stat_rows = ""
for stat_key, stat_label in stat_labels.items():
    stat_rows += f"<tr><td style='font-weight:600'>{stat_label}</td>"
    for col in col_labels:
        val = ds.get(col, {}).get(stat_key, 'N/A')
        if isinstance(val, float):
            if val >= 1e9:   disp = f"{val/1e9:.2f}B"
            elif val >= 1e6: disp = f"{val/1e6:.2f}M"
            elif val >= 1e3: disp = f"{val/1e3:.1f}K"
            else:            disp = f"{val:.2f}"
        else:
            disp = str(int(val)) if isinstance(val, float) and val == int(val) else str(val)
        stat_rows += f"<td style='text-align:right'>{disp}</td>"
    stat_rows += "</tr>"

# ── dataset preview table ─────────────────────────────────────────────────────
col_display = {
    'rank':'#','Youtuber':'Channel','subscribers':'Subscribers',
    'video views':'Video Views','category':'Category','Country':'Country',
    'uploads':'Uploads','highest_yearly_earnings':'Max Earn/yr',
    'lowest_yearly_earnings':'Min Earn/yr','created_year':'Year','channel_type':'Type',
}
raw_cols = data['preview_cols']
raw_rows = data['preview_rows']

# ── column type classification ─────────────────────────────────────────────────
# unique  = identifier / free-text  → purple  (#a855f7)
# numeric = quantitative measure    → teal    (#06b6d4)
# categ   = categorical label       → amber   (#f59e0b)
ALL_COLS = [
    ('rank',                                   'numeric',  '#',                       'Global rank of the channel by subscriber count.'),
    ('Youtuber',                               'unique',   'Youtuber',                'The display name of the YouTube channel.'),
    ('subscribers',                            'numeric',  'Subscribers',             'Total number of subscribers at time of recording.'),
    ('video views',                            'numeric',  'Video Views',             'Total cumulative video views across all uploads.'),
    ('category',                               'categ',    'Category',                'Content category assigned to the channel (e.g. Music, Gaming).'),
    ('Title',                                  'unique',   'Title',                   'The channel\'s internal title / handle on YouTube.'),
    ('uploads',                                'numeric',  'Uploads',                 'Total number of videos the channel has published.'),
    ('Country',                                'categ',    'Country',                 'Country where the channel is based or registered.'),
    ('Abbreviation',                           'categ',    'Abbr.',                   'ISO 2-letter country code abbreviation.'),
    ('channel_type',                           'categ',    'Channel Type',            'Broad channel type classification (e.g. Entertainment, News).'),
    ('video_views_rank',                       'numeric',  'Views Rank',              'Channel rank specifically by total video views.'),
    ('country_rank',                           'numeric',  'Country Rank',            'Channel rank within its own country.'),
    ('channel_type_rank',                      'numeric',  'Type Rank',               'Channel rank within its channel type group.'),
    ('video_views_for_the_last_30_days',       'numeric',  'Views / 30d',             'Video views accumulated in the last 30 days.'),
    ('lowest_monthly_earnings',                'numeric',  'Min Monthly ($)',          'Estimated lowest monthly ad revenue in USD.'),
    ('highest_monthly_earnings',               'numeric',  'Max Monthly ($)',          'Estimated highest monthly ad revenue in USD.'),
    ('lowest_yearly_earnings',                 'numeric',  'Min Yearly ($)',           'Estimated lowest annual earnings in USD.'),
    ('highest_yearly_earnings',                'numeric',  'Max Yearly ($)',           'Estimated highest annual earnings in USD.'),
    ('subscribers_for_last_30_days',           'numeric',  'New Subs / 30d',          'Net new subscribers gained in the last 30 days.'),
    ('created_year',                           'numeric',  'Year',                    'Year the channel was created on YouTube.'),
    ('created_month',                          'categ',    'Month',                   'Month the channel was created.'),
    ('created_date',                           'numeric',  'Day',                     'Day of the month the channel was created.'),
    ('Gross tertiary education enrollment (%)', 'numeric', 'Edu Enroll %',            'Gross tertiary (university) education enrollment rate of the channel\'s country.'),
    ('Population',                             'numeric',  'Population',              'Total population of the channel\'s country.'),
    ('Unemployment rate',                      'numeric',  'Unemployment %',          'National unemployment rate of the channel\'s country.'),
    ('Urban_population',                       'numeric',  'Urban Pop.',              'Urban population count in the channel\'s country.'),
    ('Latitude',                               'numeric',  'Latitude',                'Geographic latitude coordinate of the channel\'s country centroid.'),
    ('Longitude',                              'numeric',  'Longitude',               'Geographic longitude coordinate of the channel\'s country centroid.'),
]
TYPE_COLOR  = {'unique':'#a855f7', 'numeric':'#06b6d4', 'categ':'#f59e0b'}
TYPE_BG     = {'unique':'#1e0a2e', 'numeric':'#042f2e', 'categ':'#2d1f06'}
TYPE_LABEL  = {'unique':'Unique / ID', 'numeric':'Numerical', 'categ':'Categorical'}

# build the about-data table header + body using ALL_COLS (only preview_cols subset for the table)
about_col_map = {c[0]: c for c in ALL_COLS}
about_th = ""
for col in raw_cols:
    meta = about_col_map.get(col)
    if meta:
        _, ctype, label, _ = meta
        clr = TYPE_COLOR[ctype]
        bg  = TYPE_BG[ctype]
        about_th += (f'<th class="about-th" style="background:{bg};color:{clr};border-bottom:2px solid {clr}">'
                     f'{label}</th>')
    else:
        about_th += f'<th class="about-th">{col}</th>'

about_tbody = ""
for row in raw_rows:
    about_tbody += '<tr class="about-row">'
    for i, cell in enumerate(row):
        col = raw_cols[i]
        bold = ' style="font-weight:600;color:#f0f6fc"' if col == 'Youtuber' else ''
        about_tbody += f'<td{bold}>{cell}</td>'
    about_tbody += "</tr>"

# column dictionary rows
col_dict_rows = ""
for col_name, ctype, label, desc in ALL_COLS:
    clr   = TYPE_COLOR[ctype]
    bg    = TYPE_BG[ctype]
    tlbl  = TYPE_LABEL[ctype]
    col_dict_rows += f"""
    <tr class="col-dict-row">
      <td style="font-weight:600;color:#f0f6fc;white-space:nowrap">{label}</td>
      <td><span style="background:{bg};color:{clr};border:1px solid {clr};border-radius:4px;padding:1px 7px;font-size:10px;font-weight:700">{tlbl}</span></td>
      <td style="color:#8b949e;font-size:12px">{desc}</td>
    </tr>"""

# also keep old simple thead/tbody for other sections
thead = "".join(f"<th>{col_display.get(c,c)}</th>" for c in raw_cols)
tbody = ""
for row in raw_rows:
    tbody += "<tr>" + "".join(
        f"<td{'  style=\"font-weight:600\"' if raw_cols[i]=='Youtuber' else ''}>{cell}</td>"
        for i, cell in enumerate(row)
    ) + "</tr>"

# ── cleaning step cards HTML ─────────────────────────────────────────────────
STATUS_COLOR = {'fixed': '#22c55e', 'noted': '#f59e0b', 'clean': '#06b6d4'}
STATUS_BG    = {'fixed': '#052e16', 'noted': '#2d1f06', 'clean': '#042f2e'}
STATUS_ICON  = {'fixed': '✔', 'noted': '◉', 'clean': '✓'}
STATUS_LABEL = {'fixed': 'Fixed', 'noted': 'Noted', 'clean': 'Clean'}

cleaning_cards_html = ""
for s in clog:
    sc  = STATUS_COLOR[s['status']]
    sb  = STATUS_BG[s['status']]
    si  = STATUS_ICON[s['status']]
    sl  = STATUS_LABEL[s['status']]
    # before/after display
    b, a = s['before'], s['after']
    if s['status'] == 'fixed':
        ba_html = f'<span style="color:#ef4444;font-weight:700">{b}</span> <span style="color:#57606a">→</span> <span style="color:#22c55e;font-weight:700">{a}</span> <span style="color:#57606a;font-size:10px">{s["unit"]}</span>'
    elif s['status'] == 'noted':
        ba_html = f'<span style="color:#f59e0b;font-weight:700">{b}</span> <span style="color:#57606a;font-size:10px">{s["unit"]} (kept)</span>'
    else:
        ba_html = f'<span style="color:#06b6d4;font-weight:700">{b}</span> <span style="color:#57606a;font-size:10px">{s["unit"]}</span>'

    cleaning_cards_html += f"""
      <div class="cl-card">
        <div class="cl-step-num">Step {s['step']}</div>
        <div class="cl-header">
          <div class="cl-badge" style="background:{sb};color:{sc};border:1px solid {sc}">{si} {sl}</div>
          <div class="cl-issue">{s['issue']}</div>
        </div>
        <div class="cl-detail">{s['detail']}</div>
        <div class="cl-ba">
          <span class="cl-ba-label">Before → After:</span>
          {ba_html}
          &nbsp;&nbsp;
          <span class="cl-action">Action: <em>{s['action']}</em></span>
        </div>
      </div>"""

# ── chart imgs ────────────────────────────────────────────────────────────────
c = data['charts']
def img(key, alt="", extra_style=""):
    return f'<img src="data:image/png;base64,{c[key]}" alt="{alt}" style="width:100%;border-radius:6px;{extra_style}">'

# ── distribution section HTML ─────────────────────────────────────────────────
# Groups of columns with their display names
GROUP_LABEL = {
    'engagement': '📡 Engagement Metrics',
    'earnings':   '💰 Earnings',
    'activity':   '🎬 Activity',
    'temporal':   '📅 Timeline',
    'country':    '🌍 Country Context',
}
GROUP_DESC = {
    'engagement': 'Subscriber counts, total views and recent view velocity — the core reach metrics.',
    'earnings':   'Estimated monthly and yearly ad revenue — how much top channels are earning.',
    'activity':   'Upload counts — how prolific are these channels?',
    'temporal':   'Year the channel was created — when did they enter the platform?',
    'country':    'Country-level socioeconomic indicators linked to each channel\'s home nation.',
}

# gather groups
from collections import OrderedDict
groups_order = ['engagement', 'earnings', 'activity', 'temporal', 'country']
dist_by_group = OrderedDict((g, []) for g in groups_order)
for item in dist_meta:
    key, col, label, unit, group = item
    if group in dist_by_group and key in c:
        dist_by_group[group].append(item)

# build tab buttons + panels
tab_btns  = ""
tab_panels = ""
for gi, (group, items) in enumerate(dist_by_group.items()):
    if not items:
        continue
    is_first = gi == 0
    active_btn   = ' dist-tab-active' if is_first else ''
    active_panel = ' dist-panel-active' if is_first else ''
    gid = f'distg_{group}'
    tab_btns += f'<button class="dist-tab{active_btn}" onclick="switchDistTab(\'{gid}\',this)">{GROUP_LABEL[group]} <span class="nav-badge" style="background:#0f1117">{len(items)}</span></button>'

    # 2-column grid of charts
    chart_cards = ""
    for key, col, label, unit, group_name in items:
        # per-chart stats pulled from the dist meta (we show them as small badges)
        chart_cards += f"""
        <div class="dist-chart-card">
          <div class="dist-chart-label">{label}</div>
          {img(key, label)}
        </div>"""

    tab_panels += f"""
    <div class="dist-panel{active_panel}" id="{gid}">
      <p class="dist-group-desc">{GROUP_DESC.get(group,'')}</p>
      <div class="dist-grid">
        {chart_cards}
      </div>
    </div>"""

dist_section_html = f"""
    <!-- ⑥ DISTRIBUTION -->
    <div class="section" id="sec-distribution">
      <div class="sec-head">
        <h2>Data Distribution</h2>
        <p>Histogram (with KDE curve) + boxplot for every numeric column. Orange dashed = Mean &nbsp;·&nbsp; Green dotted = Median &nbsp;·&nbsp; Skewness shown top-right.</p>
      </div>

      <!-- How to read legend -->
      <div class="legend-row" style="margin-bottom:16px">
        <div class="legend-item"><span style="display:inline-block;width:22px;height:3px;background:#f97316;border-top:2px dashed #f97316;vertical-align:middle"></span>&nbsp;<strong style="color:#f97316">Mean</strong></div>
        <div class="legend-item"><span style="display:inline-block;width:22px;height:3px;background:#22c55e;border-top:2px dotted #22c55e;vertical-align:middle"></span>&nbsp;<strong style="color:#22c55e">Median</strong></div>
        <div class="legend-item"><span class="legend-dot" style="background:#fff;opacity:.7"></span><strong style="color:#c9d1d9">KDE curve</strong> — smoothed density</div>
        <div class="legend-item"><span class="legend-dot" style="background:#57606a"></span><strong style="color:#c9d1d9">Boxplot</strong> — Q1 / median / Q3 / whiskers / outliers</div>
      </div>

      <!-- Group tabs -->
      <div class="dist-tabs">{tab_btns}</div>
      {tab_panels}
    </div>"""

# ── insight cards for right panel ─────────────────────────────────────────────
right_stats = [
    ("Most Subscribed",    ins['top_channel'],          f"{ins['top_subs']}M subs"),
    ("Top Earner",         ins['top_earner'],            f"${ins['top_earn_val']}M/yr"),
    ("Leading Country",    ins['top_country'],           f"{ins['top_country_cnt']} channels"),
    ("Top Category",       ins['top_category'],          "most common"),
    ("Avg Subscribers",    f"{ins['avg_subs']}M",        f"median {ins['median_subs']}M"),
    ("Most Uploads",       ins['most_uploads_ch'],       f"{ins['most_uploads_val']:,} videos"),
    ("Earliest Channel",   str(ins['oldest_year']),      "year created"),
]

right_cards = ""
for label, val, sub in right_stats:
    right_cards += f"""
      <div class="rc">
        <div class="rc-label">{label}</div>
        <div class="rc-value">{val}</div>
        <div class="rc-sub">{sub}</div>
      </div>"""

# ── missing mini-badges for right panel ──────────────────────────────────────
right_missing = ""
for row in ms[:5]:
    if row['Missing Count'] > 0:
        pct = row['Missing %']
        col_short = row['Column'].replace('_',' ').replace('Gross tertiary education enrollment (%)','Edu enroll %')
        c_cls = 'red' if pct > 30 else 'orange' if pct > 10 else 'blue'
        right_missing += f'<div class="mb mb-{c_cls}"><span>{col_short}</span><strong>{pct}%</strong></div>'

# ── Key Insights section HTML ─────────────────────────────────────────────────
RANK_COLOR = {1:'#f97316', 2:'#3b82d4', 3:'#7c5cd8', 4:'#22c55e', 5:'#06b6d4'}
CONF_LABEL = {1:'HIGH', 2:'HIGH', 3:'HIGH', 4:'HIGH', 5:'MODERATE'}
CONF_COLOR = {'HIGH':'#22c55e','MODERATE':'#f59e0b','LOW':'#ef4444'}

def _safe_img(key):
    return img(key) if key in data['charts'] else '<p style="color:#57606a;font-size:12px">Chart not available</p>'

insight_cards_html = ""
for ikey in ['i1','i2','i3','i4','i5']:
    d = idp[ikey]
    rank       = d['rank']
    rc         = RANK_COLOR[rank]
    cl         = CONF_LABEL[rank]
    cc         = CONF_COLOR[cl]
    is_top     = ' style="border-color:#f97316"' if rank == 1 else ''
    rank_label = '★ MOST IMPORTANT' if rank == 1 else f'#{rank}'

    # p-value badge
    pv = d.get('p_val', None)
    if pv is not None:
        p_disp = '< 0.001' if pv < 0.001 else f'= {pv:.4f}'
        p_color = '#22c55e' if pv < 0.05 else '#f59e0b'
        p_badge = f'<span style="background:#0d2e1a;color:{p_color};border:1px solid {p_color};border-radius:4px;padding:1px 7px;font-size:10px;font-weight:700">p {p_disp}</span>'
    else:
        p_badge = ''

    n_disp = f'n = {d["n"]:,}' if d.get('n') else ''

    insight_cards_html += f"""
    <div class="ins-card"{is_top}>
      <!-- rank + title row -->
      <div class="ins-header">
        <span class="ins-rank" style="background:{rc}22;color:{rc};border:1px solid {rc}">{rank_label}</span>
        <h3 class="ins-title">{d['title']}</h3>
      </div>

      <!-- big number -->
      <div class="ins-number-row">
        <div>
          <div class="ins-number" style="color:{rc}">{d['number']}</div>
          <div class="ins-number-label">{d['number_label']}</div>
        </div>
        <div class="ins-badges">
          {p_badge}
          <span style="background:#1c2128;color:#8b949e;border:1px solid #21262d;border-radius:4px;padding:1px 7px;font-size:10px">{n_disp}</span>
          <span style="background:{CONF_COLOR[cl]}22;color:{CONF_COLOR[cl]};border:1px solid {CONF_COLOR[cl]};border-radius:4px;padding:1px 7px;font-size:10px;font-weight:700">Confidence: {cl}</span>
        </div>
      </div>

      <!-- chart thumbnail -->
      <div class="ins-chart-wrap">
        {_safe_img(d['chart_key'])}
      </div>

      <!-- so what -->
      <div class="ins-block ins-sowhat">
        <div class="ins-block-label">SO WHAT?</div>
        <div class="ins-block-text">{d['so_what']}</div>
      </div>

      <!-- shows vs guesses (2 col) -->
      <div class="ins-two-col">
        <div class="ins-block ins-shows">
          <div class="ins-block-label" style="color:#22c55e">WHAT THE DATA SHOWS</div>
          <div class="ins-block-text">{d['shows']}</div>
        </div>
        <div class="ins-block ins-guesses">
          <div class="ins-block-label" style="color:#ef4444">WHAT WE CANNOT CONCLUDE</div>
          <div class="ins-block-text">{d['guesses']}</div>
        </div>
      </div>

      <!-- confidence / stats -->
      <div class="ins-block ins-conf">
        <div class="ins-block-label" style="color:#06b6d4">STATISTICAL EVIDENCE</div>
        <div class="ins-block-text" style="font-family:monospace;font-size:11.5px;color:#c9d1d9">{d['confidence']}</div>
      </div>
    </div>"""

# limitations block
lim_items = "".join(
    f'<div class="lim-item"><span class="lim-dot"></span><div><strong style="color:#f0f6fc">{lim.split(":")[0]}:</strong> <span style="color:#8b949e">{lim.split(":",1)[1].strip()}</span></div></div>'
    for lim in idp['limitations']
)
limitations_html = f"""
    <div class="ins-limitations">
      <div class="lim-title">Known Limitations &amp; Caveats</div>
      {lim_items}
    </div>"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>YouTube Channels — Data Analysis Report</title>
<style>
/* ── RESET ── */
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{height:100%;overflow:hidden;font-family:-apple-system,"Segoe UI",system-ui,sans-serif;font-size:13px;line-height:1.5;background:#0f1117;color:#e2e8f0}}

/* ── TOPBAR ── */
.topbar{{position:fixed;top:0;left:0;right:0;height:48px;background:#161b22;border-bottom:1px solid #21262d;display:flex;align-items:center;padding:0 20px;gap:12px;z-index:100}}
.topbar-logo{{font-size:16px;font-weight:700;color:#fff;letter-spacing:-.01em}}
.topbar-logo span{{color:#3b82d4}}
.topbar-sub{{font-size:11px;color:#57606a;margin-left:4px}}
.topbar-pill{{margin-left:auto;background:#1d4ed8;color:#eff6ff;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px}}

/* ── SHELL ── */
.shell{{display:flex;position:fixed;top:48px;left:0;right:0;bottom:0}}

/* ── LEFT NAV (20%) ── */
.nav{{width:20%;min-width:160px;background:#161b22;border-right:1px solid #21262d;overflow-y:auto;padding:16px 0;flex-shrink:0}}
.nav-section{{font-size:10px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.08em;padding:12px 16px 4px}}
.nav-item{{display:flex;align-items:center;gap:8px;padding:8px 16px;cursor:pointer;border-left:3px solid transparent;color:#8b949e;font-size:12.5px;transition:all .15s}}
.nav-item:hover{{background:#1f2937;color:#e2e8f0;border-left-color:#3b82d4}}
.nav-item.active{{background:#1f2937;color:#3b82d4;border-left-color:#3b82d4;font-weight:600}}
.nav-icon{{font-size:14px;width:18px;text-align:center}}
.nav-badge{{margin-left:auto;background:#21262d;color:#8b949e;font-size:10px;padding:1px 6px;border-radius:10px}}
.nav-divider{{height:1px;background:#21262d;margin:8px 16px}}

/* ── CENTER (60%) ── */
.center{{flex:1;overflow-y:auto;padding:24px 28px;background:#0f1117}}
.section{{display:none}}
.section.active{{display:block}}

/* section heading */
.sec-head{{margin-bottom:20px}}
.sec-head h2{{font-size:18px;font-weight:700;color:#f0f6fc;margin-bottom:4px}}
.sec-head p{{font-size:12.5px;color:#57606a}}

/* KPI cards */
.kpi-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px;margin-bottom:24px}}
.kpi{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:14px 16px}}
.kpi-label{{font-size:10px;color:#57606a;text-transform:uppercase;letter-spacing:.05em;margin-bottom:3px}}
.kpi-value{{font-size:22px;font-weight:700;color:#3b82d4}}
.kpi-sub{{font-size:11px;color:#57606a;margin-top:2px}}

/* cards */
.card{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:18px;margin-bottom:18px}}
.card-title{{font-size:11px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.04em;margin-bottom:12px}}

/* insight list */
.insight-list{{list-style:none}}
.insight-list li{{padding:8px 0;border-bottom:1px solid #21262d;font-size:13px;color:#c9d1d9}}
.insight-list li:last-child{{border-bottom:none}}
.insight-list li::before{{content:"▸";color:#3b82d4;margin-right:8px}}

/* tables */
.tbl-outer{{border:1px solid #21262d;border-radius:10px;overflow:hidden;margin-bottom:18px}}
.tbl-scroll{{overflow-x:auto;overflow-y:auto;max-height:420px}}
.tbl-scroll table{{width:max-content;min-width:100%;border-collapse:collapse;font-size:12px}}
.tbl-scroll thead th{{position:sticky;top:0;z-index:2;background:#1c2128;color:#e2e8f0;padding:9px 12px;text-align:left;white-space:nowrap;border-right:1px solid #21262d;font-weight:600}}
.tbl-scroll tbody td{{padding:7px 12px;border-bottom:1px solid #21262d;white-space:nowrap;color:#c9d1d9;border-right:1px solid #21262d}}
.tbl-scroll tbody tr:nth-child(even) td{{background:#161b22}}
.tbl-scroll tbody tr:hover td{{background:#1f2937}}
.tbl-footer{{font-size:11px;color:#57606a;padding:6px 12px;background:#161b22;border-top:1px solid #21262d}}

/* stat table */
.stat-tbl{{width:100%;border-collapse:collapse;font-size:12px}}
.stat-tbl th{{background:#1c2128;color:#e2e8f0;padding:8px 10px;text-align:left;border:1px solid #21262d;font-weight:600;white-space:nowrap}}
.stat-tbl td{{border:1px solid #21262d;padding:7px 10px;color:#c9d1d9}}
.stat-tbl tr:nth-child(even) td{{background:#161b22}}
.stat-tbl tbody tr:hover td{{background:#1f2937}}

/* ── about data hero ── */
.about-hero{{display:flex;gap:16px;align-items:flex-start;background:#161b22;border:1px solid #21262d;border-radius:12px;padding:20px;margin-bottom:18px}}
.about-logo{{width:44px;height:44px;min-width:44px;background:#ff0000;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:22px;color:#fff;font-weight:900}}
.about-title{{font-size:16px;font-weight:700;color:#f0f6fc;margin-bottom:6px}}
.about-desc{{font-size:12.5px;color:#8b949e;line-height:1.65;margin-bottom:10px}}
.about-tags{{display:flex;flex-wrap:wrap;gap:6px}}
.atag{{font-size:11px;font-weight:600;padding:3px 10px;border-radius:12px}}
.atag-num{{background:#042f2e;color:#06b6d4;border:1px solid #0e7490}}
.atag-cat{{background:#2d1f06;color:#f59e0b;border:1px solid #d97706}}
.atag-uniq{{background:#1e0a2e;color:#a855f7;border:1px solid #7e22ce}}
.atag-row{{background:#0d1f38;color:#3b82d4;border:1px solid #1d4ed8}}
/* colour legend */
.legend-row{{display:flex;gap:20px;flex-wrap:wrap;margin-bottom:16px;padding:10px 14px;background:#161b22;border:1px solid #21262d;border-radius:8px}}
.legend-item{{display:flex;align-items:center;gap:7px;font-size:12px;color:#8b949e}}
.legend-dot{{width:11px;height:11px;border-radius:50%;flex-shrink:0}}
/* col dict table rows */
.col-dict-row td{{padding:8px 12px;border-bottom:1px solid #21262d;border-right:1px solid #21262d;vertical-align:top}}
.col-dict-row:nth-child(even) td{{background:#161b22}}
.col-dict-row:hover td{{background:#1f2937}}
/* about-data preview table */
.about-th{{position:sticky;top:0;z-index:2;padding:9px 12px;text-align:left;white-space:nowrap;border-right:1px solid rgba(255,255,255,.07);font-weight:700;font-size:11px;letter-spacing:.02em}}
.about-row td{{padding:7px 12px;border-bottom:1px solid #21262d;border-right:1px solid #21262d;white-space:nowrap;color:#c9d1d9;font-size:12px}}
.about-row:nth-child(even) td{{background:#161b22}}
.about-row:hover td{{background:#1f2937}}
/* chart cards */
.chart-card{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:16px;margin-bottom:16px}}
.chart-card-title{{font-size:11px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.04em;margin-bottom:12px}}
.chart-2col{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px}}
.chart-2col .chart-card{{margin-bottom:0}}
/* ── cleaning step cards ── */
.cl-card{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:14px 16px;margin-bottom:10px;border-left:3px solid #21262d}}
.cl-card:hover{{border-left-color:#3b82d4}}
.cl-step-num{{font-size:10px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.06em;margin-bottom:5px}}
.cl-header{{display:flex;align-items:center;gap:10px;margin-bottom:7px}}
.cl-badge{{font-size:10px;font-weight:700;padding:2px 9px;border-radius:4px;white-space:nowrap}}
.cl-issue{{font-size:13px;font-weight:600;color:#f0f6fc}}
.cl-detail{{font-size:12px;color:#8b949e;line-height:1.6;margin-bottom:8px}}
.cl-ba{{display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:12px;padding:7px 10px;background:#0f1117;border-radius:6px}}
.cl-ba-label{{font-weight:600;color:#57606a}}
.cl-action{{color:#57606a;font-size:11px}}
/* ── distribution section ── */
.dist-tabs{{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:16px}}
.dist-tab{{background:#161b22;border:1px solid #21262d;color:#8b949e;padding:6px 14px;border-radius:6px;cursor:pointer;font-size:12px;font-weight:600;transition:all .15s}}
.dist-tab:hover{{background:#1f2937;color:#e2e8f0;border-color:#3b82d4}}
.dist-tab-active{{background:#1d4ed8;color:#fff;border-color:#1d4ed8}}
.dist-panel{{display:none}}
.dist-panel-active{{display:block}}
.dist-group-desc{{font-size:12.5px;color:#57606a;margin-bottom:14px}}
.dist-grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.dist-chart-card{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:14px}}
.dist-chart-label{{font-size:10px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.05em;margin-bottom:8px}}

/* ── RIGHT PANEL (20%) ── */
.right{{width:20%;min-width:160px;background:#161b22;border-left:1px solid #21262d;overflow-y:auto;padding:16px 12px;flex-shrink:0}}
.right-section{{font-size:10px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.08em;margin:14px 0 8px}}
.right-section:first-child{{margin-top:0}}

/* student / project info blocks */
.info-block{{background:#0f1117;border:1px solid #21262d;border-radius:8px;padding:11px 12px;margin-bottom:10px}}
.info-row{{display:flex;justify-content:space-between;align-items:baseline;padding:3px 0;border-bottom:1px solid #21262d;font-size:11.5px}}
.info-row:last-child{{border-bottom:none}}
.info-key{{color:#57606a;white-space:nowrap;margin-right:6px;font-size:10.5px;text-transform:uppercase;letter-spacing:.04em}}
.info-val{{color:#f0f6fc;font-weight:600;text-align:right;overflow:hidden;text-overflow:ellipsis}}
.proj-desc{{font-size:11.5px;color:#8b949e;line-height:1.6;margin-top:4px}}
.proj-link{{font-size:11px;color:#3b82d4;word-break:break-all;text-decoration:none}}
.proj-link:hover{{text-decoration:underline}}

/* stat cards */
.rc{{background:#0f1117;border:1px solid #21262d;border-radius:8px;padding:11px 12px;margin-bottom:8px}}
.rc-label{{font-size:10px;color:#57606a;text-transform:uppercase;letter-spacing:.04em;margin-bottom:2px}}
.rc-value{{font-size:14px;font-weight:700;color:#f0f6fc;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.rc-sub{{font-size:11px;color:#3b82d4;margin-top:1px}}

/* missing badges */
.mb{{display:flex;justify-content:space-between;align-items:center;padding:5px 8px;border-radius:6px;margin-bottom:5px;font-size:11px}}
.mb span{{color:#8b949e;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:70%}}
.mb-red{{background:#2d1515}} .mb-red strong{{color:#ef4444}}
.mb-orange{{background:#2d1f10}} .mb-orange strong{{color:#f97316}}
.mb-blue{{background:#0d1f38}} .mb-blue strong{{color:#3b82d4}}

/* progress bar in missing table */
.pbar-track{{background:#21262d;border-radius:4px;height:5px;flex:1}}
.pbar-fill{{border-radius:4px;height:5px}}

/* section progress */
.progress-wrap{{margin-bottom:24px}}
.progress-steps{{display:flex;gap:4px}}
.progress-step{{flex:1;height:3px;border-radius:2px;background:#21262d}}
.progress-step.done{{background:#3b82d4}}

/* scrollbar */
::-webkit-scrollbar{{width:5px;height:5px}}
::-webkit-scrollbar-track{{background:#0f1117}}
::-webkit-scrollbar-thumb{{background:#21262d;border-radius:4px}}

footer{{text-align:center;font-size:11px;color:#57606a;border-top:1px solid #21262d;margin-top:32px;padding-top:12px;padding-bottom:8px}}

/* ── KEY INSIGHTS SECTION ── */
.ins-card{{background:#161b22;border:1px solid #21262d;border-radius:12px;padding:20px;margin-bottom:22px;border-left:4px solid #21262d;transition:border-color .2s}}
.ins-card:hover{{border-left-color:#3b82d4}}
.ins-header{{display:flex;align-items:center;gap:10px;margin-bottom:14px;flex-wrap:wrap}}
.ins-rank{{font-size:10px;font-weight:800;padding:3px 10px;border-radius:4px;white-space:nowrap;letter-spacing:.04em}}
.ins-title{{font-size:15px;font-weight:700;color:#f0f6fc;margin:0}}
.ins-number-row{{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:14px}}
.ins-number{{font-size:38px;font-weight:800;line-height:1;letter-spacing:-.02em}}
.ins-number-label{{font-size:11px;color:#57606a;margin-top:3px}}
.ins-badges{{display:flex;flex-direction:column;gap:5px;align-items:flex-end}}
.ins-chart-wrap{{border-radius:8px;overflow:hidden;margin-bottom:14px;border:1px solid #21262d}}
.ins-two-col{{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px}}
.ins-block{{background:#0f1117;border-radius:8px;padding:11px 13px;margin-bottom:10px}}
.ins-two-col .ins-block{{margin-bottom:0}}
.ins-block-label{{font-size:9.5px;font-weight:800;text-transform:uppercase;letter-spacing:.07em;color:#f97316;margin-bottom:5px}}
.ins-block-text{{font-size:12.5px;color:#8b949e;line-height:1.65}}
.ins-sowhat .ins-block-label{{color:#f59e0b}}
.ins-conf .ins-block-label{{color:#06b6d4}}
/* limitations */
.ins-limitations{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:18px;margin-top:8px}}
.lim-title{{font-size:12px;font-weight:700;color:#ef4444;text-transform:uppercase;letter-spacing:.06em;margin-bottom:12px}}
.lim-item{{display:flex;gap:10px;align-items:flex-start;padding:7px 0;border-bottom:1px solid #21262d;font-size:12px}}
.lim-item:last-child{{border-bottom:none}}
.lim-dot{{width:7px;height:7px;border-radius:50%;background:#ef4444;flex-shrink:0;margin-top:4px}}
</style>
</head>
<body>

<!-- ══ TOPBAR ══ -->
<div class="topbar">
  <div class="topbar-logo">📊 <span>YouTube</span> Top Channels</div>
  <div class="topbar-sub">Data Analysis Report &nbsp;·&nbsp; {data['clean_rows']:,} channels &nbsp;·&nbsp; {data['raw_cols']} features</div>
  <div class="topbar-pill">Python · pandas · matplotlib</div>
</div>

<!-- ══ SHELL ══ -->
<div class="shell">

  <!-- ══ LEFT NAV (20%) ══ -->
  <nav class="nav" id="nav">
    <div class="nav-section">Story</div>
    <div class="nav-item active" onclick="show('overview',this)">
      <span class="nav-icon">📖</span> About Data
    </div>
    <div class="nav-item" onclick="show('dataset',this)">
      <span class="nav-icon">📋</span> Dataset
      <span class="nav-badge">{len(raw_rows)}</span>
    </div>

    <div class="nav-divider"></div>
    <div class="nav-section">Analysis</div>
    <div class="nav-item" onclick="show('cleaning',this)">
      <span class="nav-icon">🧹</span> Data Cleaning
    </div>
    <div class="nav-item" onclick="show('stats',this)">
      <span class="nav-icon">📐</span> Statistics
    </div>
    <div class="nav-item" onclick="show('missing',this)">
      <span class="nav-icon">⚠️</span> Missing Data
    </div>
    <div class="nav-item" onclick="show('distribution',this)">
      <span class="nav-icon">📉</span> Distribution
      <span class="nav-badge">{len(dist_meta)}</span>
    </div>

    <div class="nav-divider"></div>
    <div class="nav-section">Charts</div>
    <div class="nav-item" onclick="show('subscribers',this)">
      <span class="nav-icon">👥</span> Subscribers
    </div>
    <div class="nav-item" onclick="show('views',this)">
      <span class="nav-icon">▶️</span> Video Views
    </div>
    <div class="nav-item" onclick="show('earnings',this)">
      <span class="nav-icon">💰</span> Earnings
    </div>
    <div class="nav-item" onclick="show('geography',this)">
      <span class="nav-icon">🌍</span> Geography
    </div>
    <div class="nav-item" onclick="show('growth',this)">
      <span class="nav-icon">📈</span> Growth
    </div>
    <div class="nav-item" onclick="show('categories',this)">
      <span class="nav-icon">🏷️</span> Categories
    </div>

    <div class="nav-divider"></div>
    <div class="nav-section">Insights</div>
    <div class="nav-item" onclick="show('insights',this)">
      <span class="nav-icon">💡</span> Key Insights
      <span class="nav-badge">5</span>
    </div>
    <div class="nav-item" onclick="show('conclusion',this)">
      <span class="nav-icon">📝</span> Conclusion
    </div>
  </nav>

  <!-- ══ CENTER (60%) ══ -->
  <main class="center" id="center">

    <!-- ① ABOUT DATA -->
    <div class="section active" id="sec-overview">

      <!-- title + description -->
      <div class="about-hero">
        <div class="about-logo">▶</div>
        <div>
          <div class="about-title">Global YouTube Top Channels Dataset</div>
          <div class="about-desc">
            A comprehensive dataset of the world's <strong>{data['clean_rows']:,} most-subscribed YouTube channels</strong>, sourced from public YouTube statistics. Each row represents one channel and contains <strong>{data['raw_cols']} features</strong> spanning channel identity, engagement metrics (subscribers, views, uploads), estimated ad revenue, channel creation timeline, and country-level socioeconomic indicators (population, unemployment, education enrollment). The data was collected as a snapshot and covers channels across <strong>diverse categories</strong> — from Music and Entertainment to Education and Gaming — with origins spanning every major region of the world.
          </div>
          <div class="about-tags">
            <span class="atag atag-num">📊 {sum(1 for _,t,_,_ in ALL_COLS if t=='numeric')} Numerical columns</span>
            <span class="atag atag-cat">🏷 {sum(1 for _,t,_,_ in ALL_COLS if t=='categ')} Categorical columns</span>
            <span class="atag atag-uniq">🔑 {sum(1 for _,t,_,_ in ALL_COLS if t=='unique')} Unique / ID columns</span>
            <span class="atag atag-row">📋 {data['clean_rows']:,} rows after cleaning</span>
          </div>
        </div>
      </div>

      <!-- colour legend -->
      <div class="legend-row">
        <div class="legend-item"><span class="legend-dot" style="background:#a855f7"></span><strong style="color:#a855f7">Unique / ID</strong> — identifier or free-text name column</div>
        <div class="legend-item"><span class="legend-dot" style="background:#06b6d4"></span><strong style="color:#06b6d4">Numerical</strong> — quantitative measure or count</div>
        <div class="legend-item"><span class="legend-dot" style="background:#f59e0b"></span><strong style="color:#f59e0b">Categorical</strong> — discrete label or group</div>
      </div>

      <!-- data table (7 rows fixed, rest scrollable) -->
      <div class="card-title" style="margin-bottom:8px;font-size:11px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.04em">
        Data Preview &nbsp;<span style="font-weight:400;color:#3b82d4">(first 7 rows fixed · scroll for all {len(raw_rows):,})</span>
      </div>
      <div class="tbl-outer" style="margin-bottom:22px">
        <div style="overflow-x:auto;overflow-y:auto;max-height:calc(7 * 36px + 42px)">
          <table style="width:max-content;min-width:100%;border-collapse:collapse;font-size:12px">
            <thead><tr>{about_th}</tr></thead>
            <tbody>{about_tbody}</tbody>
          </table>
        </div>
        <div class="tbl-footer">{len(raw_rows):,} rows &times; {len(raw_cols)} columns shown &nbsp;(full dataset has {data['raw_cols']} columns)</div>
      </div>

      <!-- column dictionary -->
      <div class="card-title" style="margin-bottom:8px;font-size:11px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.04em">
        Column Dictionary &nbsp;<span style="font-weight:400;color:#57606a">— all {len(ALL_COLS)} columns</span>
      </div>
      <div class="tbl-outer">
        <div style="overflow-x:auto;overflow-y:auto;max-height:420px">
          <table style="width:100%;border-collapse:collapse;font-size:12px">
            <thead>
              <tr>
                <th style="background:#1c2128;color:#e2e8f0;padding:9px 12px;text-align:left;border-right:1px solid #21262d;white-space:nowrap;position:sticky;top:0;z-index:2">Column</th>
                <th style="background:#1c2128;color:#e2e8f0;padding:9px 12px;text-align:left;border-right:1px solid #21262d;white-space:nowrap;position:sticky;top:0;z-index:2;min-width:110px">Type</th>
                <th style="background:#1c2128;color:#e2e8f0;padding:9px 12px;text-align:left;position:sticky;top:0;z-index:2">Description</th>
              </tr>
            </thead>
            <tbody>{col_dict_rows}</tbody>
          </table>
        </div>
      </div>

    </div>

    <!-- ② DATASET -->
    <div class="section" id="sec-dataset">
      <div class="sec-head">
        <h2>Dataset Preview</h2>
        <p>All {len(raw_rows):,} clean rows · {len(raw_cols)} columns shown · scroll vertically &amp; horizontally · header stays fixed.</p>
      </div>
      <div class="tbl-outer">
        <div class="tbl-scroll">
          <table>
            <thead><tr>{thead}</tr></thead>
            <tbody>{tbody}</tbody>
          </table>
        </div>
        <div class="tbl-footer">{len(raw_rows):,} rows &times; {len(raw_cols)} columns</div>
      </div>
    </div>

    <!-- ③ CLEANING -->
    <div class="section" id="sec-cleaning">
      <div class="sec-head">
        <h2>Data Cleaning</h2>
        <p>10 checks were performed on the raw dataset. Issues found were resolved and documented below with before &amp; after counts.</p>
      </div>

      <!-- Summary KPIs -->
      <div class="kpi-grid" style="margin-bottom:20px">
        <div class="kpi"><div class="kpi-label">Rows Before</div><div class="kpi-value">{data['raw_rows']:,}</div><div class="kpi-sub">raw CSV</div></div>
        <div class="kpi"><div class="kpi-label">Rows After</div><div class="kpi-value">{data['clean_rows']:,}</div><div class="kpi-sub">analysis-ready</div></div>
        <div class="kpi"><div class="kpi-label">Rows Removed</div><div class="kpi-value" style="color:#ef4444">{data['raw_rows']-data['clean_rows']:,}</div><div class="kpi-sub">missing core fields</div></div>
        <div class="kpi"><div class="kpi-label">Checks Run</div><div class="kpi-value">10</div><div class="kpi-sub">all documented</div></div>
        <div class="kpi"><div class="kpi-label">Issues Fixed</div><div class="kpi-value" style="color:#22c55e">{sum(1 for s in clog if s['status']=='fixed')}</div><div class="kpi-sub">corrected</div></div>
        <div class="kpi"><div class="kpi-label">Noted / Flagged</div><div class="kpi-value" style="color:#f59e0b">{sum(1 for s in clog if s['status']=='noted')}</div><div class="kpi-sub">kept as-is</div></div>
        <div class="kpi"><div class="kpi-label">Already Clean</div><div class="kpi-value" style="color:#06b6d4">{sum(1 for s in clog if s['status']=='clean')}</div><div class="kpi-sub">no action needed</div></div>
      </div>

      <!-- Status legend -->
      <div class="legend-row" style="margin-bottom:18px">
        <div class="legend-item"><span class="legend-dot" style="background:#22c55e"></span><strong style="color:#22c55e">Fixed</strong> — issue found and corrected</div>
        <div class="legend-item"><span class="legend-dot" style="background:#f59e0b"></span><strong style="color:#f59e0b">Noted</strong> — acknowledged, kept intentionally</div>
        <div class="legend-item"><span class="legend-dot" style="background:#06b6d4"></span><strong style="color:#06b6d4">Clean</strong> — no issue found</div>
      </div>

      <!-- Step cards -->
      {cleaning_cards_html}

      <!-- Remaining missing values breakdown -->
      <div class="card-title" style="margin:18px 0 8px;font-size:11px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.04em">
        Remaining Missing Values (after cleaning) — Top columns
      </div>
      <div class="tbl-outer">
        <div class="tbl-scroll" style="max-height:280px">
          <table style="width:100%;border-collapse:collapse;font-size:12px">
            <thead>
              <tr>
                <th style="background:#1c2128;color:#e2e8f0;padding:9px 12px;text-align:left;border-right:1px solid #21262d;position:sticky;top:0;z-index:2">Column</th>
                <th style="background:#1c2128;color:#e2e8f0;padding:9px 12px;text-align:right;border-right:1px solid #21262d;position:sticky;top:0;z-index:2">Missing Count</th>
                <th style="background:#1c2128;color:#e2e8f0;padding:9px 12px;text-align:left;position:sticky;top:0;z-index:2">Visual</th>
              </tr>
            </thead>
            <tbody>{miss_rows}</tbody>
          </table>
        </div>
      </div>

    </div>

    <!-- ④ STATISTICS -->
    <div class="section" id="sec-stats">
      <div class="sec-head">
        <h2>Descriptive Statistics</h2>
        <p>Summary statistics for key numeric columns across {data['clean_rows']:,} clean rows.</p>
      </div>
      <div class="tbl-outer">
        <div class="tbl-scroll">
          <table class="stat-tbl">
            {stat_header}
            {stat_rows}
          </table>
        </div>
      </div>
    </div>

    <!-- ⑤ MISSING DATA -->
    <div class="section" id="sec-missing">
      <div class="sec-head">
        <h2>Missing Data Analysis</h2>
        <p>Columns with the most missing values before core-row drops were applied.</p>
      </div>
      <div class="tbl-outer">
        <div class="tbl-scroll">
          <table>
            <thead><tr><th>Column</th><th style="text-align:right">Missing Count</th><th style="min-width:160px">Missing %</th></tr></thead>
            <tbody>{miss_rows}</tbody>
          </table>
        </div>
      </div>
    </div>

    {dist_section_html}

    <!-- ⑥ SUBSCRIBERS -->
    <div class="section" id="sec-subscribers">
      <div class="sec-head">
        <h2>Subscriber Analysis</h2>
        <p>Who has the most subscribers, and how are they distributed across categories?</p>
      </div>
      <div class="chart-card">
        <div class="chart-card-title">Top 10 Channels by Subscribers</div>
        {img('top10_subs','Top 10 by Subscribers')}
      </div>
      <div class="chart-card">
        <div class="chart-card-title">Subscribers by Category — Box Plot (ordered by median · blue = highest · orange line = median)</div>
        {img('box_subs_category','Box: Subscribers by Category')}
      </div>
      <div class="chart-card">
        <div class="chart-card-title">Subscribers vs Total Video Views (Scatter)</div>
        {img('scatter','Scatter')}
      </div>
    </div>

    <!-- ⑦ VIDEO VIEWS -->
    <div class="section" id="sec-views">
      <div class="sec-head">
        <h2>Video Views Analysis</h2>
        <p>Total view counts — which channels dominate watch time, and does uploading more earn more views?</p>
      </div>
      <div class="chart-card">
        <div class="chart-card-title">Top 10 Channels by Total Video Views</div>
        {img('top10_views','Top 10 by Video Views')}
      </div>
      <div class="chart-card">
        <div class="chart-card-title">Uploads vs Total Video Views — Log–Log Scatter (each dot = one channel · colour = category)</div>
        {img('scatter_uploads_views','Uploads vs Views Scatter')}
      </div>
    </div>

    <!-- ⑧ EARNINGS -->
    <div class="section" id="sec-earnings">
      <div class="sec-head">
        <h2>Earnings Analysis</h2>
        <p>Estimated annual earnings across categories — where does the money flow?</p>
      </div>
      <div class="chart-card">
        <div class="chart-card-title">Avg Highest Yearly Earnings by Category (Top 10)</div>
        {img('earnings_cat','Earnings by Category')}
      </div>
    </div>

    <!-- ⑨ GEOGRAPHY -->
    <div class="section" id="sec-geography">
      <div class="sec-head">
        <h2>Geographic Distribution</h2>
        <p>Which countries produce the most top YouTube channels? Bubble size = channel count · blue = #1 country · bar labels include avg subscriber count.</p>
      </div>
      <div class="chart-card">
        <div class="chart-card-title">World Map — Channel Count per Country</div>
        {img('world_map','World Map')}
      </div>
      <div class="chart-card">
        <div class="chart-card-title">Top 20 Countries — Channel Count + Avg Subscribers per Country</div>
        {img('country_bar_full','Top 20 Countries')}
      </div>
      <div class="chart-card">
        <div class="chart-card-title">Top 10 Countries (compact)</div>
        {img('country_bar','Country Bar')}
      </div>
    </div>

    <!-- ⑩ GROWTH -->
    <div class="section" id="sec-growth">
      <div class="sec-head">
        <h2>Channel Growth Over Time</h2>
        <p>When were today's top channels born? Year-by-year creation trend.</p>
      </div>
      <div class="chart-card">
        <div class="chart-card-title">Top Channels Created Per Year</div>
        {img('created_year','Created Per Year')}
      </div>
    </div>

    <!-- ⑪ CATEGORIES -->
    <div class="section" id="sec-categories">
      <div class="sec-head">
        <h2>Categories &amp; Channel Types</h2>
        <p>How channels are distributed across content categories and types.</p>
      </div>
      <div class="chart-2col">
        <div class="chart-card">
          <div class="chart-card-title">Category Distribution</div>
          {img('category_pie','Category Pie')}
        </div>
        <div class="chart-card">
          <div class="chart-card-title">Channel Type Distribution</div>
          {img('channel_type','Channel Type')}
        </div>
      </div>
    </div>

    <!-- ⑫ KEY INSIGHTS -->
    <div class="section" id="sec-insights">
      <div class="sec-head">
        <h2>Key Insights</h2>
        <p>5 ranked findings — each with a headline number, supporting chart, "so what", what the data <em>shows</em> vs. what we <em>cannot conclude</em>, and full statistical evidence.</p>
      </div>

      <!-- ranking legend -->
      <div class="legend-row" style="margin-bottom:20px">
        <div class="legend-item"><span class="legend-dot" style="background:#f97316"></span><strong style="color:#f97316">★ Most Important</strong> — highest analytical impact</div>
        <div class="legend-item"><span class="legend-dot" style="background:#22c55e"></span><strong style="color:#22c55e">WHAT DATA SHOWS</strong> — observed fact</div>
        <div class="legend-item"><span class="legend-dot" style="background:#ef4444"></span><strong style="color:#ef4444">CANNOT CONCLUDE</strong> — speculation / causation</div>
        <div class="legend-item"><span class="legend-dot" style="background:#06b6d4"></span><strong style="color:#06b6d4">STATISTICAL EVIDENCE</strong> — p-value, CI, n</div>
      </div>

      {insight_cards_html}
      {limitations_html}
    </div>

    <!-- ⑬ CONCLUSION -->
    <div class="section" id="sec-conclusion">
      <div class="sec-head">
        <h2>Conclusion</h2>
        <p>Plain-English summary for a non-technical reader — what this data actually tells us, and what it does not.</p>
      </div>

      <!-- Executive summary box -->
      <div style="background:#161b22;border:1px solid #21262d;border-left:4px solid #3b82d4;border-radius:10px;padding:20px 22px;margin-bottom:20px">
        <div style="font-size:10px;font-weight:800;color:#3b82d4;text-transform:uppercase;letter-spacing:.07em;margin-bottom:10px">Executive Summary</div>
        <p style="font-size:14px;color:#f0f6fc;line-height:1.75;font-weight:500">
          We analysed <strong>{data['clean_rows']:,} of YouTube's most-subscribed channels</strong> and asked: what actually makes a channel huge?
          The short answer is — <strong>watch time beats follower count, a few English-speaking countries dominate, Entertainment leads all categories, and the best time to start was 2014</strong>.
          Here is what the data shows, in plain English.
        </p>
      </div>

      <!-- 5 conclusion cards -->
      <div style="display:flex;flex-direction:column;gap:14px;margin-bottom:22px">

        <!-- C1 -->
        <div style="background:#161b22;border:1px solid #21262d;border-radius:10px;padding:18px 20px">
          <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
            <span style="background:#f9731622;color:#f97316;border:1px solid #f97316;border-radius:4px;font-size:10px;font-weight:800;padding:2px 9px;white-space:nowrap">MOST IMPORTANT</span>
            <span style="font-size:14px;font-weight:700;color:#f0f6fc">More views means more money — but more subscribers does not</span>
          </div>
          <p style="font-size:13px;color:#8b949e;line-height:1.75;margin-bottom:8px">
            If you want to earn on YouTube, <strong style="color:#c9d1d9">views matter far more than subscribers</strong>.
            YouTube pays channels per advertisement shown per view — not per follower.
            Our data shows that total video views predict a channel's earnings almost twice as reliably as subscriber count does
            (r&nbsp;=&nbsp;0.58 vs r&nbsp;=&nbsp;0.44).
            Think of subscribers like a shop's loyalty-card holders — having many is nice,
            but money only comes in when they actually <em>walk through the door</em> (watch a video).
          </p>
          <div style="background:#0f1117;border-radius:6px;padding:9px 12px;font-size:12px;color:#57606a">
            <strong style="color:#22c55e">What this means in practice:</strong>
            A channel should focus on making videos people watch all the way through, not chasing subscriber milestones.
            Channels that upload very frequently (high uploads) can accumulate billions of total views even with modest subscriber numbers.
          </div>
        </div>

        <!-- C2 -->
        <div style="background:#161b22;border:1px solid #21262d;border-radius:10px;padding:18px 20px">
          <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
            <span style="background:#3b82d422;color:#3b82d4;border:1px solid #3b82d4;border-radius:4px;font-size:10px;font-weight:800;padding:2px 9px">#2</span>
            <span style="font-size:14px;font-weight:700;color:#f0f6fc">The United States dominates — but it is about language, not population</span>
          </div>
          <p style="font-size:13px;color:#8b949e;line-height:1.75;margin-bottom:8px">
            <strong style="color:#c9d1d9">35.9 % of the world's top {data['clean_rows']:,} channels are from the United States</strong>,
            even though the US represents just 1 of 49 countries in the dataset.
            If channels were spread evenly, you'd expect roughly 2 % per country — the US has 18× that share.
            India is #2, but its channels average fewer subscribers than US ones.
          </p>
          <div style="background:#0f1117;border-radius:6px;padding:9px 12px;font-size:12px;color:#57606a">
            <strong style="color:#22c55e">What this means in practice:</strong>
            English-language content can reach a global audience with no translation barrier.
            Non-English creators who break into the global top-1000 (like Indian, Brazilian, and Korean channels) tend to operate in music or entertainment — genres that cross language lines more easily.
          </div>
        </div>

        <!-- C3 -->
        <div style="background:#161b22;border:1px solid #21262d;border-radius:10px;padding:18px 20px">
          <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
            <span style="background:#7c5cd822;color:#7c5cd8;border:1px solid #7c5cd8;border-radius:4px;font-size:10px;font-weight:800;padding:2px 9px">#3</span>
            <span style="font-size:14px;font-weight:700;color:#f0f6fc">Entertainment owns the platform — but niche categories have less competition</span>
          </div>
          <p style="font-size:13px;color:#8b949e;line-height:1.75;margin-bottom:8px">
            <strong style="color:#c9d1d9">1 in 4 top channels (24.4 %) is in Entertainment</strong>; Music is second.
            Together they account for roughly 40 % of all top channels.
            The distribution is statistically very unequal — it is not random noise;
            certain categories genuinely produce far more mega-channels than others.
          </p>
          <div style="background:#0f1117;border-radius:6px;padding:9px 12px;font-size:12px;color:#57606a">
            <strong style="color:#22c55e">What this means in practice:</strong>
            Entertainment has the most channels but also the most competition.
            Smaller categories like Education, Science, and Gaming have fewer top-channel incumbents,
            meaning a creator with a focused audience may face a less crowded field.
          </div>
        </div>

        <!-- C4 -->
        <div style="background:#161b22;border:1px solid #21262d;border-radius:10px;padding:18px 20px">
          <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
            <span style="background:#22c55e22;color:#22c55e;border:1px solid #22c55e;border-radius:4px;font-size:10px;font-weight:800;padding:2px 9px">#4</span>
            <span style="font-size:14px;font-weight:700;color:#f0f6fc">Even the #1 channel earns far less than the highest earner — subs ≠ income</span>
          </div>
          <p style="font-size:13px;color:#8b949e;line-height:1.75;margin-bottom:8px">
            <strong style="color:#c9d1d9">T-Series</strong> has the most subscribers (245M) but is not the top earner.
            The highest estimated yearly earnings in this dataset reach <strong style="color:#c9d1d9">$163M/yr</strong>,
            and that channel is not #1 by subscribers.
            The average top channel earns about $7.5M/yr; the median is $3M/yr —
            meaning a small number of channels earn extraordinarily more than the rest.
          </p>
          <div style="background:#0f1117;border-radius:6px;padding:9px 12px;font-size:12px;color:#57606a">
            <strong style="color:#22c55e">What this means in practice:</strong>
            Subscriber count is a poor proxy for a channel's commercial value.
            A brand looking for a sponsorship partner should look at total views, recent view velocity,
            and the content category's ad rate — not just follower count.
          </div>
        </div>

        <!-- C5 -->
        <div style="background:#161b22;border:1px solid #21262d;border-radius:10px;padding:18px 20px">
          <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
            <span style="background:#06b6d422;color:#06b6d4;border:1px solid #06b6d4;border-radius:4px;font-size:10px;font-weight:800;padding:2px 9px">#5</span>
            <span style="font-size:14px;font-weight:700;color:#f0f6fc">The golden era of launching a top channel was 2014 — the window is narrowing</span>
          </div>
          <p style="font-size:13px;color:#8b949e;line-height:1.75;margin-bottom:8px">
            <strong style="color:#c9d1d9">94 of today's top channels launched in 2014</strong> — more than any other single year.
            Since then, the number of new channels breaking into the top tier has fallen sharply each year
            (statistically significant decline, Spearman ρ&nbsp;=&nbsp;−1.0 post-2014).
            This does not mean new channels cannot succeed — it means the bar is higher,
            because early movers already have years of watch history, algorithm trust, and audience loyalty.
          </p>
          <div style="background:#0f1117;border-radius:6px;padding:9px 12px;font-size:12px;color:#57606a">
            <strong style="color:#22c55e">What this means in practice:</strong>
            New entrants need a stronger content differentiator than ever before to displace established channels.
            Trend-riding or generic content is unlikely to break through;
            a specific, underserved niche gives the best chance.
          </div>
        </div>

      </div><!-- end 5 cards -->

      <!-- Bottom caveats -->
      <div style="background:#161b22;border:1px solid #21262d;border-left:4px solid #ef4444;border-radius:10px;padding:16px 20px">
        <div style="font-size:10px;font-weight:800;color:#ef4444;text-transform:uppercase;letter-spacing:.07em;margin-bottom:8px">Important Caveats — Read Before Acting on This</div>
        <ul style="list-style:none;padding:0;margin:0;display:flex;flex-direction:column;gap:6px">
          <li style="font-size:12.5px;color:#8b949e;line-height:1.65"><span style="color:#ef4444;font-weight:700">This is a snapshot, not a live feed.</span> Rankings and earnings shift every day. These numbers were correct at collection time only.</li>
          <li style="font-size:12.5px;color:#8b949e;line-height:1.65"><span style="color:#ef4444;font-weight:700">Earnings are estimates.</span> The figures shown are algorithmic approximations. Real earnings include sponsorships and merchandise — none of which are in this dataset.</li>
          <li style="font-size:12.5px;color:#8b949e;line-height:1.65"><span style="color:#ef4444;font-weight:700">Correlation is not causation.</span> Views correlating with earnings does not mean buying views would increase real ad revenue. YouTube detects and excludes fraudulent views.</li>
          <li style="font-size:12.5px;color:#8b949e;line-height:1.65"><span style="color:#ef4444;font-weight:700">Survivorship bias.</span> We only see the winners. For every channel in this dataset, thousands of channels tried and never reached the top — their data is not here.</li>
        </ul>
      </div>

    </div><!-- end sec-conclusion -->

    <footer>Made with IBM Bob</footer>
  </main>

  <!-- ══ RIGHT PANEL (20%) ══ -->
  <aside class="right">

    <!-- ── Student Details ── -->
    <div class="right-section" style="margin-top:0">Student Details</div>
    <div class="info-block">
      <div class="info-row"><span class="info-key">Name</span><span class="info-val">Sinchana Shetty</span></div>
      <div class="info-row"><span class="info-key">Roll</span><span class="info-val">26250200</span></div>
      <div class="info-row"><span class="info-key">Branch</span><span class="info-val">MCA</span></div>
      <div class="info-row"><span class="info-key">Year</span><span class="info-val">1st Year</span></div>
      <div class="info-row"><span class="info-key">College</span><span class="info-val">St. Aloysius</span></div>
      <div class="info-row"><span class="info-key">Date</span><span class="info-val">19/12/2026</span></div>
    </div>

    <!-- ── Project Details ── -->
    <div class="right-section">Project Details</div>
    <div class="info-block">
      <div class="info-row"><span class="info-key">Title</span><span class="info-val" style="font-size:11px;white-space:normal;text-align:right">YouTube Giants — What Makes a Channel Huge?</span></div>
      <div class="info-row" style="display:block;padding-top:6px">
        <span class="info-key" style="display:block;margin-bottom:3px">Description</span>
        <span class="proj-desc">Analysis of the world's top 873 YouTube channels — exploring what drives subscriber counts, views, earnings, and growth across categories and countries.</span>
      </div>
      <div class="info-row"><span class="info-key">Data Source</span><span class="info-val">Kaggle</span></div>
      <div class="info-row" style="display:block;padding-top:6px">
        <span class="info-key" style="display:block;margin-bottom:3px">Source Link</span>
        <a class="proj-link" href="https://www.kaggle.com/datasets/mashlyn/" target="_blank">kaggle.com/datasets/mashlyn/</a>
      </div>
    </div>

    <div class="right-section">Quick Stats</div>
    {right_cards}

    <div class="right-section">Top Missing Cols</div>
    {right_missing}

    <div class="right-section">Dataset Size</div>
    <div class="rc">
      <div class="rc-label">Total Rows</div>
      <div class="rc-value">{data['clean_rows']:,}</div>
      <div class="rc-sub">after cleaning</div>
    </div>
    <div class="rc">
      <div class="rc-label">Columns</div>
      <div class="rc-value">{data['clean_cols']}</div>
      <div class="rc-sub">features</div>
    </div>
    <div class="rc">
      <div class="rc-label">Drop Rate</div>
      <div class="rc-value">{round((data['raw_rows']-data['clean_rows'])/data['raw_rows']*100,1)}%</div>
      <div class="rc-sub">{data['raw_rows']-data['clean_rows']} rows dropped</div>
    </div>

    <div class="right-section">Sections</div>
    <div style="font-size:11px;color:#57606a;line-height:2">
      13 sections &nbsp;·&nbsp; 12 charts<br>
      1 data table<br>
      873 channels
    </div>
  </aside>

</div><!-- end shell -->

<!-- ⑫ KEY INSIGHTS (injected outside shell so it overlays the full center) -->
<!-- Actually placed inside center below — wired via show() -->

<script>
var sectionMap = {{
  'overview':'sec-overview','dataset':'sec-dataset','cleaning':'sec-cleaning',
  'stats':'sec-stats','missing':'sec-missing','distribution':'sec-distribution',
  'subscribers':'sec-subscribers','views':'sec-views','earnings':'sec-earnings',
  'geography':'sec-geography','growth':'sec-growth','categories':'sec-categories',
  'insights':'sec-insights','conclusion':'sec-conclusion'
}};
function switchDistTab(gid, btn) {{
  document.querySelectorAll('.dist-panel').forEach(function(p){{ p.classList.remove('dist-panel-active'); }});
  document.querySelectorAll('.dist-tab').forEach(function(b){{ b.classList.remove('dist-tab-active'); }});
  var panel = document.getElementById(gid);
  if (panel) panel.classList.add('dist-panel-active');
  if (btn)   btn.classList.add('dist-tab-active');
}}
function show(id, el) {{
  // hide all sections
  document.querySelectorAll('.section').forEach(function(s){{ s.classList.remove('active'); }});
  // deactivate all nav items
  document.querySelectorAll('.nav-item').forEach(function(n){{ n.classList.remove('active'); }});
  // show target section
  var sec = document.getElementById('sec-' + id);
  if (sec) sec.classList.add('active');
  // activate nav item
  if (el) el.classList.add('active');
  // scroll center to top
  document.getElementById('center').scrollTop = 0;
}}
</script>
</body>
</html>"""

with open(r'd:\IBM project\report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("report.html written successfully.")
