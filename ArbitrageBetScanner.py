#!/usr/bin/env python3
"""
Arbitrage Scanner -   math for 2-way AND 3-way markets
"""

import tkinter as tk
from tkinter import messagebox
import requests
from datetime import datetime
import threading
import traceback


class ArbitrageBetScanner:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Arbitrage Scanner")
        self.root.geometry("820x630")
        self.root.configure(bg="white")

        self.api_key_default = "a3926e48f6c048b1f7b66cb45d6e4a9e"
        self.base_url = "https://api.the-odds-api.com/v4"

        self.closed = False
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.available_keys = set()

        # tennis / soccer / nba / ncaaf
        self.category_var = tk.StringVar(value="soccer")

        self.create_interface()

 
    # UI helpers
   
    def on_close(self):
        self.closed = True
        try:
            self.root.destroy()
        except Exception:
            pass

    def ui(self, fn):
        if self.closed:
            return
        try:
            self.root.after(0, fn)
        except Exception:
            pass

    def write(self, text: str):
        if self.closed:
            return
        self.output.insert(tk.END, text)
        self.output.see(tk.END)

    def set_status(self, text: str):
        if self.closed:
            return
        self.status.config(text=text)

    def clear_output(self):
        self.output.delete(1.0, tk.END)
        self.set_status("Ready")
        self.write("Output cleared.\n")

    def update_profit_display(self, _=None):
        self.profit_display.config(text=f"{self.profit_var.get():.1f}%")

   
    # UI
   
    def create_interface(self):
        main = tk.Frame(self.root, bg="white", padx=20, pady=20)
        main.pack(fill=tk.BOTH, expand=True)

        tk.Label(main, text="⚡ Arbitrage Scanner", font=("Arial", 16, "bold"), bg="white").pack(pady=(0, 6))
        tk.Label(
            main,
            text="Correct arbitrage for 2-way and 3-way (draw) H2H markets.",
            font=("Arial", 9),
            bg="white",
            fg="gray",
        ).pack(pady=(0, 14))

        # API key
        api_box = tk.Frame(main, bg="#f5f5f5", relief=tk.RIDGE, bd=1, padx=10, pady=10)
        api_box.pack(fill=tk.X, pady=(0, 10))

        tk.Label(api_box, text="API Key:", bg="#f5f5f5", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(0, 8))
        self.api_entry = tk.Entry(api_box, width=55, font=("Courier", 9))
        self.api_entry.insert(0, self.api_key_default)
        self.api_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Button(api_box, text="Test API", command=self.test_api, bg="#e0e0e0", font=("Arial", 9), padx=10, pady=4).pack(
            side=tk.RIGHT, padx=(10, 0)
        )

        # Sport
        sport_box = tk.Frame(main, bg="#f5f5f5", relief=tk.RIDGE, bd=1, padx=10, pady=10)
        sport_box.pack(fill=tk.X, pady=(0, 10))

        tk.Label(sport_box, text="Sport:", bg="#f5f5f5", font=("Arial", 9, "bold")).pack(anchor=tk.W, pady=(0, 6))

        row = tk.Frame(sport_box, bg="#f5f5f5")
        row.pack(fill=tk.X)

        tk.Radiobutton(row, text="🎾 Tennis", variable=self.category_var, value="tennis", bg="#f5f5f5").pack(side=tk.LEFT, padx=(0, 16))
        tk.Radiobutton(row, text="⚽ Soccer", variable=self.category_var, value="soccer", bg="#f5f5f5").pack(side=tk.LEFT, padx=(0, 16))
        tk.Radiobutton(row, text="🏀 NBA", variable=self.category_var, value="nba", bg="#f5f5f5").pack(side=tk.LEFT, padx=(0, 16))
        tk.Radiobutton(row, text="🏈 College Football (NCAAF)", variable=self.category_var, value="ncaaf", bg="#f5f5f5").pack(side=tk.LEFT, padx=(0, 16))

        # Profit
        profit_box = tk.Frame(main, bg="#f5f5f5", relief=tk.RIDGE, bd=1, padx=10, pady=10)
        profit_box.pack(fill=tk.X, pady=(0, 10))

        tk.Label(profit_box, text="Min Profit:", bg="#f5f5f5", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(0, 8))
        self.profit_var = tk.DoubleVar(value=1.0)

        tk.Scale(
            profit_box,
            from_=0.1,
            to=5.0,
            resolution=0.1,
            orient=tk.HORIZONTAL,
            variable=self.profit_var,
            bg="#f5f5f5",
            length=260,
            command=self.update_profit_display,
        ).pack(side=tk.LEFT, padx=5)

        self.profit_display = tk.Label(profit_box, text="1.0%", font=("Arial", 10, "bold"), bg="#f5f5f5", fg="green")
        self.profit_display.pack(side=tk.LEFT, padx=(10, 0))

        # Buttons/status
        btn_box = tk.Frame(main, bg="white")
        btn_box.pack(fill=tk.X, pady=10)

        self.scan_button = tk.Button(
            btn_box,
            text="🔍 SCAN",
            command=self.run_scan,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=25,
            pady=8,
            relief=tk.RAISED,
            bd=2,
        )
        self.scan_button.pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(btn_box, text="Clear", command=self.clear_output, bg="#e0e0e0", font=("Arial", 9), padx=15, pady=6).pack(side=tk.LEFT)

        self.status = tk.Label(btn_box, text="Ready", bg="white", font=("Arial", 8))
        self.status.pack(side=tk.RIGHT)

        # Output
        out_box = tk.Frame(main, bg="white")
        out_box.pack(fill=tk.BOTH, expand=True)

        tk.Label(out_box, text="Results:", bg="white", font=("Arial", 9, "bold")).pack(anchor=tk.W, pady=(0, 5))

        text_frame = tk.Frame(out_box, bg="white")
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.output = tk.Text(text_frame, wrap=tk.WORD, font=("Courier", 9), bg="#fafafa")
        self.output.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        sb = tk.Scrollbar(text_frame, command=self.output.yview)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.output.configure(yscrollcommand=sb.set)

        self.write("Ready. Pick a sport and click SCAN.\n\n")

   
    # Sports list + key mapping
  
    def fetch_sports_keys(self, api_key: str):
        url = f"{self.base_url}/sports"
        r = requests.get(url, params={"apiKey": api_key}, timeout=20)
        if r.status_code != 200:
            raise Exception(f"Failed to load sports list: {r.status_code} {r.reason} | {r.text[:200]}")
        data = r.json()
        return {s.get("key") for s in data if s.get("key")}

    def pick_key_for_category(self, category: str):
        keys = self.available_keys

        if category == "nba":
            return "basketball_nba" if "basketball_nba" in keys else None

        if category == "ncaaf":
            return "americanfootball_ncaaf" if "americanfootball_ncaaf" in keys else None

        if category == "soccer":
            preferred = ["soccer_epl", "soccer_italy_serie_a", "soccer_spain_la_liga"]
            for k in preferred:
                if k in keys:
                    return k
            for k in sorted(keys):
                if k.startswith("soccer_"):
                    return k
            return None

        if category == "tennis":
            preferred = ["tennis_atp", "tennis_wta", "tennis_wta_qatar_open"]
            for k in preferred:
                if k in keys:
                    return k
            for k in sorted(keys):
                if "tennis" in k:
                    return k
            return None

        return None

    def test_api(self):
        api_key = self.api_entry.get().strip()
        if not api_key:
            messagebox.showwarning("Error", "Enter API key first.")
            return

        self.output.delete(1.0, tk.END)
        self.write("Testing API and loading available sports...\n")
        self.set_status("Testing API...")

        def worker():
            try:
                self.available_keys = self.fetch_sports_keys(api_key)

                def done():
                    self.write(f"✅ API OK. Sports on your plan: {len(self.available_keys)}\n")
                    for cat in ["tennis", "soccer", "nba", "ncaaf"]:
                        k = self.pick_key_for_category(cat)
                        self.write(f"  {cat.upper():6} -> {k if k else '(not available)'}\n")
                    self.write("\n")
                    self.set_status("Ready")

                self.ui(done)

            except Exception as ex:
                msg = str(ex).strip() or repr(ex) or "Unknown error"
                tb = traceback.format_exc()
                self.ui(lambda m=msg, t=tb: self.write(f"\n❌ TEST FAILED: {m}\n\n{t}\n"))
                self.ui(lambda: self.set_status("Test failed"))

        threading.Thread(target=worker, daemon=True).start()

   
    # Scan orchestration
    
    def run_scan(self):
        api_key = self.api_entry.get().strip()
        category = self.category_var.get()
        min_profit = float(self.profit_var.get())

        if not api_key:
            messagebox.showwarning("Error", "Enter API key")
            return

        self.scan_button.config(state="disabled", text="⏳ Scanning...")
        self.set_status("Working...")
        self.output.delete(1.0, tk.END)
        self.write(f"Starting scan for {category.upper()}...\n")

        def worker():
            try:
                self.available_keys = self.fetch_sports_keys(api_key)
                sport_key = self.pick_key_for_category(category)
                if not sport_key:
                    raise Exception(f"{category.upper()} not available on your API plan (no matching key).")

                self.ui(lambda k=sport_key: self.write(f"Using sport key: {k}\n\n"))

                opps, match_count = self.scan_for_arbitrage(api_key, sport_key, min_profit)
                self.ui(lambda r=opps, mc=match_count, sk=sport_key: self.show_results(r, mc, sk))

            except Exception as ex:
                msg = str(ex).strip() or repr(ex) or "Unknown error"
                tb = traceback.format_exc()
                self.ui(lambda m=msg, t=tb: self.write(f"\n❌ ERROR: {m}\n\n{t}\n"))
                self.ui(lambda m=msg: messagebox.showerror("Error", m))

            finally:
                self.ui(lambda: self.scan_button.config(state="normal", text="🔍 SCAN"))
                self.ui(lambda: self.set_status("Ready"))

        threading.Thread(target=worker, daemon=True).start()

    
    # Correct arbitrage across N outcomes
    
    def scan_for_arbitrage(self, api_key: str, sport_key: str, min_profit: float):
        self.ui(lambda: self.set_status("Fetching odds..."))
        self.ui(lambda: self.write("Calling Odds API...\n"))

        url = f"{self.base_url}/sports/{sport_key}/odds/"
        params = {"apiKey": api_key, "regions": "us,uk,eu", "markets": "h2h", "oddsFormat": "decimal"}
        response = requests.get(url, params=params, timeout=25)

        if response.status_code == 401:
            raise Exception("Invalid API key")
        if response.status_code == 429:
            raise Exception("API quota exceeded (rate limit)")
        if response.status_code != 200:
            raise Exception(f"API error: {response.status_code} {response.reason}")

        matches = response.json()
        remaining = response.headers.get("x-requests-remaining", "?")
        self.ui(lambda: self.set_status(f"Analyzing {len(matches)} matches... ({remaining} calls left)"))

        bankroll = 1000.0
        opportunities = []

        for match in matches:
            try:
                name = f"{match['home_team']} vs {match['away_team']}"
                time = match.get("commence_time", "TBD")
                bookies = match.get("bookmakers", [])
                if len(bookies) < 2:
                    continue

                best = {}  # outcome -> (book, odds)
                for bookie in bookies:
                    for market in bookie.get("markets", []):
                        if market.get("key") != "h2h":
                            continue
                        for outcome in market.get("outcomes", []):
                            out_name = outcome["name"]
                            odds = float(outcome["price"])
                            if out_name not in best or odds > best[out_name][1]:
                                best[out_name] = (bookie["title"], odds)

                if len(best) < 2:
                    continue

                inv_sum = sum(1.0 / best[o][1] for o in best.keys())
                if inv_sum >= 1.0:
                    continue

                profit_pct = ((1.0 / inv_sum) - 1.0) * 100.0
                if profit_pct < min_profit:
                    continue

                stakes = {}
                returns = {}
                for out_name, (bk, odds) in best.items():
                    stake = bankroll * (1.0 / odds) / inv_sum
                    stakes[out_name] = (bk, odds, stake)
                    returns[out_name] = stake * odds

                guaranteed_return = min(returns.values())
                guaranteed_profit = guaranteed_return - bankroll

                opportunities.append(
                    {
                        "match": name,
                        "time": time,
                        "profit_pct": profit_pct,
                        "guaranteed_profit": guaranteed_profit,
                        "outcomes": stakes,
                        "returns": returns,
                    }
                )
            except Exception:
                continue

        opportunities.sort(key=lambda x: x["profit_pct"], reverse=True)
        return opportunities, len(matches)

    
    # Results
    
    def show_results(self, opps, match_count: int, sport_key: str):
        self.output.delete(1.0, tk.END)

        self.write("=" * 70 + "\n")
        self.write(f"SCAN RESULTS - {sport_key}\n")
        self.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")
        self.write("=" * 70 + "\n\n")

        if match_count == 0:
            self.write("ℹ️ 0 matches returned right now.\n")
            self.write("That usually means there are no upcoming games available.\n\n")
            self.set_status("No games")
            return

        if not opps:
            self.write("❌ No arbitrage found.\n")
            self.write(f"Matches checked: {match_count}\n\n")
            self.write("Try lowering Min Profit or scanning again later.\n")
            self.set_status("No opportunities")
            return

        self.write(f"✅ FOUND {len(opps)} OPPORTUNITY(IES)\n")
        self.write(f"Matches checked: {match_count}\n\n")

        for i, o in enumerate(opps, 1):
            self.write("=" * 70 + "\n")
            self.write(f"#{i} - {o['match']}\n")
            self.write(f"Profit: {o['profit_pct']:.2f}% | Guaranteed: ${o['guaranteed_profit']:.2f}\n\n")

            for out_name, (bk, odds, stake) in o["outcomes"].items():
                ret = o["returns"][out_name]
                self.write(f"BET: {out_name}\n")
                self.write(f"  {bk} @ {odds:.2f}\n")
                self.write(f"  Stake: ${stake:.2f} → ${ret:.2f}\n\n")

            self.write("⚠️ Act fast — odds change quickly.\n\n")

        self.set_status(f"Found {len(opps)} opportunities!")


if __name__ == "__main__":
    root = tk.Tk()
    app = ArbitrageBetScanner(root)
    root.mainloop()
