#!/usr/bin/env python3
"""
expenses-tracker.py
Command-line Personal Expenses Tracker
"""

import os
import sys
import datetime

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

BALANCE_FILE = os.path.join(BASE_DIR, "balance.txt")
EXPENSE_PREFIX = "expenses_"
EXPENSE_SUFFIX = ".txt"

def ensure_balance_file():
    if not os.path.exists(BALANCE_FILE):
        with open(BALANCE_FILE, "w") as f:
            f.write("0.00\n")

def read_balance():
    ensure_balance_file()
    try:
        with open(BALANCE_FILE, "r") as f:
            text = f.read().strip()
            if text == "":
                return 0.0
            return float(text)
    except Exception:
        # If file malformed, reset to 0.0
        return 0.0

def write_balance(amount):
    with open(BALANCE_FILE, "w") as f:
        f.write(f"{amount:.2f}\n")

def expense_files():
    files = []
    for name in os.listdir(BASE_DIR):
        if name.startswith(EXPENSE_PREFIX) and name.endswith(EXPENSE_SUFFIX):
            files.append(os.path.join(BASE_DIR, name))
    return files

def parse_expense_line(line):
    # format: ID|timestamp|item|amount
    parts = line.strip().split("|")
    if len(parts) != 4:
        return None
    try:
        return {
            "id": int(parts[0]),
            "timestamp": parts[1],
            "item": parts[2],
            "amount": float(parts[3])
        }
    except Exception:
        return None

def sum_all_expenses():
    total = 0.0
    for path in expense_files():
        try:
            with open(path, "r") as f:
                for line in f:
                    parsed = parse_expense_line(line)
                    if parsed:
                        total += parsed["amount"]
        except Exception:
            continue
    return total

def display_balance_report():
    current_balance_file_value = read_balance()
    total_expenses = sum_all_expenses()
    available = current_balance_file_value - total_expenses
    print("\n--- Balance Report ---")
    print(f"Stored Balance (balance.txt): {current_balance_file_value:.2f}")
    print(f"Total Expenses (all days): {total_expenses:.2f}")
    print(f"Available Balance: {available:.2f}")
    print("----------------------\n")
    # ask to add money
    while True:
        choice = input("Would you like to add money to the balance? (y/n): ").strip().lower()
        if choice in ("y","n"):
            break
        print("Please enter 'y' or 'n'.")
    if choice == "y":
        while True:
            amt = input("Enter amount to add (positive number): ").strip()
            try:
                val = float(amt)
                if val <= 0:
                    print("Amount must be positive.")
                    continue
                new_balance = current_balance_file_value + val
                write_balance(round(new_balance, 2))
                print(f"Balance updated. New stored balance: {new_balance:.2f}")
                break
            except ValueError:
                print("Please enter a valid number.")

def prompt_date():
    while True:
        dt = input("Enter date (YYYY-MM-DD): ").strip()
        try:
            # validate format and real date
            parsed = datetime.datetime.strptime(dt, "%Y-%m-%d").date()
            return parsed.isoformat()
        except Exception:
            print("Invalid date format. Use YYYY-MM-DD (e.g. 2025-11-07).")

def available_balance_for_display():
    current_balance_file_value = read_balance()
    total_expenses = sum_all_expenses()
    available = current_balance_file_value - total_expenses
    return max(available, 0.0)  # do not show negative available (but checks still apply)

