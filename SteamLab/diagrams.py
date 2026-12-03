"""Saturation curves are generated from the same water equation of state."""
from functools import lru_cache
from CoolProp.CoolProp import PropsSI
from matplotlib.figure import Figure
from calculator import TC

@lru_cache(maxsize=1)
def dome():
    # Stay just below criticality, where the two branches meet.
    low = PropsSI('Ttriple', 'Water') + .01
    rows = []
    for i in range(160):
        temperature = low + (TC - .01 - low) * i / 159
        row = []
        for quality in (0, 1):
            pressure = PropsSI('P', 'T', temperature, 'Q', quality, 'Water')
            entropy = PropsSI('Smass', 'T', temperature, 'Q', quality, 'Water')
            density = PropsSI('Dmass', 'T', temperature, 'Q', quality, 'Water')
            row.append((temperature - 273.15, pressure / 1000, entropy / 1000, 1 / density))
        rows.append(row)
    return rows

def make_figure(result, kind, dark=True):
    bg, fg = ('#142236', '#dce8f4') if dark else ('#ffffff', '#20344d')
    fig = Figure(figsize=(7, 5), dpi=100, facecolor=bg)
    ax = fig.add_subplot(111, facecolor=bg)
    for spine in ax.spines.values(): spine.set_color(fg)
    ax.tick_params(colors=fg)
    ax.xaxis.label.set_color(fg); ax.yaxis.label.set_color(fg)
    rows = dome()
    for branch, label in ((0, 'Saturated liquid'), (1, 'Saturated vapor')):
        data = [row[branch] for row in rows]
        ax.plot([d[2 if kind == 'T–s' else 3] for d in data],
                [d[0 if kind == 'T–s' else 1] for d in data], label=label, color=['#35c8e8', '#f9a65a'][branch])
    critical_density = PropsSI('rhocrit', 'Water')
    critical_x = (PropsSI('Smass', 'T', TC, 'Dmass', critical_density, 'Water') / 1000
                  if kind == 'T–s' else 1 / critical_density)
    critical_y = TC - 273.15 if kind == 'T–s' else PropsSI('Pcrit', 'Water') / 1000
    ax.scatter([critical_x], [critical_y], marker='D', s=32, color='#f4d35e', label='Critical point', zorder=4)
    if result:
        v = result['values']
        ax.scatter([v['s'] / 1000 if kind == 'T–s' else v['v']], [v['T'] - 273.15 if kind == 'T–s' else v['P'] / 1000], color='#e65d85', s=70, edgecolors='white', label='Current state', zorder=5)
    if kind == 'T–s':
        ax.set_xlabel('Specific entropy (kJ/kg·K)'); ax.set_ylabel('Temperature (°C)')
    else:
        ax.set_xscale('log'); ax.set_yscale('log')
        ax.set_xlabel('Specific volume (m³/kg)'); ax.set_ylabel('Pressure (kPa)')
    ax.grid(alpha=.15); ax.legend(fontsize=8); fig.tight_layout()
    return fig
