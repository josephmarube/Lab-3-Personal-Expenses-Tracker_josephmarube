# Personal Expense Tracker 

## Overview

This project is a simple expense-tracking system made of two parts:

1. expenses-tracker.py

    Lets you add expenses
    Stores all records in balance.txt
    Shows your total balance

2. archive_expenses.sh

    Automatically archives balance.txt every time it runs
    Keeps archives organized by date
    Lets you search old expense archives

## How the expenses-tracker.py Works 

The Python program manages all your daily expenses and stores them in balance.txt.

### Features

 Add an expense
 View all expenses
 Show total balance

### How to run

   run python3 expenses-tracker.py in your terminal

### How it works internally

    Every expense added is appended to balance.txt.
    If the file does not exist, it is created automatically.
    The script keeps incrementing IDs for each new expense.

## How the archive_expenses.sh Works 
The archive script organizes old expense files automatically.

### Automatic Archiving

Every time you run:

    ./archiveexpenses.sh

The script will:

1. Check if archives/ folder exists
2. Create today's folder:

    archives/YYYY-MM-DD/

3. Copy balance.txt into it as:

    expenseYYYY-MM-DDHH-MM-SS.txt

4. Save a log entry in:

archivelog.txt

-> No output is shown. It works silently.

## Searching Archived Expenses

To display all archived files for a specific date:

    ./archiveexpenses.sh show 2024-07-19

This prints the contents of every file under:

    archives/2024-07-19/

If no folder exists for that date, you will see:

    No archived files found for 2024-07-19

Folder Structure