def add_expense():
    print("\n--- Add New Expense ---")
    available = available_balance_for_display()
    print(f"Available Balance: {available:.2f}")
    date_str = prompt_date()
    item = input("Item name (what you spent money on): ").strip()
    if item == "":
        print("Item name cannot be empty. Returning to menu.")
        return
    while True:
        amt_text = input("Amount paid: ").strip()
        try:
            amt = float(amt_text)
            if amt <= 0:
                print("Amount must be a positive number.")
                continue
            break
        except ValueError:
            print("Enter a valid number for amount.")
    print("\nYou entered:")
    print(f" Date: {date_str}")
    print(f" Item: {item}")
    print(f" Amount: {amt:.2f}")
    confirm = input("Save this expense? (y/n): ").strip().lower()
    if confirm != "y":
        print("Expense discarded. Returning to menu.")
        return
    # Check available balance (strictly use current stored balance minus recorded expenses)
    current_balance_file_value = read_balance()
    total_expenses = sum_all_expenses()
    available_true = current_balance_file_value - total_expenses
    if amt > available_true:
        print("Insufficient balance! Cannot save expense.")
        return
    # Append to expenses_YYYY-MM-DD.txt
    filename = f"{EXPENSE_PREFIX}{date_str}{EXPENSE_SUFFIX}"
    filepath = os.path.join(BASE_DIR, filename)
    # compute next sequential ID for this file
    next_id = 1
    if os.path.exists(filepath):
        try:
            with open(filepath, "r") as f:
                lines = [l for l in f if l.strip()]
                if lines:
                    last = lines[-1]
                    parsed = parse_expense_line(last)
                    if parsed:
                        next_id = parsed["id"] + 1
                    else:
                        # fallback: count lines + 1
                        next_id = len(lines) + 1
        except Exception:
            next_id = 1
    timestamp = datetime.datetime.now().isoformat(sep=" ", timespec="seconds")
    line = f"{next_id}|{timestamp}|{item}|{amt:.2f}\n"
    with open(filepath, "a") as f:
        f.write(line)
    # Update stored balance by subtracting expense amount (we treat balance.txt as the initial/top-up balance)
    # We keep balance.txt value unchanged for historical reasons? Spec says update balance in balance.txt (subtract expense)
    # So follow spec: subtract expense from balance.txt
    new_balance = current_balance_file_value - amt
    write_balance(round(new_balance, 2))
    print(f"Expense saved to {filename}. Remaining stored balance: {new_balance:.2f}\n")

def show_expenses_matching(items):
    if not items:
        print("No matching expenses found.")
        return
    print("\n--- Matching Expenses ---")
    for e in items:
        print(f"[{e['id']}] {e['timestamp']} | {e['item']} | {e['amount']:.2f}")
    print("-------------------------\n")

def view_expenses():
    while True:
        print("\n--- View Expenses ---")
        print("1. Search by item name")
        print("2. Search by amount")
        print("3. Back to main menu")
        choice = input("Choose an option (1-3): ").strip()
        if choice == "1":
            term = input("Enter item name to search (case-insensitive substring): ").strip().lower()
            if term == "":
                print("Empty search term. Returning to view menu.")
                continue
            matches = []
            for path in expense_files():
                try:
                    with open(path, "r") as f:
                        for line in f:
                            parsed = parse_expense_line(line)
                            if parsed and term in parsed["item"].lower():
                                matches.append(parsed)
                except Exception:
                    continue
            show_expenses_matching(matches)
        elif choice == "2":
            amt_input = input("Enter amount to search. For exact match enter a number (e.g. 12.50). To search range enter min-max (e.g. 5-20): ").strip()
            if "-" in amt_input:
                parts = amt_input.split("-", 1)
                try:
                    mn = float(parts[0])
                    mx = float(parts[1])
                    if mn > mx:
                        mn, mx = mx, mn
                    matches = []
                    for path in expense_files():
                        with open(path, "r") as f:
                            for line in f:
                                parsed = parse_expense_line(line)
                                if parsed and mn <= parsed["amount"] <= mx:
                                    matches.append(parsed)
                    show_expenses_matching(matches)
                except ValueError:
                    print("Invalid range. Use numbers like 5-20.")
            else:
                try:
                    target = float(amt_input)
                    matches = []
                    for path in expense_files():
                        with open(path, "r") as f:
                            for line in f:
                                parsed = parse_expense_line(line)
                                if parsed and abs(parsed["amount"] - target) < 0.0001:
                                    matches.append(parsed)
                    show_expenses_matching(matches)
                except ValueError:
                    print("Invalid amount. Enter a number like 12.50.")
        elif choice == "3":
            break
        else:
            print("Choose 1, 2, or 3.")

def main_menu():
    print("Welcome to the Personal Expenses Tracker")
    while True:
        print("\nMain Menu:")
        print("1. Check Remaining Balance")
        print("2. View Expenses")
        print("3. Add New Expense")
        print("4. Exit")
        choice = input("Select an option (1-4): ").strip()
        if choice == "1":
            display_balance_report()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            add_expense()
        elif choice == "4":
            print("Saving data and exiting. Goodbye!")
            # balance file is always up to date; exit gracefully
            sys.exit(0)
        else:
            print("Invalid choice. Enter 1, 2, 3 or 4.")

if __name__ == "__main__":
    ensure_balance_file()
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\nInterrupted. Exiting and saving.")
        sys.exit(0)
