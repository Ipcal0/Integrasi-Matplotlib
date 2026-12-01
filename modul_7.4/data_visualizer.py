"""Modul 4: aplikasi lengkap dengan data, real-time, ekspor, anotasi, dan tema."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk


class DataVisualizer:
    def __init__(self, root):
        self.root=root; root.title("Modul 4 - Data Visualizer Lengkap"); root.geometry("1250x800")
        self.main=tk.Frame(root); self.main.pack(fill=tk.BOTH,expand=True,padx=8,pady=8)
        self.controls=tk.Frame(self.main,bg="lightblue",width=260); self.controls.pack(side=tk.LEFT,fill=tk.Y,padx=(0,8)); self.controls.pack_propagate(False)
        self.plot_frame=tk.Frame(self.main); self.plot_frame.pack(side=tk.RIGHT,fill=tk.BOTH,expand=True)
        self._controls_ui()
        self.fig=Figure(figsize=(8,6),dpi=100); self.ax=self.fig.add_subplot(111)
        self.canvas=FigureCanvasTkAgg(self.fig,master=self.plot_frame); self.canvas.get_tk_widget().pack(fill=tk.BOTH,expand=True); NavigationToolbar2Tk(self.canvas,self.plot_frame).update()
        self.status=tk.Label(root,text="Ready",anchor="w",bg="gray",fg="white"); self.status.pack(side=tk.BOTTOM,fill=tk.X)
        self.data=None; self.annotations=[]; self.realtime_data=[]; self.realtime_active=False; self._realtime_job=None; self.plot_data()
        root.protocol("WM_DELETE_WINDOW",self.close)

    def _controls_ui(self):
        tk.Label(self.controls,text="DATA & PLOT",bg="lightblue",font=("Arial",12,"bold")).pack(pady=8)
        tk.Button(self.controls,text="Load Data CSV",command=self.load_data).pack(pady=3)
        tk.Button(self.controls,text="Generate Sample Data",command=self.generate_sample_data).pack(pady=3)
        tk.Button(self.controls,text="Export Data CSV",command=self.export_data).pack(pady=3)
        self.info=tk.Label(self.controls,text="Belum ada data",bg="lightblue",wraplength=230); self.info.pack(pady=4)
        self.plot_type=tk.StringVar(value="line"); self._combo("Jenis plot",self.plot_type,["line","scatter","bar","histogram","box"],self.plot_data)
        self.use_subplot=tk.BooleanVar(value=False); tk.Checkbutton(self.controls,text="Multiple subplot",variable=self.use_subplot,command=self.plot_data,bg="lightblue").pack(pady=3)
        tk.Label(self.controls,text="TEMA",bg="lightblue",font=("Arial",12,"bold")).pack(pady=(8,2))
        self.plot_style=tk.StringVar(value="default"); self._combo("Plot style",self.plot_style,["default","ggplot","seaborn-v0_8","classic","dark_background"],self.apply_style)
        self.color_scheme=tk.StringVar(value="default"); self._combo("Color scheme",self.color_scheme,["default","viridis","plasma","inferno","cool","warm"],self.plot_data)
        self.show_grid=tk.BooleanVar(value=True); tk.Checkbutton(self.controls,text="Show grid",variable=self.show_grid,command=self.plot_data,bg="lightblue").pack(pady=3)
        tk.Label(self.controls,text="EXPORT PLOT",bg="lightblue",font=("Arial",12,"bold")).pack(pady=(8,2))
        self.export_format=tk.StringVar(value="png"); self._combo("Format",self.export_format,["png","jpg","pdf","svg","eps"])
        self.dpi=tk.IntVar(value=300); tk.Label(self.controls,text="Resolusi (DPI)",bg="lightblue").pack(); tk.Scale(self.controls,from_=100,to=600,resolution=50,orient=tk.HORIZONTAL,variable=self.dpi,bg="lightblue").pack(fill=tk.X)
        tk.Button(self.controls,text="Save Plot",command=self.save_plot).pack(pady=3)
        self.interactive=tk.BooleanVar(value=False); tk.Checkbutton(self.controls,text="Mode interaktif (klik untuk anotasi)",variable=self.interactive,command=self.toggle_interactive,bg="lightblue",wraplength=230).pack(pady=(8,2))
        tk.Button(self.controls,text="Clear Annotations",command=self.clear_annotations).pack(pady=3)
        tk.Label(self.controls,text="REAL-TIME DEMO",bg="lightblue",font=("Arial",12,"bold")).pack(pady=(8,2))
        self.realtime_btn=tk.Button(self.controls,text="Start Real-time",command=self.toggle_realtime,bg="red",fg="white"); self.realtime_btn.pack(pady=3)
        self.speed=tk.IntVar(value=500); tk.Label(self.controls,text="Update speed (ms)",bg="lightblue").pack(); tk.Scale(self.controls,from_=100,to=2000,resolution=100,orient=tk.HORIZONTAL,variable=self.speed,bg="lightblue").pack(fill=tk.X)

    def _combo(self,label,var,values,callback=None):
        tk.Label(self.controls,text=label,bg="lightblue").pack(pady=(3,0)); cb=ttk.Combobox(self.controls,textvariable=var,values=values,state="readonly",width=22); cb.pack(pady=2)
        if callback: cb.bind("<<ComboboxSelected>>",callback)

    def load_data(self):
        path=filedialog.askopenfilename(filetypes=[("CSV files","*.csv"),("All files","*.*")])
        if not path:return
        try:
            self.status.config(text="Loading data..."); self.data=pd.read_csv(path)
            for col in self.data.columns:
                if any(s in col.lower() for s in ("date","tanggal","time","waktu")):
                    dt=pd.to_datetime(self.data[col],errors="coerce")
                    if dt.notna().any():self.data[col]=dt
            self.info.config(text=f"{len(self.data)} baris, {len(self.data.columns)} kolom\n{path.split('/')[-1]}"); self.plot_data(); self.status.config(text=f"Data loaded: {len(self.data)} rows")
        except Exception as exc:messagebox.showerror("Error",f"Gagal membaca CSV:\n{exc}"); self.status.config(text="Gagal memuat data")

    def generate_sample_data(self):
        dates=pd.date_range("2023-01-01",periods=365); t=np.arange(len(dates)); rng=np.random.default_rng()
        sales=np.linspace(100,200,len(t))+30*np.sin(2*np.pi*t/365)+rng.normal(0,15,len(t))
        self.data=pd.DataFrame({"Date":dates,"Sales":sales,"Temperature":25+10*np.sin(2*np.pi*t/365)+rng.normal(0,5,len(t)),"Category_A":sales*.6+rng.normal(0,10,len(t)),"Category_B":sales*.4+rng.normal(0,8,len(t))})
        self.info.config(text="Sample data\n365 baris, 5 kolom"); self.plot_data()

    def get_colors(self,n):
        scheme=self.color_scheme.get()
        if scheme=="default":return ["tab:blue","tab:red","tab:green","orange","purple","brown"]
        return [plt.get_cmap(scheme)(i/max(1,n-1)) for i in range(n)]

    def plot_data(self,_=None):
        start=time.perf_counter(); self.status.config(text="Plotting data..."); self.fig.clear()
        if self.data is None:
            self.ax=self.fig.add_subplot(111); self.ax.text(.5,.5,"Muat CSV atau buat sample data",ha="center",va="center",transform=self.ax.transAxes)
        else:
            numeric=self.data.select_dtypes(include=[np.number]).columns.tolist(); dates=self.data.select_dtypes(include=["datetime","datetimetz"]).columns.tolist()
            if self.use_subplot.get() and len(numeric)>1:
                count=min(6,len(numeric)); rows=1 if count<=2 else 2; cols=min(3,count)
                for i,col in enumerate(numeric[:count]):
                    ax=self.fig.add_subplot(rows,cols,i+1); ax.plot(self.data[col].to_numpy(),color=self.get_colors(count)[i]); ax.set_title(col); ax.grid(self.show_grid.get(),alpha=.3)
            else:
                self.ax=self.fig.add_subplot(111); ax=self.ax; kind=self.plot_type.get(); colors=self.get_colors(max(len(numeric),1))
                if kind=="line" and numeric:
                    x=self.data[dates[0]] if dates else np.arange(len(self.data))
                    for i,col in enumerate(numeric[:6]):ax.plot(x,self.data[col],label=col,color=colors[i],lw=1.6)
                    if len(numeric)>1:ax.legend()
                    if dates:ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m")); self.fig.autofmt_xdate()
                    ax.set(title="Time Series" if dates else "Line Plot",xlabel=dates[0] if dates else "Index",ylabel="Nilai")
                elif kind=="scatter" and len(numeric)>1:ax.scatter(self.data[numeric[0]],self.data[numeric[1]],alpha=.65,c=colors[0]); ax.set(xlabel=numeric[0],ylabel=numeric[1],title="Scatter Plot")
                elif kind=="bar" and numeric:self.data[numeric[:5]].head(20).plot(kind="bar",ax=ax); ax.set(title="Bar Plot",xlabel="Baris")
                elif kind=="histogram" and numeric:self.data[numeric[0]].dropna().plot(kind="hist",bins=20,ax=ax,color=colors[0]); ax.set(title=f"Histogram: {numeric[0]}")
                elif kind=="box" and numeric:self.data[numeric[:8]].plot(kind="box",ax=ax); ax.set(title="Box Plot")
                else:ax.text(.5,.5,"Tidak ada kolom numerik yang sesuai",ha="center",va="center",transform=ax.transAxes)
                ax.grid(self.show_grid.get(),alpha=.3)
        self.fig.tight_layout(); self.canvas.draw_idle(); self.status.config(text=f"Plot ready | Render: {(time.perf_counter()-start)*1000:.1f} ms")

    def apply_style(self,_=None):
        try:plt.style.use(self.plot_style.get()); self.plot_data()
        except OSError as exc:messagebox.showerror("Error",f"Style tidak tersedia: {exc}")

    def save_plot(self):
        ext=self.export_format.get(); path=filedialog.asksaveasfilename(defaultextension=f".{ext}",filetypes=[(f"{ext.upper()} files",f"*.{ext}")])
        if path:
            try:self.fig.savefig(path,dpi=self.dpi.get(),bbox_inches="tight",facecolor="white"); self.status.config(text=f"Plot saved: {path}")
            except Exception as exc:messagebox.showerror("Error",f"Gagal menyimpan plot:\n{exc}")

    def export_data(self):
        if self.data is None:messagebox.showwarning("Peringatan","Tidak ada data untuk diekspor!"); return
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV files","*.csv")])
        if path:
            try:self.data.to_csv(path,index=False); self.status.config(text=f"Data exported: {path}")
            except Exception as exc:messagebox.showerror("Error",f"Gagal mengekspor data:\n{exc}")

    def toggle_interactive(self):
        if self.interactive.get():self.click_cid=self.canvas.mpl_connect("button_press_event",self.on_plot_click)
        elif hasattr(self,"click_cid"):self.canvas.mpl_disconnect(self.click_cid)

    def on_plot_click(self,event):
        if self.interactive.get() and event.inaxes is self.ax and event.xdata is not None and event.ydata is not None:
            ann=self.ax.annotate(f"({event.xdata:.2f}, {event.ydata:.2f})",(event.xdata,event.ydata),xytext=(10,10),textcoords="offset points",bbox=dict(boxstyle="round",fc="yellow",alpha=.7),arrowprops=dict(arrowstyle="->")); self.annotations.append(ann); self.canvas.draw_idle()

    def clear_annotations(self):
        for ann in self.annotations:
            try:ann.remove()
            except (ValueError,NotImplementedError):pass
        self.annotations.clear(); self.canvas.draw_idle()

    def toggle_realtime(self):
        self.realtime_active=not self.realtime_active
        self.realtime_btn.config(text="Stop Real-time" if self.realtime_active else "Start Real-time",bg="green" if self.realtime_active else "red")
        if self.realtime_active:self.realtime_data=[]; self._realtime_tick()
        elif self._realtime_job is not None:self.root.after_cancel(self._realtime_job); self._realtime_job=None

    def _realtime_tick(self):
        if not self.realtime_active:return
        t=self.realtime_data[-1][0]+1 if self.realtime_data else 0
        self.realtime_data.append((t,50+20*np.sin(t*.1)+np.random.normal(0,5),30+15*np.cos(t*.15)+np.random.normal(0,3),40+10*np.sin(t*.08)+np.random.normal(0,4)))
        self.realtime_data=self.realtime_data[-50:]; self.fig.clear(); self.ax=self.fig.add_subplot(111); arr=np.asarray(self.realtime_data)
        for i,(col,label) in enumerate(zip(["tab:blue","tab:red","tab:green"],["Sensor 1","Sensor 2","Sensor 3"])):self.ax.plot(arr[:,0],arr[:,i+1],color=col,label=label)
        self.ax.set(title="Real-time Sensor Data",xlabel="Time",ylabel="Value"); self.ax.legend(); self.ax.grid(self.show_grid.get(),alpha=.3); self.canvas.draw_idle()
        self._realtime_job=self.root.after(self.speed.get(),self._realtime_tick)

    def close(self):
        self.realtime_active=False
        if self._realtime_job is not None:self.root.after_cancel(self._realtime_job)
        self.root.destroy()


if __name__=="__main__":
    window=tk.Tk(); DataVisualizer(window); window.mainloop()
