"""
inventory_workshop_with_bom.py
Single-file Tkinter prototype for multi-stage inventory workshop with BOM/material tracking.
Requirements: pandas
Run: python inventory_workshop_with_bom.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import math
import os
from datetime import datetime

# -----------------------------
# Configuration / Reference Data
# -----------------------------
KIT_SIZE = 500
SELL_PRICE = 234

PARTS = [
    "Plastic Front Panel - Std 1",
    "Plastic Front Panel - Std 2",
    "Plastic Front Panel - Exec",
    "Plastic Front Panel - Primium",
    "Metal Frame",
    "Display",
    "PCB Assy - Std 1and 2",
    "PCB Assy - Exec",
    "PCB Assy - Premium",
    "Knob - Std/Exec",
    "Knob - Premium",
    "Rubber Washer",
    "Screw",
    "Connector - Flex",
    "Sticker",
    "PCB control"
]

USAGE = {
    "Plastic Front Panel - Std 1": 1,
    "Plastic Front Panel - Std 2": 0,
    "Plastic Front Panel - Exec": 0,
    "Plastic Front Panel - Primium": 0,
    "Metal Frame": 1,
    "Display": 1,
    "PCB Assy - Std 1and 2": 1,
    "PCB Assy - Exec": 0,
    "PCB Assy - Premium": 0,
    "Knob - Std/Exec": 4,
    "Knob - Premium": 0,
    "Rubber Washer": 24,
    "Screw": 24,
    "Connector - Flex": 2,
    "Sticker": 1,
    "PCB control": 2
}

OPENING_RAW = {
    "Plastic Front Panel - Std 1": 2000,
    "Plastic Front Panel - Std 2": 1000,
    "Plastic Front Panel - Exec": 1000,
    "Plastic Front Panel - Primium": 700,
    "Metal Frame": 3000,
    "Display": 3000,
    "PCB Assy - Std 1and 2": 500,
    "PCB Assy - Exec": 800,
    "PCB Assy - Premium": 1000,
    "Knob - Std/Exec": 800,
    "Knob - Premium": 800,
    "Rubber Washer": 25000,
    "Screw": 50000,
    "Connector - Flex": 4000,
    "Sticker": 15000,
    "PCB control": 4000
}

SAFETY_STOCK = {
    'Plastic Front Panel - Std 1': 3000,
    'Plastic Front Panel - Std 2': 800,
    'Plastic Front Panel - Exec': 800,
    'Plastic Front Panel - Primium': 500,
    'Metal Frame': 2000,
    'Display': 3100,
    'PCB Assy- Std 1and 2': 6100,
    'PCB Assy - Exec': 1200,
    'PCB Assy - Premium': 600,
    'Knob - Std/Exec': 4000,
    'Knob - Premium': 400,
    'Rubber Washer': 2000,
    'Screw': 1800,
    'Connector - Flex': 1800,
    'Sticker': 1300,
    'PCB control': 2700
}

PART_INFO = {
    "Plastic Front Panel - Std 1": {"STD_PACK": 500, "MOQ": 1000, "U_PRICE": 12},
    "Plastic Front Panel - Std 2": {"STD_PACK": 500, "MOQ": 1000, "U_PRICE": 14.5},
    "Plastic Front Panel - Exec": {"STD_PACK": 500, "MOQ": 1000, "U_PRICE": 16},
    "Plastic Front Panel - Primium": {"STD_PACK": 500, "MOQ": 1000, "U_PRICE": 19},
    "Metal Frame": {"STD_PACK": 500, "MOQ": 2000, "U_PRICE": 6},
    "Display": {"STD_PACK": 500, "MOQ": 2000, "U_PRICE": 120},
    "PCB Assy - Std 1and 2": {"STD_PACK": 500, "MOQ": 2000, "U_PRICE": 30},
    "PCB Assy - Exec": {"STD_PACK": 500, "MOQ": 2000, "U_PRICE": 34},
    "PCB Assy - Premium": {"STD_PACK": 500, "MOQ": 1000, "U_PRICE": 40},
    "Knob - Std/Exec": {"STD_PACK": 500, "MOQ": 1000, "U_PRICE": 2},
    "Knob - Premium": {"STD_PACK": 500, "MOQ": 1000, "U_PRICE": 3},
    "Rubber Washer": {"STD_PACK": 1000, "MOQ": 10000, "U_PRICE": 0.8},
    "Screw": {"STD_PACK": 1000, "MOQ": 10000, "U_PRICE": 0.09},
    "Connector - Flex": {"STD_PACK": 500, "MOQ": 1000, "U_PRICE": 3.5},
    "Sticker": {"STD_PACK": 1000, "MOQ": 10000, "U_PRICE": 0.1},
    "PCB control": {"STD_PACK": 500, "MOQ": 2000, "U_PRICE": 3.2}
}

COST_PERCENTS = {
    "Direct Material": 0.65,
    "Direct Labour": 0.12,
    "Overhead": 0.18,
    "Quality Cost": 0.03,
    "Logistics": 0.02
}


# -----------------------------
# Utility functions
# -----------------------------
def round_up_to_pack(qty: int, pack: int) -> int:
    if pack <= 0:
        return qty
    return int(math.ceil(qty / pack) * pack)


def adjust_to_moq_and_pack(qty: int, moq: int, pack: int) -> int:
    if qty <= 0:
        return 0
    if qty < moq:
        return moq
    return round_up_to_pack(qty, pack)


def sets_producible_from_components(total_stock_map: dict, usage_map: dict) -> int:
    possibles = []
    for part, usage in usage_map.items():
        if usage <= 0:
            continue
        stock = total_stock_map.get(part, 0)
        possibles.append(stock // usage)
    return min(possibles) if possibles else 0


def dice_quality_percent(dice_value: int) -> float:
    mapping = {1: 0.0, 2: 0.5, 3: 1.0, 4: 1.5, 5: 2.0, 6: 3.0}
    return mapping.get(dice_value, 0.0)


def safe_team_name(team: str) -> str:
    return team.strip().replace(" ", "_")


def fgs_quality_mapping(dice_value: int):
    # optional mapping to an FGS quality units (kept for reference)
    if dice_value in [1, 3, 4]:
        fgs_quality_value = 0
    elif dice_value == 2:
        fgs_quality_value = 500
    elif dice_value == 5:
        fgs_quality_value = 1000
    else:
        fgs_quality_value = 1500
    return fgs_quality_value


# -----------------------------
# CSV save helpers
# -----------------------------
def append_summary_csv(team: str, summary_row: dict):
    """
    Appends a single summary row to Team_<team>_summary.csv
    """
    fname = f"Team_{safe_team_name(team)}_summary.csv"
    df = pd.DataFrame([summary_row])
    if os.path.exists(fname):
        df.to_csv(fname, mode='a', header=False, index=False)
    else:
        df.to_csv(fname, mode='w', header=True, index=False)


def append_bom_csv(team: str, part_rows: list):
    """
    Appends multiple part-level rows to Team_<team>_bom.csv
    Each row corresponds to a single part's movement for the month/stage.
    """
    fname = f"Team_{safe_team_name(team)}_bom.csv"
    df = pd.DataFrame(part_rows)
    if os.path.exists(fname):
        df.to_csv(fname, mode='a', header=False, index=False)
    else:
        df.to_csv(fname, mode='w', header=True, index=False)


# -----------------------------
# Main Application
# -----------------------------
class InventoryWorkshopApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Inventory Workshop — Control Module (Standard 1) with BOM Save")
        self.data_store = {}  # temporary per-month data
        self.log_df = pd.DataFrame(columns=[
            "timestamp", "month", "stage", "team", "cust_order",
            "opening_fgs", "produced_units", "rejects", "delivered_units",
            "closing_fgs", "opening_backlog", "new_backlog",
            "cogs", "material_cost_per_unit", "total_cost_per_unit"
        ])
        # place to hold a single FGS dice value chosen in Input5
        self._fgs_dice_value = 1
        self._build_main_window()

    def _build_main_window(self):
        frm = tk.Frame(self.root, padx=12, pady=10)
        frm.pack(fill="both", expand=True)

        header = tk.Label(frm, text="User Input 1 — Update Status (Month entry)", font=("Arial", 13, "bold"))
        header.grid(row=0, column=0, columnspan=4, pady=(0, 8))

        tk.Label(frm, text="Team").grid(row=1, column=0, sticky="w")
        self.team_e = tk.Entry(frm, width=10);
        self.team_e.insert(0, "Team A");
        self.team_e.grid(row=1, column=1)

        tk.Label(frm, text="Stage").grid(row=1, column=2, sticky="w")
        self.stage_e = ttk.Combobox(frm, values=[1,2,3,4], width=6);
        self.stage_e.set(1);
        self.stage_e.grid(row=1, column=3)

        tk.Label(frm, text="Month").grid(row=2, column=0, sticky="w")
        self.month_e = tk.Entry(frm, width=6);
        self.month_e.insert(0, "1");
        self.month_e.grid(row=2, column=1)

        tk.Label(frm, text="Opening FGS (units)").grid(row=2, column=2, sticky="w")
        self.opening_fgs_e = tk.Entry(frm, width=10);
        self.opening_fgs_e.insert(0, "0");
        self.opening_fgs_e.grid(row=2, column=3)

        tk.Label(frm, text="Customer Order (units)").grid(row=3, column=0, sticky="w")
        self.co_e = tk.Entry(frm, width=10);
        self.co_e.insert(0, "2500");
        self.co_e.grid(row=3, column=1)

        tk.Label(frm, text="Opening Backlog (units)").grid(row=3, column=2, sticky="w")
        self.backlog_e = tk.Entry(frm, width=10);
        self.backlog_e.insert(0, "0");
        self.backlog_e.grid(row=3, column=3)

        tk.Button(frm, text="Submit Input 1 → Next", bg="#9be89b", command=self.submit_input1).grid(row=4, column=0,
                                                                                                    columnspan=4,
                                                                                                    pady=10)

        # Controls for log/view/export/reset
        ctrl_frm = tk.Frame(self.root, padx=8, pady=8)
        ctrl_frm.pack(fill="x", expand=False)
        tk.Button(ctrl_frm, text="View Log", command=self.show_log_window).pack(side="left", padx=6)
        tk.Button(ctrl_frm, text="Export Log to Excel", command=self.export_log).pack(side="left", padx=6)
        tk.Button(ctrl_frm, text="Reset Log", command=self.reset_log).pack(side="left", padx=6)
        tk.Label(ctrl_frm, text="(Per-team CSVs will be created after each final submit.)", fg="gray").pack(side="left",
                                                                                                            padx=12)

    # ---------- Input 1 ----------
    def submit_input1(self):
        if not messagebox.askyesno("Confirm", "ARE YOU SURE?"):
            return
        try:
            team = self.team_e.get().strip()
            stage = int(self.stage_e.get())
            month = int(self.month_e.get())
            opening_fgs = int(self.opening_fgs_e.get())
            cust_order = int(self.co_e.get())
            opening_backlog = int(self.backlog_e.get())
        except ValueError:
            messagebox.showerror("Input error", "Please enter valid integer values.")
            return

        # store initial context for this month
        self.data_store = {
            "team": team,
            "stage": stage,
            "month": month,
            "opening_fgs": opening_fgs,
            "customer_order": cust_order,
            "opening_backlog": opening_backlog,
            "opening_raw": OPENING_RAW.copy()
        }
        self.open_input2_window()

    # ---------- Input 2 ----------
    def open_input2_window(self):
        top = tk.Toplevel(self.root);
        top.title("User Input 2 — Purchase Quantity")
        top.transient(self.root)
        tk.Label(top, text="Enter Quantity to puchase.",
                 font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=3, pady=6)


        stage = int(self.stage_e.get())

        if stage in [1, 2]:
            suggested = self._calculate_suggested_orders()
            self.purchase_entries = {}

            tk.Label(top, text="Part", anchor="w").grid(row=1, column=0, sticky="w", padx=6)
            tk.Label(top, text="Your Qty").grid(row=1, column=1)
            tk.Label(top, text="System Suggest", font=("Arial", 10, "bold")).grid(row=1, column=2)

            for i, p in enumerate(PARTS):
                tk.Label(top, text=p, anchor="w", width=38).grid(row=2 + i, column=0, sticky="w", padx=6)
                e = tk.Entry(top, width=12)
                e.grid(row=2 + i, column=1)
                e.insert(0, "0")
                tk.Label(top, text=str(suggested.get(p, 0))).grid(row=2 + i, column=2)
                self.purchase_entries[p] = e

        else:
            suggested = self._calculate_suggested_orders_safety_stock()
            self.purchase_entries = {}
            tk.Label(top, text="Part", anchor="w").grid(row=1, column=0, sticky="w", padx=6)
            tk.Label(top, text="Your Qty").grid(row=1, column=1)
            tk.Label(top, text="Suggested Purchase", font=("Arial", 10, "bold")).grid(row=1, column=2)
            tk.Label(top, text="Safety Stock", font=("Arial", 10, "bold")).grid(row=1, column=3)

            for i, p in enumerate(PARTS):
                tk.Label(top, text=p, anchor="w", width=38).grid(row=2 + i, column=0, sticky="w", padx=6)
                e = tk.Entry(top, width=12)
                e.grid(row=2 + i, column=1)
                e.insert(0, "0")
                tk.Label(top, text=str(suggested.get(p, 0))).grid(row=2 + i, column=2)
                tk.Label(top, text=str(SAFETY_STOCK.get(p, 0))).grid(row=2 + i, column=3)
                self.purchase_entries[p] = e

        tk.Button(top, text="Submit Input 2 → Next", bg="#9be89b", command=lambda: self.submit_input2(top)).grid(
                row=2 + len(PARTS), column=0, columnspan=3, pady=10)

    def _calculate_suggested_orders(self) -> dict:
        co = self.data_store["customer_order"]
        backlog = self.data_store["opening_backlog"]
        opening_fgs = self.data_store["opening_fgs"]
        suggested = {}
        for p in PARTS:
            usage = USAGE.get(p, 0)
            total_req = (co + backlog) * usage
            fg_coverage = opening_fgs * usage
            draft = max(0, total_req - fg_coverage)
            opening_raw = self.data_store["opening_raw"].get(p, 0)
            needed = max(0, draft - opening_raw)
            info = PART_INFO.get(p, {"STD_PACK": 1, "MOQ": 0})
            qty = adjust_to_moq_and_pack(needed, info["MOQ"], info["STD_PACK"])
            suggested[p] = qty
        return suggested

    def _calculate_suggested_orders_safety_stock(self) -> dict:
        co = self.data_store["customer_order"]
        backlog = self.data_store["opening_backlog"]
        opening_fgs = self.data_store["opening_fgs"]
        suggested = {}
        for p in PARTS:
            usage = USAGE.get(p, 0)
            safety_stock = SAFETY_STOCK.get(p, 0)
            total_req = (co + backlog + safety_stock) * usage
            fg_coverage = opening_fgs * usage
            draft = max(0, total_req - fg_coverage)
            opening_raw = self.data_store["opening_raw"].get(p, 0)
            needed = max(0, draft - opening_raw)
            info = PART_INFO.get(p, {"STD_PACK": 1, "MOQ": 0})
            qty = adjust_to_moq_and_pack(needed, info["MOQ"], info["STD_PACK"])
            suggested[p] = qty
        return suggested

    def submit_input2(self, window):
        if not messagebox.askyesno("Confirm", "ARE YOU SURE?"):
            return
        purchases = {}
        for p, e in self.purchase_entries.items():
            try:
                val = int(e.get())
            except Exception:
                val = 0
            purchases[p] = val
        self.data_store["purchases_ordered"] = purchases
        window.destroy()
        self.open_input3_window()

    # ---------- Input 3 ----------
    def open_input3_window(self):
        top = tk.Toplevel(self.root);
        top.title("User Input 3 — Incoming / Receiving")
        top.transient(self.root)
        tk.Label(top, text="Enter incoming qty (defaults to ordered). Choose dice for shortage & quality",
                 font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=4, pady=6)

        ordered = self.data_store.get("purchases_ordered", {})
        self.incoming_entries = {}
        self.short_dice = {}
        self.qual_dice = {}

        tk.Label(top, text="Part").grid(row=1, column=0, sticky="w", padx=6)
        tk.Label(top, text="Incoming").grid(row=1, column=1)
        tk.Label(top, text="Shortage dice").grid(row=1, column=2)
        tk.Label(top, text="Quality dice").grid(row=1, column=3)

        for i, p in enumerate(PARTS):
            tk.Label(top, text=p, anchor="w", width=36).grid(row=2 + i, column=0, sticky="w", padx=6)
            e = tk.Entry(top, width=10);
            e.grid(row=2 + i, column=1);
            e.insert(0, str(ordered.get(p, 0)))
            sd = ttk.Combobox(top, values=[1, 2, 3, 4, 5, 6], width=6);
            sd.grid(row=2 + i, column=2);
            sd.set(1)
            qd = ttk.Combobox(top, values=[1, 2, 3, 4, 5, 6], width=6);
            qd.grid(row=2 + i, column=3);
            qd.set(1)
            self.incoming_entries[p] = e
            self.short_dice[p] = sd
            self.qual_dice[p] = qd

        tk.Button(top, text="Submit Input 3 → Next", bg="#9be89b", command=lambda: self.submit_input3(top)).grid(
            row=2 + len(PARTS), column=0, columnspan=4, pady=10)

    def submit_input3(self, window):
        if not messagebox.askyesno("Confirm", "ARE YOU SURE?"):
            return
        incoming = {}
        shortages = {}
        rejects = {}
        for p in PARTS:
            try:
                inc = int(self.incoming_entries[p].get())
            except Exception:
                inc = 0
            sd = int(self.short_dice[p].get())
            qd = int(self.qual_dice[p].get())

            # Shortage mapping per spec
            if sd in (1, 4, 6):
                shortage_units = 0
            elif sd in (2, 5):
                shortage_units = 500 * USAGE.get(p, 0)
            elif sd == 3:
                shortage_units = 1000 * USAGE.get(p, 0)
            else:
                shortage_units = 0

            # Reject mapping (incoming quality)
            if qd == 1:
                reject_units = 0
            elif qd in (2, 3):
                reject_units = 0
            elif qd == 4:
                reject_units = 1000 * USAGE.get(p, 0)
            elif qd == 5:
                reject_units = 0
            elif qd == 6:
                reject_units = 500 * USAGE.get(p, 0)
            else:
                reject_units = 0

            incoming[p] = inc
            shortages[p] = shortage_units
            rejects[p] = reject_units

        self.data_store["incoming"] = incoming
        self.data_store["incoming_shortage_units"] = shortages
        self.data_store["incoming_reject_units"] = rejects
        window.destroy()
        self.open_input4_window()

    # ---------- Input 4 ----------
    def open_input4_window(self):
        top = tk.Toplevel(self.root);
        top.title("User Input 4 — Production & Delivery")
        top.transient(self.root)
        tk.Label(top, text="Production & Delivery", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=4,
                                                                                     pady=6)

        # compute available stock after incoming
        total_after_incoming = {}
        for p in PARTS:
            opening = self.data_store["opening_raw"].get(p, 0)
            inc = self.data_store["incoming"].get(p, 0)
            sh = self.data_store["incoming_shortage_units"].get(p, 0)
            rej = self.data_store["incoming_reject_units"].get(p, 0)
            total_after_incoming[p] = max(0, opening + inc - sh - rej)

        max_sets = sets_producible_from_components(total_after_incoming, USAGE)
        tk.Label(top, text=f"Proposed producible sets (finished units): {max_sets}").grid(row=1, column=0, columnspan=2,
                                                                                          sticky="w", padx=6,
                                                                                          pady=(4, 10))

        tk.Label(top, text="Produce (sets / finished units)").grid(row=2, column=0, sticky="w", padx=6)
        self.prod_e = tk.Entry(top, width=12);
        self.prod_e.insert(0, str(max_sets));
        self.prod_e.grid(row=2, column=1)

        tk.Label(top, text=f"Deliver (units) — multiples of {KIT_SIZE}").grid(row=3, column=0, sticky="w", padx=6)
        self.deliv_e = tk.Entry(top, width=12);
        self.deliv_e.insert(0, "0");
        self.deliv_e.grid(row=3, column=1)

        tk.Label(top, text="(Next) Choose FGS Quality dice in the popup").grid(row=4, column=0, columnspan=2,
                                                                               sticky="w", padx=6)

        # Instead of asking for dice here, open a separate Input 5 modal to capture it and then proceed.
        tk.Button(top, text="Next → FGS Quality (Input 5)", bg="#9be89b",
                  command=lambda: self.open_input5_window(parent=top, proposed_sets=max_sets,
                                                          total_after_incoming=total_after_incoming)).grid(row=5,
                                                                                                           column=0,
                                                                                                           columnspan=4,
                                                                                                           pady=10)

    # -------- Input 5 -------- FGS Quality modal - corrected & merged
    def open_input5_window(self, parent: tk.Toplevel, proposed_sets: int, total_after_incoming: dict):
        """
        Modal window to collect a single FGS Quality dice value (1-6).
        After a valid dice is selected/saved, it will call submit_input4(...) to compute & save.
        (This version records ONE overall FGS dice value for all deliveries.)
        """
        top = tk.Toplevel(self.root)
        top.title("User Input 5 — FGS Quality")
        top.transient(self.root)
        top.grab_set()  # make it modal

        tk.Label(top, text="FGS Quality", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=3, pady=8)
        tk.Label(top, text="Choose FGS Quality dice (1–6):", anchor="w").grid(row=1, column=0, columnspan=2, sticky="w",
                                                                              padx=8)

        dice_cb = ttk.Combobox(top, values=[1, 2, 3, 4, 5, 6], width=6)
        dice_cb.grid(row=1, column=2, padx=8)
        dice_cb.set(self._fgs_dice_value)

        tk.Label(top, text="(Dice -> reject% mapping: 1:0%, 2:0.5%, 3:1%, 4:1.5%, 5:2%, 6:3%)", fg="gray").grid(row=2,
                                                                                                                column=0,
                                                                                                                columnspan=3,
                                                                                                                sticky="w",
                                                                                                                padx=8,
                                                                                                                pady=(4,
                                                                                                                      6))

        def on_save():
            # validate
            try:
                val = int(dice_cb.get())
            except Exception:
                messagebox.showerror("Invalid", "Please choose a dice value 1–6.")
                return
            if val < 1 or val > 6:
                messagebox.showerror("Invalid", "Dice value must be between 1 and 6.")
                return

            # store chosen dice and close modal
            self._fgs_dice_value = val
            top.destroy()

            # call submit_input4 to finish the flow (pass the Input4 window so it can be closed)
            self.submit_input4(parent, proposed_sets, total_after_incoming, fgs_dice_val=val)

        def on_cancel():
            if messagebox.askyesno("Cancel", "Close without saving FGS Quality?"):
                top.destroy()

        btn_frame = tk.Frame(top)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=10)
        tk.Button(btn_frame, text="Save & Continue", bg="#4CAF50", fg="white", command=on_save, width=14).pack(
            side="left", padx=6)
        tk.Button(btn_frame, text="Cancel", bg="#f44336", fg="white", command=on_cancel, width=10).pack(side="left",
                                                                                                        padx=6)

    def submit_input4(self, window, proposed_sets: int, total_after_incoming: dict, fgs_dice_val: int = None):
        """
        Final compute/save step. window is the Input4 window (so we can close it).
        fgs_dice_val: integer dice from Input5 (if None, uses stored value)
        """
        if not messagebox.askyesno("Confirm", "ARE YOU SURE?"):
            return
        try:
            produce_sets = int(self.prod_e.get())
            deliver_units = int(self.deliv_e.get())
            fgs_dice = int(fgs_dice_val if fgs_dice_val is not None else self._fgs_dice_value)
        except ValueError:
            messagebox.showerror("Input error", "Numeric values required.")
            return

        if produce_sets > proposed_sets:
            messagebox.showerror("Validation", f"Produce <= proposed producible sets ({proposed_sets}).")
            return
        if deliver_units % KIT_SIZE != 0:
            messagebox.showerror("Validation", f"Delivery must be multiple of {KIT_SIZE} units.")
            return

        # Production and quality
        produced_units = produce_sets
        reject_pct = dice_quality_percent(fgs_dice) / 100.0
        rejects_units = int(produced_units * reject_pct)
        good_units = produced_units - rejects_units
        if deliver_units > good_units:
            messagebox.showerror("Validation",
                                 f"Cannot deliver more ({deliver_units}) than good produced ({good_units}).")
            return

        # Consumption
        consumption = {p: produced_units * USAGE.get(p, 0) for p in PARTS}

        # Update raw material closing
        closing_raw = {}
        for p in PARTS:
            opening = self.data_store["opening_raw"].get(p, 0)
            inc = self.data_store["incoming"].get(p, 0)
            sh = self.data_store["incoming_shortage_units"].get(p, 0)
            rej = self.data_store["incoming_reject_units"].get(p, 0)
            used = consumption.get(p, 0)
            closing = opening + inc - sh - rej - used
            closing_raw[p] = max(0, closing)

        # FGS and backlog
        opening_fgs = self.data_store["opening_fgs"]
        closing_fgs = opening_fgs + produced_units - deliver_units
        opening_backlog = self.data_store["opening_backlog"]
        new_backlog = opening_backlog + self.data_store["customer_order"] - deliver_units

        # Costs
        material_cost_per_unit = sum(PART_INFO[p]["U_PRICE"] * USAGE.get(p, 0) for p in PARTS)
        total_cost_per_unit = SELL_PRICE * sum(COST_PERCENTS.values())
        cogs_for_delivery = deliver_units * total_cost_per_unit

        # Save results
        results = {
            "produced_units": produced_units,
            "rejects_units": rejects_units,
            "good_units": good_units,
            "delivered_units": deliver_units,
            "consumption": consumption,
            "closing_raw": closing_raw,
            "closing_fgs": closing_fgs,
            "new_backlog": new_backlog,
            "cogs": cogs_for_delivery,
            "material_cost_per_unit": material_cost_per_unit,
            "total_cost_per_unit": total_cost_per_unit,
            "dice_quality_pct": dice_quality_percent(fgs_dice)
        }
        self.data_store["results"] = results

        # Append to tracking log (in-memory)
        self._append_to_log(results)

        # --- write per-team CSVs for summary and BOM details ---
        try:
            team = self.data_store["team"]
            month = self.data_store["month"]
            stage = self.data_store["stage"]

            # 1) summary row (one-row-per-month)
            summary_row = {
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Team": team,
                "Month": month,
                "Stage": stage,
                "CustomerOrder": self.data_store["customer_order"],
                "OpeningFGS": opening_fgs,
                "ProducedUnits": produced_units,
                "RejectUnits": rejects_units,
                "DeliveredUnits": deliver_units,
                "ClosingFGS": closing_fgs,
                "OpeningBacklog": opening_backlog,
                "NewBacklog": new_backlog,
                "COGS_RM": round(cogs_for_delivery, 2),
                "MaterialCostPerUnit": round(material_cost_per_unit, 2),
                "TotalCostPerUnit": round(total_cost_per_unit, 2),
                "QualityRejectPct": results["dice_quality_pct"],
                "FGS_Dice": fgs_dice
            }
            append_summary_csv(team, summary_row)

            # 2) BOM detail rows (one-row-per-part)
            part_rows = []
            for p in PARTS:
                part_row = {
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Team": team,
                    "Month": month,
                    "Stage": stage,
                    "Part": p,
                    "UsagePerFG": USAGE.get(p, 0),
                    "OpeningStock": self.data_store["opening_raw"].get(p, 0),
                    "OrderedQty": self.data_store.get("purchases_ordered", {}).get(p, 0),
                    "IncomingQty": self.data_store["incoming"].get(p, 0),
                    "ShortageUnits": self.data_store["incoming_shortage_units"].get(p, 0),
                    "RejectUnits": self.data_store["incoming_reject_units"].get(p, 0),
                    "ConsumedUnits": results["consumption"].get(p, 0),
                    "ClosingStock": results["closing_raw"].get(p, 0),
                    "UnitPrice": PART_INFO.get(p, {}).get("U_PRICE", 0)
                }
                part_rows.append(part_row)
            append_bom_csv(team, part_rows)

            messagebox.showinfo("Saved", f"Summary and BOM saved to Team_{safe_team_name(team)}_*.csv")
        except Exception as e:
            messagebox.showwarning("Save error", f"Could not auto-save CSVs: {e}")

        # close the Input4 window (parent passed earlier)
        try:
            window.destroy()
        except Exception:
            pass

        # show results
        self.show_results_window()

    # ---------- Logging & Results ----------
    def _append_to_log(self, results: dict):
        row = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "month": self.data_store["month"],
            "stage": self.data_store["stage"],
            "team": self.data_store["team"],
            "cust_order": self.data_store["customer_order"],
            "opening_fgs": self.data_store["opening_fgs"],
            "produced_units": results["produced_units"],
            "rejects": results["rejects_units"],
            "delivered_units": results["delivered_units"],
            "closing_fgs": results["closing_fgs"],
            "opening_backlog": self.data_store["opening_backlog"],
            "new_backlog": results["new_backlog"],
            "cogs": round(results["cogs"], 2),
            "material_cost_per_unit": round(results["material_cost_per_unit"], 2),
            "total_cost_per_unit": round(results["total_cost_per_unit"], 2)
        }
        self.log_df = pd.concat([self.log_df, pd.DataFrame([row])], ignore_index=True)
        # Auto-save CSV for persistence (general log)
        try:
            self.log_df.to_csv("simulation_log.csv", index=False)
        except Exception as ex:
            print("Warning: could not auto-save log:", ex)

    def show_results_window(self):
        top = tk.Toplevel(self.root);
        top.title("Results — Summary")
        top.transient(self.root)

        res = self.data_store["results"]
        left_col = [
            ("Customer Order", self.data_store["customer_order"]),
            ("Opening FGS", self.data_store["opening_fgs"]),
            ("Produced Units", res["produced_units"]),
            ("Reject Units (FGS)", res["rejects_units"]),
            ("Good Units", res["good_units"]),
            ("Delivered Units", res["delivered_units"]),
            ("Closing FGS", res["closing_fgs"]),
            ("Opening Backlog", self.data_store["opening_backlog"]),
            ("New Backlog", res["new_backlog"]),
            ("COGS (RM)", round(res["cogs"], 2)),
            ("Material cost / unit (RM)", round(res["material_cost_per_unit"], 2)),
            ("Total cost / unit (RM)", round(res["total_cost_per_unit"], 2)),
            ("Quality Reject % (dice)", f"{res['dice_quality_pct']}%")
        ]

        tree = ttk.Treeview(top, columns=("K", "V"), show="headings", height=len(left_col))
        tree.heading("K", text="Metric");
        tree.heading("V", text="Value")
        tree.column("K", width=300);
        tree.column("V", width=140, anchor="center")
        for k, v in left_col:
            tree.insert("", tk.END, values=(k, v))
        tree.pack(padx=8, pady=8, fill="x")

        # Raw materials closing table
        tk.Label(top, text="Raw Material - Opening / Incoming / Shortage / Reject / Consumed / Closing").pack(
            pady=(6, 0))
        cols = ("Part", "Opening", "Incoming", "Shortage", "Reject", "Consumed", "Closing")
        tv = ttk.Treeview(top, columns=cols, show="headings", height=len(PARTS))
        for c in cols:
            tv.heading(c, text=c);
            tv.column(c, width=110, anchor="center")
        for p in PARTS:
            opening = self.data_store["opening_raw"].get(p, 0)
            inc = self.data_store["incoming"].get(p, 0)
            sh = self.data_store["incoming_shortage_units"].get(p, 0)
            rej = self.data_store["incoming_reject_units"].get(p, 0)
            used = res["consumption"].get(p, 0)
            closing = res["closing_raw"].get(p, 0)
            tv.insert("", tk.END, values=(p, opening, inc, sh, rej, used, closing))
        tv.pack(padx=6, pady=6, fill="both", expand=True)

        btn_frame = tk.Frame(top);
        btn_frame.pack(pady=8)
        tk.Button(btn_frame, text="Close", command=top.destroy).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Export this result to Excel",
                  command=lambda: self.export_results_to_excel(res)).pack(side="left", padx=6)

    def export_results_to_excel(self, results: dict):
        file = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
        if not file:
            return
        # summary
        summary_rows = []
        summary_rows.append({"Metric": "Customer Order", "Value": self.data_store["customer_order"]})
        summary_rows.append({"Metric": "Produced Units", "Value": results["produced_units"]})
        summary_rows.append({"Metric": "Delivered Units", "Value": results["delivered_units"]})
        summary_rows.append({"Metric": "Rejects Units", "Value": results["rejects_units"]})
        pd.DataFrame(summary_rows).to_excel(file, sheet_name="Summary", index=False)

        # raw materials
        raw_rows = []
        for p in PARTS:
            raw_rows.append({
                "Part": p,
                "Opening": self.data_store["opening_raw"].get(p, 0),
                "Incoming": self.data_store["incoming"].get(p, 0),
                "Shortage": self.data_store["incoming_shortage_units"].get(p, 0),
                "Reject": self.data_store["incoming_reject_units"].get(p, 0),
                "Consumed": results["consumption"].get(p, 0),
                "Closing": results["closing_raw"].get(p, 0)
            })
        pd.DataFrame(raw_rows).to_excel(file, sheet_name="RawStocks", index=False)
        messagebox.showinfo("Exported", f"Results exported to {file}")

    # ---------- Log viewer & export ----------
    def show_log_window(self):
        top = tk.Toplevel(self.root);
        top.title("Simulation Log")
        top.transient(self.root)
        if self.log_df.empty:
            tk.Label(top, text="Log is empty.").pack(padx=8, pady=8)
            return

        cols = list(self.log_df.columns)
        tv = ttk.Treeview(top, columns=cols, show="headings", height=min(20, len(self.log_df)))
        for c in cols:
            tv.heading(c, text=c);
            tv.column(c, width=120, anchor="center")
        for _, r in self.log_df.iterrows():
            tv.insert("", tk.END, values=list(r.values))
        tv.pack(fill="both", expand=True, padx=6, pady=6)

    def export_log(self):
        if self.log_df.empty:
            messagebox.showinfo("Export", "Log is empty. Nothing to export.")
            return
        file = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
        if not file:
            return
        self.log_df.to_excel(file, sheet_name="Simulation_Log", index=False)
        messagebox.showinfo("Exported", f"Log exported to {file}")

    def reset_log(self):
        team = self.data_store.get('team', 'team')
        if not messagebox.askyesno("Reset Log",
                                   f"Clear all logged monthly results (Team_{safe_team_name(team)}_summary.csv will be overwritten)?"):
            return
        self.log_df = self.log_df.iloc[0:0]
        try:
            # overwrite team file with empty DF (if needed)
            summary_file = f"Team_{safe_team_name(team)}_summary.csv"
            if os.path.exists(summary_file):
                pd.DataFrame().to_csv(summary_file, index=False)
        except Exception:
            pass
        messagebox.showinfo("Reset", "Log cleared.")


# -----------------------------
# Run the app
# -----------------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("760x480")
    app = InventoryWorkshopApp(root)
    root.mainloop()
