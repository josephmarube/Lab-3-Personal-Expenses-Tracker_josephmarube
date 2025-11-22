#!/bin/bash

ARCHIVE_DIR="archives"
LOG_FILE="archive_log.txt"
EXP_FILE="balance.txt"

# 1. Ensure archives directory exists

mkdir -p "$ARCHIVE_DIR"

# Function: automatic archiving
auto_archive() {
    if [ -f "$EXP_FILE" ]; then
        DATE=$(date +"%Y-%m-%d")
        TIME=$(date +"%Y-%m-%d_%H-%M-%S")

        DEST_DIR="$ARCHIVE_DIR/$DATE"
        mkdir -p "$DEST_DIR"

        ARCHIVE_FILE="$DEST_DIR/expense_$TIME.txt"

        cp "$EXP_FILE" "$ARCHIVE_FILE"

        echo "$TIME | archived $EXP_FILE -> $ARCHIVE_FILE" >> "$LOG_FILE"
    fi
}

# Function: search archive by date
search_by_date() {
    DATE=$1
    TARGET_DIR="$ARCHIVE_DIR/$DATE"

    if [ ! -d "$TARGET_DIR" ]; then
        echo "No archived files found for $DATE"
        exit 1
    fi

    # Print files inside that date folder
    for file in "$TARGET_DIR"/*; do
        echo "----- $file -----"
        cat "$file"
        echo
    done
}

# If user gives commands
case "$1" in
    show)
        if [ -z "$2" ]; then
            echo "Usage: ./archive_expenses.sh show YYYY-MM-DD"
            exit 1
        fi
        search_by_date "$2"
        ;;
    *)
        # No command -> run silent auto archive
        auto_archive
        ;;
esac
