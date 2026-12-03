"""Desktop interface; thermodynamic calculations live in calculator.py."""
import csv
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from calculator import calculate
from units import UNITS, NAMES, from_si
import history

COLORS = {'Compressed liquid': '#3989e8', 'Saturated liquid': '#20bcd4', 'Saturated mixture': '#a77bef', 'Saturated vapor': '#f4a44b', 'Superheated steam': '#ee6871', 'Supercritical fluid': '#b3bdcc'}
EXAMPLES = [[('P','100','kPa'),('T','25','°C')], [('P','100','kPa'),('x','0','decimal')], [('P','100','kPa'),('x','0.5','decimal')], [('P','100','kPa'),('x','1','decimal')], [('P','100','kPa'),('T','200','°C')]]

class SteamLab(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode('dark'); ctk.set_default_color_theme('blue')
        self.title('SteamLab — Thermodynamic Property Calculator'); self.geometry('1250x800'); self.minsize(900, 600)
        self.result = None; self.items = history.load(); self.example_index = 0; self.precision = tk.IntVar(value=5)
        self.grid_columnconfigure(1, weight=1); self.grid_rowconfigure(0, weight=1)
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color='#111d2d'); sidebar.grid(row=0, column=0, sticky='ns'); sidebar.grid_propagate(False)
        ctk.CTkLabel(sidebar, text='◈  SteamLab', font=ctk.CTkFont(size=24, weight='bold'), text_color='#61d3ed').pack(anchor='w', padx=20, pady=(28,4))
        ctk.CTkLabel(sidebar, text='ENGINEERING WORKSPACE', font=ctk.CTkFont(size=10), text_color='#8aa0b7').pack(anchor='w', padx=22, pady=(0,30))
        for title, action in [('Property Calculator', self.calculator_page), ('Thermodynamic Diagrams', self.diagram_page), ('Calculation History', self.history_page), ('Theory and Equations', self.theory_page), ('Help and User Guide', self.help_page), ('Settings', self.settings_page), ('About the Project', self.about_page)]:
            ctk.CTkButton(sidebar, text=title, anchor='w', fg_color='transparent', hover_color='#263d56', command=action).pack(fill='x', padx=10, pady=3)
        self.body = ctk.CTkScrollableFrame(self, fg_color='#0c1726'); self.body.grid(row=0, column=1, sticky='nsew')
        self.calculator_page()

    def clear(self, title, subtitle):
        for widget in self.body.winfo_children(): widget.destroy()
        self.body.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self.body, text=title, font=ctk.CTkFont(size=29, weight='bold'), anchor='w').grid(row=0, column=0, sticky='ew', padx=25, pady=(22,0))
        ctk.CTkLabel(self.body, text=subtitle, text_color='#9bb0c5', anchor='w').grid(row=1, column=0, sticky='ew', padx=25, pady=(0,18))

    def calculator_page(self):
        self.clear('Property Calculator', 'Define two independent properties to determine the water state.')
        card = ctk.CTkFrame(self.body, fg_color='#17283b', corner_radius=14); card.grid(row=2, column=0, sticky='ew', padx=25, pady=5)
        card.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(card, text='STATE INPUTS', font=ctk.CTkFont(size=12, weight='bold'), text_color='#77cee2').grid(row=0, column=0, columnspan=3, sticky='w', padx=18, pady=(16,8))
        self.props, self.entries, self.input_units = [], [], []
        for i, initial in enumerate(('P','T')):
            p = tk.StringVar(value=initial); u = tk.StringVar(value=UNITS[initial][0])
            menu = ctk.CTkOptionMenu(card, values=list(UNITS), variable=p, command=lambda value, n=i: self.change_prop(n, value), width=130)
            menu.grid(row=i+1,column=0,padx=18,pady=6,sticky='ew')
            entry = ctk.CTkEntry(card, placeholder_text='Enter value'); entry.grid(row=i+1,column=1,padx=5,pady=6,sticky='ew')
            unit = ctk.CTkOptionMenu(card, values=list(UNITS[initial]), variable=u, width=150); unit.grid(row=i+1,column=2,padx=18,pady=6)
            self.props.append(p); self.entries.append(entry); self.input_units.append((u,unit))
        buttons = ctk.CTkFrame(card, fg_color='transparent'); buttons.grid(row=3,column=0,columnspan=3,sticky='w',padx=18,pady=16)
        for label, fn in [('Calculate', self.run), ('Reset', self.reset), ('Load Example', self.example)]:
            ctk.CTkButton(buttons, text=label, command=fn, width=130, fg_color='#087fa8' if label == 'Calculate' else '#31475d').pack(side='left', padx=(0,8))
        self.status = ctk.CTkLabel(self.body, text='', wraplength=800, justify='left', anchor='w'); self.status.grid(row=3,column=0,sticky='ew',padx=30,pady=10)
        self.results = ctk.CTkFrame(self.body, fg_color='#17283b', corner_radius=14); self.results.grid(row=4,column=0,sticky='ew',padx=25,pady=5)
        self.render_results()

    def change_prop(self, index, value):
        var, menu = self.input_units[index]; menu.configure(values=list(UNITS[value])); var.set(UNITS[value][0])

    def read_pairs(self):
        return [(self.props[i].get(), self.entries[i].get(), self.input_units[i][0].get()) for i in range(2)]

    def set_pairs(self, pairs):
        for i, (prop, value, unit) in enumerate(pairs):
            self.props[i].set(prop); self.change_prop(i, prop); self.input_units[i][0].set(unit)
            self.entries[i].delete(0,'end'); self.entries[i].insert(0,str(value))

    def run(self):
        try:
            pairs = self.read_pairs(); self.result = calculate(pairs)
        except ValueError as exc:
            self.result = None; self.status.configure(text=str(exc), text_color='#ff8d97'); self.render_results(); return
        self.status.configure(text=self.result['state'] + '   •   ' + self.result['explanation'], text_color=COLORS[self.result['state']])
        try: history.add(self.items, pairs)
        except OSError: self.status.configure(text=self.result['state'] + ' — calculated, but history could not be saved.', text_color='#f4a44b')
        self.render_results()

    def reset(self):
        self.result = None; self.calculator_page()

    def example(self):
        self.set_pairs(EXAMPLES[self.example_index % len(EXAMPLES)]); self.example_index += 1; self.run()

    def render_results(self):
        for widget in self.results.winfo_children(): widget.destroy()
        self.results.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(self.results, text='CALCULATED PROPERTIES', text_color='#77cee2', font=ctk.CTkFont(size=12,weight='bold')).grid(row=0,column=0,columnspan=3,sticky='w',padx=18,pady=14)
        self.output_units = {}
        for row, prop in enumerate(UNITS, 1):
            given = self.result and prop in self.result['inputs']
            ctk.CTkLabel(self.results,text=f'{NAMES[prop]}  {prop}' + ('  • INPUT' if given else ''), text_color='#65d1e8' if given else None).grid(row=row,column=0,sticky='w',padx=18,pady=4)
            label = ctk.CTkLabel(self.results,text='—',anchor='e',font=ctk.CTkFont(size=15,weight='bold')); label.grid(row=row,column=1,sticky='ew',padx=10)
            var = tk.StringVar(value=UNITS[prop][0]); self.output_units[prop] = (var,label)
            ctk.CTkOptionMenu(self.results,values=list(UNITS[prop]),variable=var,width=150,command=lambda _, p=prop: self.update_value(p)).grid(row=row,column=2,padx=18,pady=4)
            self.update_value(prop)
        if self.result:
            x = self.result['values']['x']
            if x is not None:
                ctk.CTkLabel(self.results,text=f'Composition by mass: liquid {100*(1-x):.1f}%  /  vapor {100*x:.1f}%').grid(row=8,column=0,columnspan=3,sticky='w',padx=18,pady=(15,4))
                bar = ctk.CTkProgressBar(self.results,progress_color='#f4a44b'); bar.grid(row=9,column=0,columnspan=3,sticky='ew',padx=18,pady=(0,12)); bar.set(x)
            ctk.CTkLabel(self.results,text=self.explanation(),justify='left',anchor='w',wraplength=750,text_color='#afc2d4').grid(row=10,column=0,columnspan=3,sticky='ew',padx=18,pady=15)
            actions = ctk.CTkFrame(self.results,fg_color='transparent'); actions.grid(row=11,column=0,columnspan=3,sticky='w',padx=18,pady=(0,18))
            ctk.CTkButton(actions,text='Export CSV',command=self.export,width=120).pack(side='left',padx=(0,8))
            ctk.CTkButton(actions,text='Copy results',command=self.copy,width=120).pack(side='left')

    def update_value(self, prop):
        var,label = self.output_units[prop]
        value = from_si(prop,self.result['values'][prop],var.get()) if self.result else None
        label.configure(text='N/A' if self.result and value is None else '—' if value is None else f'{value:.{self.precision.get()}g}')

    def explanation(self):
        r=self.result; inputs=', '.join(f'{k} = {v:.6g} SI' for k,v in r['inputs'].items())
        text=f'CALCULATION NOTES\nInputs in SI: {inputs}.\n{r["explanation"]}\nDensity is converted using v = 1/ρ; h = u + Pv.'
        if r['saturation']:
            f,g=r['saturation']['f'],r['saturation']['g']
            text+=f'\nAt this pressure: Tₛₐₜ = {f["T"]-273.15:.4f} °C, hᶠ = {f["h"]/1000:.4f}, hᵍ = {g["h"]/1000:.4f} kJ/kg. For a mixture y = yᶠ + x(yᵍ − yᶠ).'
        return text

    def rows(self):
        return [[NAMES[p],p, self.output_units[p][1].cget('text'),self.output_units[p][0].get()] for p in UNITS]
    def export(self):
        path=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV files','*.csv')])
        if path:
            try:
                with open(path,'w',newline='',encoding='utf-8-sig') as f:
                    writer=csv.writer(f); writer.writerow(['Property','Symbol','Value','Unit']); writer.writerows(self.rows()); writer.writerow(['State',self.result['state']])
            except OSError as exc: messagebox.showerror('Export failed',str(exc))
    def copy(self):
        self.clipboard_clear(); self.clipboard_append('\n'.join('  '.join(row) for row in self.rows()))

    def diagram_page(self):
        self.clear('Thermodynamic Diagrams','Saturation boundaries from CoolProp; the marker shows the latest state.')
        frame=ctk.CTkFrame(self.body); frame.grid(row=2,column=0,sticky='nsew',padx=25)
        def draw(kind):
            for w in frame.winfo_children(): w.destroy()
            try:
                from diagrams import make_figure
                canvas=FigureCanvasTkAgg(make_figure(self.result,kind),master=frame); canvas.draw(); canvas.get_tk_widget().pack(fill='both',expand=True)
            except Exception as exc: ctk.CTkLabel(frame,text=f'Could not draw diagram: {exc}').pack(padx=20,pady=20)
        ctk.CTkSegmentedButton(self.body,values=['T–s','P–v'],command=draw).grid(row=3,column=0,pady=15); draw('T–s')

    def history_page(self):
        self.clear('Calculation History','Select a calculation to reload and calculate it again.')
        def clear_history():
            if messagebox.askyesno('Clear history','Remove all saved calculations?'):
                self.items=[]
                try: history.save(self.items)
                except OSError as exc: messagebox.showerror('History',str(exc))
                self.history_page()
        ctk.CTkButton(self.body,text='Clear history',command=clear_history).grid(row=2,column=0,sticky='w',padx=25,pady=5)
        for n,item in enumerate(reversed(self.items)):
            pairs=item['inputs']; text=item['time']+'   |   '+'  ·  '.join(' '.join(map(str,p)) for p in pairs)
            ctk.CTkButton(self.body,text=text,anchor='w',fg_color='#17283b',command=lambda p=pairs:self.reload(p)).grid(row=n+3,column=0,sticky='ew',padx=25,pady=3)
    def reload(self,pairs):
        self.calculator_page(); self.set_pairs(pairs); self.run()
    def text_page(self,title,text):
        self.clear(title,'SteamLab reference'); ctk.CTkLabel(self.body,text=text,justify='left',anchor='nw',wraplength=750,font=ctk.CTkFont(size=15)).grid(row=2,column=0,sticky='ew',padx=30,pady=15)
    def theory_page(self):
        self.text_page('Theory and Equations','Saturated liquid and saturated vapor define the two boundaries of the vapor dome. In the mixture region, x is the vapor mass fraction. For y = v, u, h or s:\n\ny = yᶠ + x(yᵍ − yᶠ)\nx = (y − yᶠ) / (yᵍ − yᶠ)\n\nEnthalpy is related to internal energy by h = u + Pv. Conventional steam tables list saturation properties at discrete conditions; interpolation estimates values between tabulated entries. SteamLab instead uses the CoolProp water equation of state. Quality is undefined outside saturation.')
    def help_page(self):
        self.text_page('Help and User Guide','Select two distinct properties, enter values and units, then choose Calculate. Use the result unit menus to convert without recalculating. Load Example cycles through five phases. Diagrams show the current state; history can reload past inputs.\n\nSupported pairs: P–T, P–x, T–x, P–h, P–s, P–v, P–u, T–h, T–s, T–v and h–s. Some mathematically valid pairs may still be rejected if the engine cannot find a unique state. P–T at saturation is ambiguous: supply quality or another independent property.\n\nSee docs/user_manual.md for installation and details.')
    def settings_page(self):
        self.clear('Settings','Adjust the display to your preferences.')
        ctk.CTkLabel(self.body,text='Significant figures').grid(row=2,column=0,sticky='w',padx=30)
        ctk.CTkOptionMenu(self.body,values=['3','4','5','6','7','8'],command=lambda v:self.precision.set(int(v))).grid(row=3,column=0,sticky='w',padx=30,pady=10)
        ctk.CTkLabel(self.body,text='Appearance').grid(row=4,column=0,sticky='w',padx=30)
        ctk.CTkOptionMenu(self.body,values=['Dark','Light'],command=ctk.set_appearance_mode).grid(row=5,column=0,sticky='w',padx=30,pady=10)
    def about_page(self):
        self.text_page('About the Project','SteamLab — Thermodynamic Property Calculator\n\nDeveloped for the ENME 505 steam tables property calculator project. Uses CoolProp, CustomTkinter and Matplotlib. CoolProp is a provisional calculation engine; professor approval is unconfirmed.\n\nResults should be checked against an independent steam-table reference before academic submission.')
