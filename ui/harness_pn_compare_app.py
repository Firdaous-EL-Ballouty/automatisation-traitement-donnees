# ui/harness_pn_compare_app.py
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from readers.ucs_reader import extract_harness_pns_from_ucs
from readers.cs_reader import read_cs_excel
from functions.compare_pn import compare_harness_pn


class HarnessPNCompareApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Harness PN Compare (UCS / CS)")
        self.geometry("900x550")

        self.ucs_pns = []
        self.cs_rows = []
        self.cs_pns = []

        self._build_ui()

    def _build_ui(self):
        # ---------- Files frame ----------
        f = ttk.LabelFrame(self, text="Files")
        f.pack(fill="x", padx=10, pady=10)

        ttk.Button(f, text="Choose UCS file", command=self.load_ucs).grid(row=0, column=0, padx=5, pady=5)
        self.lbl_ucs = ttk.Label(f, text="No UCS selected")
        self.lbl_ucs.grid(row=0, column=1, sticky="w")

        ttk.Button(f, text="Choose CS Excel file", command=self.load_cs).grid(row=1, column=0, padx=5, pady=5)
        self.lbl_cs = ttk.Label(f, text="No CS selected")
        self.lbl_cs.grid(row=1, column=1, sticky="w")

        # ---------- CS PN column choice ----------
        c = ttk.LabelFrame(self, text="CS PN column")
        c.pack(fill="x", padx=10, pady=10)

        ttk.Label(c, text="Column containing Harness PN in CS:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.cmb_cs_col = ttk.Combobox(c, values=[], state="readonly", width=60)
        self.cmb_cs_col.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        ttk.Button(c, text="Load PN from this column", command=self.load_cs_pns).grid(row=0, column=2, padx=5, pady=5)

        # ---------- PN selection ----------
        p = ttk.LabelFrame(self, text="Select PN to compare")
        p.pack(fill="x", padx=10, pady=10)

        ttk.Label(p, text="PN A (from UCS):").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.cmb_a = ttk.Combobox(p, values=[], state="readonly", width=60)
        self.cmb_a.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        ttk.Label(p, text="PN B (from CS):").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.cmb_b = ttk.Combobox(p, values=[], state="readonly", width=60)
        self.cmb_b.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        self.btn_compare = ttk.Button(p, text="Compare", command=self.compare, state="disabled")
        self.btn_compare.grid(row=0, column=2, rowspan=2, padx=10, pady=5)

        # ---------- Output ----------
        self.txt = tk.Text(self, wrap="word")
        self.txt.pack(fill="both", expand=True, padx=10, pady=10)

    def load_ucs(self):
        path = filedialog.askopenfilename(
            title="Select UCS file",
            filetypes=[("UCS/Text", "*.ucs *.txt"), ("All", "*.*")]
        )
        if not path:
            return

        try:
            self.ucs_pns = extract_harness_pns_from_ucs(path)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot read UCS:\n{e}")
            return

        self.lbl_ucs.config(text=path)
        self.cmb_a["values"] = self.ucs_pns
        if self.ucs_pns:
            self.cmb_a.set(self.ucs_pns[0])

        self._refresh_ready_state()
        self._log(f"UCS loaded. Harness PN found: {len(self.ucs_pns)}")

    def load_cs(self):
        path = filedialog.askopenfilename(
            title="Select CS Excel file",
            filetypes=[("Excel", "*.xlsx *.xls"), ("All", "*.*")]
        )
        if not path:
            return

        try:
            self.cs_rows = read_cs_excel(path)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot read CS Excel:\n{e}")
            return

        self.lbl_cs.config(text=path)

        # propose columns (heuristic: contains 'PN')
        cols = list(self.cs_rows[0].keys()) if self.cs_rows else []
        pn_cols = [c for c in cols if "PN" in str(c).upper()]
        self.cmb_cs_col["values"] = pn_cols if pn_cols else cols
        if pn_cols:
            self.cmb_cs_col.set(pn_cols[0])
        elif cols:
            self.cmb_cs_col.set(cols[0])

        self._log(f"CS loaded. Rows: {len(self.cs_rows)}. Choose PN column then click 'Load PN'.")

    def load_cs_pns(self):
        if not self.cs_rows:
            messagebox.showwarning("CS", "Load CS Excel first.")
            return

        col = self.cmb_cs_col.get()
        if not col:
            messagebox.showwarning("CS", "Select a column first.")
            return

        s = set()
        for r in self.cs_rows:
            v = (r.get(col) or "")
            v = str(v).strip().upper()
            if v:
                s.add(v)

        self.cs_pns = sorted(s)
        self.cmb_b["values"] = self.cs_pns
        if self.cs_pns:
            self.cmb_b.set(self.cs_pns[0])

        self._refresh_ready_state()
        self._log(f"CS PN loaded from column '{col}'. Unique PN: {len(self.cs_pns)}")

    def compare(self):
        pn_a = self.cmb_a.get()
        pn_b = self.cmb_b.get()

        results = compare_harness_pn(pn_a, pn_b, rule_id=3)

        self._log("\n=== COMPARISON RESULT ===")
        self._log(f"PN_A (UCS): {pn_a}")
        self._log(f"PN_B (CS):  {pn_b}")
        for r in results:
            self._log(str(r))

    def _refresh_ready_state(self):
        ready = bool(self.ucs_pns) and bool(self.cs_pns)
        self.btn_compare.config(state=("normal" if ready else "disabled"))

    def _log(self, msg: str):
        self.txt.insert("end", msg + "\n")
        self.txt.see("end")


def run_harness_pn_compare_app():
    app = HarnessPNCompareApp()
    app.mainloop()
