"""Small display helpers for the Phase 1 notebook. Inputs are aggregates only."""
from html import escape

from IPython.display import HTML, display
import pandas as pd
import plotly.graph_objects as go

RUST, BLUE, SAND, SAGE = "#B65C40", "#527F9C", "#D5AE78", "#859B91"
INK, GRAY, GRID = "#333333", "#727676", "#e7e8e6"
RAMP = ["#faf7f1", "#efd9bb", "#dfaa7b", "#bd6848", "#853b30"]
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
        colorbar=dict(orientation="h",thickness=9,len=.68,x=.5,y=-.17,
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
