import tkinter as tk
from tkinter import ttk
from datetime import datetime
import requests
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt


class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather App")
        self.root.geometry("900x700")
        self.root.configure(bg="#f4f6f9")

        # Notebook (tabs)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Tabs
        self.current_tab = tk.Frame(self.notebook, bg="#f4f6f9")
        self.forecast_tab = tk.Frame(self.notebook, bg="#f4f6f9")
        self.notebook.add(self.current_tab, text="🌤 Current Weather")
        self.notebook.add(self.forecast_tab, text="📅 7-Day Forecast")

        # City entry
        entry_frame = tk.Frame(self.current_tab, bg="#f4f6f9")
        entry_frame.pack(pady=10)
        tk.Label(entry_frame, text="Enter City:", font=("Helvetica", 12), bg="#f4f6f9").pack(side=tk.LEFT)
        self.city_entry = tk.Entry(entry_frame, font=("Helvetica", 12))
        self.city_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(entry_frame, text="Get Weather", font=("Helvetica", 12, "bold"),
                  bg="#0078d7", fg="white", command=self.get_weather).pack(side=tk.LEFT)

        # Current Weather frame
        self.weather_frame = tk.Frame(self.current_tab, bg="white", bd=2, relief=tk.RIDGE)
        self.weather_frame.pack(pady=20, padx=20, fill="x")

        # Forecast Weather frame
        self.forecast_frame = tk.Frame(self.forecast_tab, bg="white", bd=2, relief=tk.RIDGE)
        self.forecast_frame.pack(pady=20, padx=20, fill="both", expand=True)

        # ❌ Close Button
        close_btn = tk.Button(root, text="Close", font=("Helvetica", 12, "bold"),
                              bg="#d9534f", fg="white", command=root.destroy)
        close_btn.pack(side=tk.BOTTOM, pady=10)

    def get_weather(self):
        city = self.city_entry.get()
        if not city:
            return

        url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
        response = requests.get(url).json()
        if "results" not in response:
            return

        lat = response['results'][0]['latitude']
        lon = response['results'][0]['longitude']

        weather_url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&current_weather=true&"
            f"hourly=temperature_2m,weather_code&daily=temperature_2m_max,temperature_2m_min,weather_code"
        )
        weather_data = requests.get(weather_url).json()

        self.display_current_weather(weather_data)
        self.display_forecast(weather_data)

    def get_weather_icon(self, code):
        mapping = {0: "☀️", 1: "🌤", 2: "⛅", 3: "☁️", 45: "🌫", 48: "🌫", 51: "🌦",
                   61: "🌧", 71: "🌨", 80: "🌧", 95: "⛈"}
        return mapping.get(code, "❓")

    def display_current_weather(self, data):
        for widget in self.weather_frame.winfo_children():
            widget.destroy()

        current = data['current_weather']
        tk.Label(self.weather_frame, text=f"Temperature: {current['temperature']}°C",
                 font=("Helvetica", 14), bg="white").pack(pady=5)
        tk.Label(self.weather_frame, text=f"Condition: {self.get_weather_icon(current['weathercode'])}",
                 font=("Helvetica", 30), bg="white").pack(pady=5)

        # Line chart of next 12 hours
        self.display_hourly_chart(data, self.weather_frame, "#000000", "white")
        # Scrollable hourly timeline
        self.display_hourly_timeline(data, self.weather_frame, "#000000", "white")

    def display_forecast(self, data):
        for widget in self.forecast_frame.winfo_children():
            widget.destroy()

        days = data['daily']['time']
        max_temps = data['daily']['temperature_2m_max']
        min_temps = data['daily']['temperature_2m_min']
        codes = data['daily']['weather_code']

        for i in range(len(days)):
            date = datetime.strptime(days[i], "%Y-%m-%d").strftime("%a %d %b")
            card = tk.Frame(self.forecast_frame, bg="white", bd=1, relief=tk.SOLID)
            card.pack(fill=tk.X, pady=5, padx=5)

            tk.Label(card, text=date, font=("Helvetica", 12, "bold"), bg="white").pack(side=tk.LEFT, padx=10)
            tk.Label(card, text=self.get_weather_icon(codes[i]), font=("Helvetica", 20), bg="white").pack(side=tk.LEFT, padx=10)
            tk.Label(card, text=f"{min_temps[i]}°C / {max_temps[i]}°C", font=("Helvetica", 12), bg="white").pack(side=tk.RIGHT, padx=10)

    def display_hourly_chart(self, data, parent_frame, text_color, bg_color):
        hours = data['hourly']['time'][:12]
        temps = data['hourly']['temperature_2m'][:12]
        hour_labels = [datetime.strptime(h, "%Y-%m-%dT%H:%M").strftime("%I %p") for h in hours]

        fig, ax = plt.subplots(figsize=(6, 2), dpi=100)
        ax.plot(hour_labels, temps, marker="o", color="#0078d7", linewidth=2)
        ax.set_title("Next 12 Hours", color=text_color, fontsize=10)
        ax.set_ylabel("°C", color=text_color)
        ax.tick_params(axis='x', labelrotation=45, colors=text_color)
        ax.tick_params(axis='y', colors=text_color)
        fig.patch.set_facecolor(bg_color)
        ax.set_facecolor(bg_color)

        canvas = FigureCanvasTkAgg(fig, master=parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=10)

    def display_hourly_timeline(self, data, parent_frame, text_color, bg_color):
        timeline_canvas = tk.Canvas(parent_frame, bg=bg_color, height=120, highlightthickness=0)
        timeline_canvas.pack(fill=tk.X, pady=10)

        scrollbar = tk.Scrollbar(parent_frame, orient="horizontal", command=timeline_canvas.xview)
        scrollbar.pack(fill=tk.X)
        timeline_canvas.configure(xscrollcommand=scrollbar.set)

        timeline_frame = tk.Frame(timeline_canvas, bg=bg_color)
        timeline_canvas.create_window((0, 0), window=timeline_frame, anchor="nw")

        for i in range(12):
            time_str = datetime.strptime(data['hourly']['time'][i], "%Y-%m-%dT%H:%M").strftime("%I %p")
            temp = data['hourly']['temperature_2m'][i]
            code = data['hourly']['weather_code'][i]
            icon = self.get_weather_icon(code)

            card = tk.Frame(timeline_frame, bg=bg_color, relief=tk.RIDGE, bd=1)
            card.pack(side=tk.LEFT, padx=5, pady=5)

            tk.Label(card, text=time_str, font=("Helvetica", 10, "bold"), fg=text_color, bg=bg_color).pack()
            tk.Label(card, text=icon, font=("Arial", 20), fg=text_color, bg=bg_color).pack()
            tk.Label(card, text=f"{temp}°C", font=("Helvetica", 10), fg=text_color, bg=bg_color).pack()

        timeline_frame.update_idletasks()
        timeline_canvas.config(scrollregion=timeline_canvas.bbox("all"))


if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()
