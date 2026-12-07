"""Tkinter arayüzü; gelir_gider.py içindeki iş kurallarını kullanır."""

import tkinter as tk
from collections import defaultdict
from datetime import datetime
from tkinter import messagebox, ttk

import gelir_gider as core


NAVY = "#172554"
BG = "#f3f5f9"
WHITE = "#ffffff"
TEXT = "#172033"
MUTED = "#6b7280"
GREEN = "#15803d"
RED = "#dc2626"


def money(value):
    return f"{value:,.2f} TL".replace(",", "X").replace(".", ",").replace("X", ".")


class MarketApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BeyPa Yönetim Sistemi")
        self.geometry("1180x780")
        self.minsize(900, 620)
        self.configure(bg=BG)
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TEntry", padding=10, fieldbackground=WHITE)
        self.style.configure("TCombobox", padding=9)
        self.records, self.errors = core.verileri_oku(core.DOSYA_ADI)
        if self.records is None:
            self.records, self.errors = [], []
        self._build_shell()
        self.show_page("Finansal Rapor")

    def _build_shell(self):
        sidebar = tk.Frame(self, bg=NAVY, width=240)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="▦  BEYPA", bg=NAVY, fg=WHITE,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=24, pady=(30, 3))
        tk.Label(sidebar, text="YÖNETİM SİSTEMİ", bg=NAVY, fg="#aab7d4",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=27, pady=(0, 36))
        self.nav_buttons = {}
        for icon, name in [("⌂", "Ana Sayfa"), ("▤", "Finansal Rapor"),
                           ("＋", "İşlem Ekle"), ("≡", "İşlemler")]:
            button = tk.Button(sidebar, text=f"{icon}   {name}", anchor="w", relief="flat",
                               bd=0, font=("Segoe UI", 11), padx=18, pady=13,
                               bg=NAVY, fg="#dbe4f5", activebackground="#263969",
                               activeforeground=WHITE, command=lambda n=name: self.show_page(n))
            button.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[name] = button

        main = tk.Frame(self, bg=BG)
        main.pack(side="left", fill="both", expand=True)
        header = tk.Frame(main, bg=WHITE, height=68)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="BeyPa Yönetim Sistemi", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(side="left", padx=28)
        tk.Label(header, text="●  Yönetici", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(side="right", padx=28)
        self.body = tk.Frame(main, bg=BG)
        self.body.pack(fill="both", expand=True)

    def _scroll_area(self, parent):
        canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg=BG)
        content.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=content, anchor="nw", width=parent.winfo_width())
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure("all", width=e.width))
        return content

    def _card(self, parent, title, value=None, color=TEXT, subtitle=None):
        card = tk.Frame(parent, bg=WHITE, highlightbackground="#e5e9f0", highlightthickness=1)
        tk.Label(card, text=title.upper(), bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18, pady=(16, 7))
        if value is not None:
            tk.Label(card, text=value, bg=WHITE, fg=color,
                     font=("Segoe UI", 21, "bold")).pack(anchor="w", padx=18)
        if subtitle:
            tk.Label(card, text=subtitle, bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(5, 16))
        return card

    def show_page(self, name):
        for nav, button in self.nav_buttons.items():
            button.configure(bg="#263969" if nav == name else NAVY,
                             fg=WHITE if nav == name else "#dbe4f5")
        for child in self.body.winfo_children():
            child.destroy()
        content = self._scroll_area(self.body)
        if name == "İşlem Ekle":
            self._add_form(content)
        elif name == "İşlemler":
            self._list_records(content)
        else:
            self._report(content, home=(name == "Ana Sayfa"))

    def _report(self, parent, home=False):
        title = "Ana Sayfa" if home else "Finansal Rapor"
        tk.Label(parent, text=title, bg=BG, fg=TEXT, font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=28, pady=(26, 3))
        tk.Label(parent, text="BeyPa'nın gelir ve gider durumuna genel bakış", bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w", padx=30, pady=(0, 20))
        totals, categories = core.analiz_et(self.records)
        net = totals["gelir"] - totals["gider"]
        valid = self._card(parent, "Geçerli kayıt", str(len(self.records)), NAVY,
                           f"{len(self.errors)} hatalı kayıt atlandı")
        valid.pack(fill="x", padx=28, pady=(0, 12))
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", padx=22)
        for label, value, color in [("Toplam Gelir", totals["gelir"], GREEN),
                                    ("Toplam Gider", totals["gider"], RED),
                                    ("Net Durum", net, GREEN if net >= 0 else RED)]:
            card = self._card(row, label, money(value), color,
                              "Kâr" if label == "Net Durum" and net >= 0 else
                              "Zarar" if label == "Net Durum" else None)
            card.pack(side="left", fill="both", expand=True, padx=6, pady=(0, 12))

        monthly = defaultdict(float)
        for when, kind, _category, amount in self.records:
            if kind == "gelir":
                monthly[(when.year, when.month)] += amount
        top_month = max(monthly, key=monthly.get) if monthly else None
        month_names = ("", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
                       "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")
        month_value = f"{month_names[top_month[1]]} {top_month[0]}" if top_month else "—"
        month_amount = money(monthly[top_month]) if top_month else "Satış kaydı yok"
        month = self._card(parent, "En çok satış yapılan ay", month_value, NAVY, month_amount)
        month.pack(fill="x", padx=28, pady=(0, 12))

        highest = core.en_yuksek_gider(categories, totals["gider"])
        if highest:
            category, amount, share = highest
            expense = self._card(parent, "En yüksek gider kategorisi", category, RED,
                                 f"{money(amount)} · giderlerin %{share:.1f}’i")
            expense.pack(fill="x", padx=28, pady=(0, 12))

        card = self._card(parent, "Kategori bazlı dağılım")
        card.pack(fill="x", padx=28, pady=(0, 12))
        for (kind, category), amount in sorted(categories.items()):
            color = GREEN if kind == "gelir" else RED
            line = tk.Frame(card, bg=WHITE)
            line.pack(fill="x", padx=18, pady=5)
            tk.Label(line, text=f"{kind.title()}  ·  {category}", bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 10)).pack(side="left")
            tk.Label(line, text=money(amount), bg=WHITE, fg=color,
                     font=("Segoe UI", 10, "bold")).pack(side="right")
        tk.Frame(card, bg=WHITE, height=12).pack()

        if self.errors:
            error_card = self._card(parent, "Atlanan hatalı satırlar")
            error_card.pack(fill="x", padx=28, pady=(0, 24))
            for error in self.errors:
                tk.Label(error_card, text=f"•  {error}", bg=WHITE, fg=RED,
                         font=("Segoe UI", 9), anchor="w", justify="left",
                         wraplength=850).pack(fill="x", padx=18, pady=4)
            tk.Frame(error_card, bg=WHITE, height=10).pack()

    def _add_form(self, parent):
        tk.Label(parent, text="İşlem Ekle", bg=BG, fg=TEXT,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=28, pady=(26, 18))
        form = tk.Frame(parent, bg=WHITE, highlightbackground="#e5e9f0", highlightthickness=1)
        form.pack(fill="x", padx=28)
        fields = {}
        errors = {}
        labels = [("Tarih (YYYY-AA-GG)", "tarih"), ("Tür", "tur"), ("Kategori", "kategori"),
                  ("Açıklama", "aciklama"), ("Tutar (TL)", "tutar")]
        for row, (label, key) in enumerate(labels):
            tk.Label(form, text=label, bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 10, "bold")).grid(row=row * 2, column=0, sticky="w", padx=20, pady=(16, 5))
            if key == "tur":
                field = ttk.Combobox(form, values=core.GECERLI_TURLER, state="readonly")
            else:
                field = ttk.Entry(form)
            field.grid(row=row * 2, column=1, sticky="ew", padx=20, pady=(12, 2))
            error = tk.Label(form, text="", bg=WHITE, fg=RED, font=("Segoe UI", 9), anchor="w")
            error.grid(row=row * 2 + 1, column=1, sticky="ew", padx=20)
            fields[key], errors[key] = field, error
            if key != "aciklama":
                field.bind("<KeyRelease>", lambda _e: validate())
                field.bind("<<ComboboxSelected>>", lambda _e: validate())
        form.grid_columnconfigure(1, weight=1)

        def validate():
            raw = {key: fields[key].get() for key in fields}
            for error in errors.values():
                error.configure(text="")
            for key in ("tarih", "tur", "kategori", "tutar"):
                if not raw[key].strip():
                    continue
                try:
                    if key == "tarih":
                        datetime.strptime(raw[key].strip(), "%Y-%m-%d")
                    elif key == "tur" and raw[key].strip().lower() not in core.GECERLI_TURLER:
                        raise ValueError(f"Geçersiz tür: '{raw[key]}' (gelir veya gider olmalı)")
                    elif key == "kategori" and not core.kategori_normallestir(raw[key]):
                        raise ValueError("Kategori boş bırakılamaz")
                    elif key == "tutar":
                        amount = float(core.tutari_normallestir(raw[key]))
                        if amount < 0:
                            raise ValueError(f"Negatif tutar: {amount}")
                except (ValueError, KeyError, TypeError) as exc:
                    errors[key].configure(text=str(exc))
            return not any(error.cget("text") for error in errors.values())

        def save():
            if not validate():
                return
            row = {key: fields[key].get().strip() for key in fields}
            row["tur"] = row["tur"].lower()
            row["kategori"] = core.kategori_normallestir(row["kategori"])
            row["tutar"] = core.tutari_normallestir(row["tutar"])
            if not core.islem_ekle(satir=row):
                messagebox.showwarning("İşlem eklenmedi", "Alanları kontrol edip tekrar deneyin.")
                return
            messagebox.showinfo("Başarılı", "İşlem başarıyla eklendi.")
            self._reload()
            self.show_page("Finansal Rapor")

        tk.Button(form, text="İşlemi Kaydet", command=save, bg=NAVY, fg=WHITE,
                  activebackground="#263969", activeforeground=WHITE, relief="flat",
                  font=("Segoe UI", 10, "bold"), padx=18, pady=11).grid(row=10, column=1, sticky="e", padx=20, pady=20)

    def _list_records(self, parent):
        tk.Label(parent, text="İşlemler", bg=BG, fg=TEXT,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=28, pady=(26, 18))
        table = tk.Frame(parent, bg=WHITE, highlightbackground="#e5e9f0", highlightthickness=1)
        table.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        headers = ["Tarih", "Tür", "Kategori", "Tutar"]
        for col, header in enumerate(headers):
            tk.Label(table, text=header, bg="#eef2f8", fg=MUTED,
                     font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=11).grid(row=0, column=col, sticky="ew")
            table.grid_columnconfigure(col, weight=1)
        for index, (when, kind, category, amount) in enumerate(self.records, 1):
            values = [when.strftime("%Y-%m-%d"), kind.title(), category, money(amount)]
            for col, value in enumerate(values):
                tk.Label(table, text=value, bg=WHITE, fg=GREEN if kind == "gelir" and col == 3 else RED if col == 3 else TEXT,
                         font=("Segoe UI", 10), anchor="w", padx=10, pady=10).grid(row=index, column=col, sticky="ew")
        if not self.records:
            tk.Label(table, text="Gösterilecek geçerli işlem yok.", bg=WHITE, fg=MUTED).grid(row=1, column=0, columnspan=4, pady=30)

    def _reload(self):
        records, errors = core.verileri_oku(core.DOSYA_ADI)
        if records is not None:
            self.records, self.errors = records, errors


def run_app():
    MarketApp().mainloop()


if __name__ == "__main__":
    run_app()
