"""Small display helpers for the Phase 1 notebook. Inputs are aggregates only."""
from html import escape

from IPython.display import HTML, display
import pandas as pd
import plotly.graph_objects as go

RUST, BLUE, SAND, SAGE = "#C68C72", "#91B4C5", "#E2C78F", "#B1C4B5"
BRICK, STEEL, OCHRE = "#A55136", "#366F87", "#99702F"
HALO = 1.8
# Optional Matplotlib style for notebooks that use the same graphics system.
MPL_STYLE = {"lines.linewidth":1.7, "lines.marker":"o", "lines.markersize":6,
             "lines.markeredgewidth":HALO, "lines.markeredgecolor":"white",
             "lines.markerfacecolor":"auto", "axes.facecolor":"white",
             "axes.edgecolor":"#D2D5D8", "text.color":"#41464B"}
INK, GRAY, GRID = "#41464B", "#73787D", "#eceeed"
RAMP = ["#f8f6f0", "#efdfc2", "#dfb999", "#c68c72", "#964b37"]
_loaded = False


def table(frame, style="summary"):
    """Format counts independently of pandas' numeric type promotion."""
    data = frame.copy()
    for col in data.select_dtypes("integer"):
        data[col] = data[col].map("{:,}".format)
    html = data.to_html(index=False, border=0, classes=style, justify="left")
    display(HTML(f'<div class="table-wrap">{html}</div>'))


def draw(fig, title, caption, height=320, width=800, top=14, choices=None):
    """Embed Plotly once. Use fluid width, restrained axes and native hover."""
    global _loaded
    fig.update_layout(template="none",height=height,autosize=True,
        margin=dict(t=top,r=14,l=8,b=8),paper_bgcolor="white",plot_bgcolor="white",
        font=dict(family="Segoe UI, Arial, sans-serif",size=12,color=INK),
        hoverlabel=dict(bgcolor="white",font_size=13),separators=".,",
        legend=dict(orientation="h",x=0,y=-.22,font_size=12),
        hovermode="closest",dragmode=False)
    for trace in fig.data:
        if trace.type == "scatter" and "lines" in (trace.mode or ""):
            trace.line.width = 1.8
            if "markers" in trace.mode:
                trace.marker.update(size=8, color=trace.line.color,
                                    line=dict(color="white",width=HALO))
    for axis in [fig.update_xaxes,fig.update_yaxes]:
        axis(automargin=True,gridcolor=GRID,zerolinecolor="#9b9f9e",
             fixedrange=True,tickfont_color="#515454",title_font_size=12)
    # Native select supports keyboard navigation and the phone's own picker.
    control, callback = "", None
    if choices:
        options = "".join(f'<option>{escape(label)}</option>' for label in choices)
        control = f'<label class="picker">Route and direction <select>{options}</select></label>'
        callback = """
        const plot = document.getElementById('{plot_id}');
        const picker = plot.closest('.chart').querySelector('select');
        picker.addEventListener('change', () => {
            const i = picker.selectedIndex;
            const visible = plot.data.map((_, k) => k === i);
            const rows = Math.max(...plot.data[i].y) + 1;
            Plotly.update(plot, {visible}, {
                'yaxis.range': [rows - 0.5, -0.5],
                'yaxis.domain': [1 - rows / 7, 1],
                'autosize': true
            });
        });
        """
    html = fig.to_html(full_html=False,include_plotlyjs=not _loaded,post_script=callback,
                       config=dict(displayModeBar=False,responsive=True))
    _loaded = True
    display(HTML(f'<div class="chart" style="width:{width}px">'
                 f'<div class="chart-title">{escape(title)}</div>{control}{html}'
                 f'<div class="chart-note">{escape(caption)}</div></div>'))


def heat(frame, row, value, ceiling, unit, minimum):
    # Match colors within each measure. Empty cells must not encode zero.
    frame = frame[frame.n >= minimum]
    def matrix(column):
        return frame.pivot(index=row,columns="hr",values=column).reindex(columns=range(5,23))
    z = matrix(value)
    assert z.max().max() <= ceiling and z.min().min() >= 0
    return go.Heatmap(x=z.columns.tolist(), y=z.index.tolist(), z=z.values.tolist(),
        customdata=matrix("n").values.tolist(), hoverongaps=False,
        xgap=1,ygap=1,zmin=0,zmax=ceiling,colorscale=RAMP,
        colorbar=dict(orientation="h",thickness=9,len=.68,x=.5,y=-.21,
                      yanchor="top",ticksuffix=unit,nticks=5,outlinewidth=0),
        hovertemplate="%{y} · %{x}:00<br>%{z:.2f}"+unit+
                      "<br>%{customdata:,} departures<extra></extra>")


def hour_axis(fig):
    fig.update_xaxes(tick0=6,dtick=2,range=[4.5,22.5],showgrid=False,zeroline=False)
    fig.update_yaxes(showgrid=False,zeroline=False)


def split_plot(frame, x, title, caption):
    """Pair the signed components with their observed sum."""
    fig = go.Figure()
    for col, label, color in [("dwell","Dwell",RUST),("sail","Sailing",BLUE)]:
        fig.add_bar(x=frame[x],y=frame[col],name=label,marker_color=color,
                    width=.36 if x=="route" else .53,customdata=frame.n,
                    hovertemplate="%{x} · %{y:+.2f} min<br>n = %{customdata:,}<extra>"+label+"</extra>")
    fig.add_scatter(x=frame[x],y=frame.mean_change,name="Net",mode="markers",
                    marker=dict(size=7,color=INK,symbol="diamond"),customdata=frame.n,
                    hovertemplate="%{x} · %{y:+.2f} min<br>n = %{customdata:,}<extra>Net</extra>")
    fig.update_layout(barmode="relative")
    fig.update_yaxes(range=[-7.5,7.5],dtick=3,ticksuffix=" min")
    fig.update_xaxes(showgrid=False)
    if x=="hr":
        fig.update_xaxes(tick0=6,dtick=2)
    draw(fig,title,caption,325)


def overview_grid(trips, visits, sources, files, period):
    """Size figures use raw counts. Adjacent-event denominators appear in the analysis."""
    def floor_label(n):
        return f"{int(n)//10000*10000:,}+"

    months = pd.period_range(period.first_time, period.last_time, freq="M")
    metrics = [
        (floor_label(trips), "Ferry Trips", "Raw trip records across all routes."),
        (floor_label(visits), "Stop Visits", "Recorded calls from origin to terminal."),
        (floor_label(sources.loc["Ridership","records"]), "Ridership Records", "Passenger activity by trip and stop."),
        (f"{len(months)} months", "Operational Coverage",
         f"{months[0].strftime('%B %Y')} through {months[-1].strftime('%B %Y')}.")
    ]
    cells = "".join(f'<div><strong>{number}</strong><b>{label}</b><span>{note}</span></div>'
                    for number,label,note in metrics)
    icons = [
        "M3 14l9-4 9 4-3 5H6z M6 12V6h12v6 M10 6V3h4v3 M3 22q3-2 6 0 3-2 6 0 3-2 6 0",
        "M12 22S4 14 4 9a8 8 0 1 1 16 0c0 5-8 13-8 13Z M15 9a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
        "M6 16a5 5 0 0 1 0-10 7 7 0 0 1 13 3 3.5 3.5 0 0 1 0 7H6 M6 20h9 M17 20h3"
    ]
    rows = []
    for i,(key,title) in enumerate([("AIS","AIS Maritime Traffic"),("Swiftly","Swiftly GPS Telemetry"),
                                    ("Environment","Environmental Data")]):
        group = sources[sources.group==key]
        start = pd.Timestamp(group.first_time.min()).strftime("%b %Y")
        end = pd.Timestamp(group.last_time.max()).strftime("%b %Y")
        volume = group.bytes_total.sum()
        size = f"{volume/1e9:.2f} GB" if volume>=1e9 else f"{volume/1e6:.1f} MB"
        if key=="Environment":
            detail = "Weather, tides, water levels and currents. Series overlap in time."
        else:
            gaps = files.loc[files.source==key,"sample_median_s"]
            assert gaps.count()==group.files.sum()
            label = "maritime IDs (MMSI)" if key=="AIS" else "vehicle IDs"
            detail = (f"{int(group.unique_ids.iloc[0]):,} {label} · "
                      f"{gaps.min():g}–{gaps.max():g} s between reports¹")
        rows.append(f'<div class="feed"><svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true">'
                    f'<path d="{icons[i]}"/></svg><div><b>{title}</b>'
                    f'<span>{int(group.records.sum()):,} records · {int(group.files.sum())} files · {size} · {start} – {end}</span>'
                    f'<span>{detail}</span></div></div>')
    display(HTML(f'<section class="overview"><div class="metrics">{cells}</div>'
                 f'<div class="feeds">{"".join(rows)}</div>'
                 '<p class="sampling">¹ Range of monthly median gaps within the same identifier, sampled from the first '
                 '100,000 rows per file. Sampling varies. Raw tracks were profiled only. The analysis uses existing '
                 'hourly traffic summaries.</p></section>'))


def matrix(counts):
    """Each row has its own risk set. Keep exact counts visible without hover."""
    labels = [["Stability","Initiation"],["Recovery","Persistence"]]
    rows = []
    for i,values in enumerate(counts):
        cells = []
        for j,n in enumerate(values):
            cells.append(f'<td class="state{i}{j}"><span class="state-label">{labels[i][j]}</span>'
                         f'<strong>{n/sum(values):.1%}</strong><span>{n:,} pairs</span></td>')
        rows.append(f'<tr><th scope="row">{["Normal","Delayed"][i]}<span>n = {sum(values):,}</span></th>'
                    f'{"".join(cells)}</tr>')
    display(HTML('<table class="transition" aria-label="Departure transition probabilities by previous state">'
                 '<thead><tr><th>Previous ↓</th><th scope="col">Next normal</th><th scope="col">Next delayed</th>'
                 '</tr></thead><tbody>'+''.join(rows)+'</tbody></table>'))
