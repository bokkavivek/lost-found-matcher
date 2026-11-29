"""
Lost & Found Matcher (beginner to intermediate version)

What this program does:
1. Lets you add lost and found item reports.
2. Saves them to a JSON file so they are kept between runs.
3. Suggests possible matches between lost and found items.

A match is only a suggestion. Always check ownership before returning an item.
"""

import json
import os
from datetime import date, datetime
from difflib import SequenceMatcher

# ----- Settings -----
DATA_FILE = "lost_found_data.json"
CATEGORIES = ["Electronics", "Bags", "Wallet", "Keys", "Clothing", "Other"]
STATUSES = ["Open", "Matched", "Returned"]
STOP_WORDS = ["a", "an", "the", "of", "with", "and", "in", "on", "my", "it"]


# ----- Helper functions (small, single-purpose pieces) -----

def clean_text(text):
    """Make text lowercase and remove extra spaces.
    Example: '  Black   Earbuds ' -> 'black earbuds'
    """
    return " ".join(text.lower().split())


def get_keywords(text):
    """Return a set of useful words from a description.
    Sets remove duplicates and make comparisons easy.
    Example: 'Black wireless earbuds case' -> {'black', 'wireless', 'earbuds', 'case'}
    """
    words = clean_text(text).split()
    keywords = set()
    for word in words:
        if word not in STOP_WORDS:
            keywords.add(word)
    return keywords


def is_similar(word1, word2):
    """Return True if two words are almost the same (allows small typos)."""
    ratio = SequenceMatcher(None, word1, word2).ratio()
    return ratio >= 0.85


def count_shared_keywords(keywords1, keywords2):
    """Count how many words in keywords1 have a match in keywords2."""
    count = 0
    for word in keywords1:
        for other in keywords2:
            if is_similar(word, other):
                count += 1
                break  # found a match for this word, move to the next one
    return count


def is_valid_date(date_text):
    """Return True if the text is a real date in YYYY-MM-DD format, not in the future."""
    try:
        entered = datetime.strptime(date_text, "%Y-%m-%d").date()
    except ValueError:
        return False
    return entered <= date.today()


# ----- Saving and loading -----

def load_reports():
    """Read all reports from the JSON file. Returns an empty list if there is no file yet."""
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_reports(reports):
    """Write all reports to the JSON file."""
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(reports, file, indent=2)


def make_new_id(reports, kind):
    """Create the next ID. Lost items use L101, L102, ... found items use F101, F102, ..."""
    prefix = "L" if kind == "lost" else "F"
    count = 0
    for report in reports:
        if report["type"] == kind:
            count += 1
    return prefix + str(101 + count)


def find_report(reports, report_id):
    """Return the report with this ID, or None if it does not exist."""
    for report in reports:
        if report["id"] == report_id.upper():
            return report
    return None


# ----- Matching -----

def score_match(lost, found):
    """Compare one lost report and one found report.
    Returns a score from 0 to 100 and a few details about the match.
    """
    score = 0

    # Category must be the same: 40 points
    same_category = lost["category"] == found["category"]
    if same_category:
        score += 40

    # Same location: 25 points
    same_location = clean_text(lost["location"]) == clean_text(found["location"])
    if same_location:
        score += 25

    # Shared keywords: up to 25 points
    lost_words = get_keywords(lost["description"])
    found_words = get_keywords(found["description"])
    shared = count_shared_keywords(lost_words, found_words)
    biggest_list = max(len(lost_words), len(found_words))
    if biggest_list > 0:
        keyword_score = shared / biggest_list  # a number between 0 and 1
        score += round(keyword_score * 25)
    else:
        keyword_score = 0

    # Dates within 3 days of each other: 10 points
    lost_day = datetime.strptime(lost["date"], "%Y-%m-%d").date()
    found_day = datetime.strptime(found["date"], "%Y-%m-%d").date()
    if abs((lost_day - found_day).days) <= 3:
        score += 10

    # Describe the keyword match in plain words
    if keyword_score >= 0.8:
        keyword_label = "Strong"
    elif keyword_score >= 0.3:
        keyword_label = "Partial"
    else:
        keyword_label = "None"

    return {
        "score": score,
        "same_category": same_category,
        "same_location": same_location,
        "keyword_label": keyword_label,
    }


def find_possible_matches(reports, lost_id):
    """Compare one open lost report with all open found reports.
    Returns a list of matches, best score first.
    """
    lost = find_report(reports, lost_id)
    if lost is None or lost["type"] != "lost":
        print("No lost report with that ID.")
        return []
    if lost["status"] != "Open":
        print("That report is already " + lost["status"] + ".")
        return []

    matches = []
    for report in reports:
        if report["type"] == "found" and report["status"] == "Open":
            details = score_match(lost, report)
            if details["score"] >= 30:  # ignore very weak matches
                matches.append((report, details))

    # Sort by score, highest first
    matches.sort(key=lambda pair: pair[1]["score"], reverse=True)
    return matches


# ----- Showing information -----

def show_match(lost, found, details):
    """Print one match in a clear format."""
    print()
    print("POSSIBLE MATCH FOUND")
    print("Lost Report:    " + lost["id"])
    print("Found Report:   " + found["id"])
    print("Category:       " + found["category"])
    print("Location Match: " + ("Yes" if details["same_location"] else "No"))
    print("Keyword Match:  " + details["keyword_label"])
    print("Confidence:     " + str(details["score"]) + "%")
    if details["score"] >= 50:
        print("Status:         Review Required")
    else:
        print("Status:         Low Confidence")
    print("Note: This is only a suggestion. Verify ownership first.")


def show_report(report):
    """Print one report on one line."""
    print(report["id"], "|", report["type"], "|", report["category"], "|",
          report["date"], "|", report["location"], "|", report["description"],
          "|", report["status"])


# ----- Asking the user for input -----

def ask_text(question):
    """Keep asking until the user types something."""
    while True:
        answer = input(question).strip()
        if answer != "":
            return answer
        print("Please type something.")


def ask_category():
    """Show the category list and let the user pick a number."""
    print("Categories:")
    for number in range(len(CATEGORIES)):
        print("  " + str(number + 1) + ". " + CATEGORIES[number])
    while True:
        choice = input("Pick a number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):
            return CATEGORIES[int(choice) - 1]
        print("Please enter a number from the list.")


def ask_date():
    """Keep asking until the user types a valid date."""
    while True:
        text = ask_text("Date (YYYY-MM-DD): ")
        if is_valid_date(text):
            return text
        print("That is not a valid date, or it is in the future.")


# ----- Menu actions -----

def add_report(reports, kind):
    """Ask for the details of a lost or found item and save it."""
    print()
    print("--- Add " + kind + " item ---")
    category = ask_category()
    description = ask_text("Description: ")
    location = ask_text("Location: ")
    date_text = ask_date()

    report = {
        "id": make_new_id(reports, kind),
        "type": kind,
        "category": category,
        "description": clean_text(description),
        "location": clean_text(location),
        "date": date_text,
        "status": "Open",
    }
    reports.append(report)
    save_reports(reports)
    print("Saved as " + report["id"] + ".")


def search_reports(reports):
    """Find open reports by category or location."""
    print()
    print("Search by: 1. Category   2. Location")
    choice = input("Pick 1 or 2: ").strip()

    results = []
    if choice == "1":
        category = ask_category()
        for report in reports:
            if report["category"] == category and report["status"] == "Open":
                results.append(report)
    elif choice == "2":
        place = clean_text(ask_text("Location: "))
        for report in reports:
            if place in report["location"] and report["status"] == "Open":
                results.append(report)
    else:
        print("Please pick 1 or 2.")
        return

    if len(results) == 0:
        print("No matching open reports.")
    for report in results:
        show_report(report)


def suggest_matches(reports):
    """Ask for a lost ID and show possible matches."""
    lost_id = ask_text("Lost report ID (for example L101): ")
    lost = find_report(reports, lost_id)
    matches = find_possible_matches(reports, lost_id)
    if not matches:
        print("No possible matches found.")
        return
    for found, details in matches:
        show_match(lost, found, details)


def change_status(reports):
    """Change a report to Open, Matched, or Returned."""
    report_id = ask_text("Report ID: ")
    report = find_report(reports, report_id)
    if report is None:
        print("No report with that ID.")
        return

    print("Choose a status: 1. Open  2. Matched  3. Returned")
    choice = input("Pick 1, 2, or 3: ").strip()
    if choice in ["1", "2", "3"]:
        report["status"] = STATUSES[int(choice) - 1]
        save_reports(reports)
        print(report["id"] + " is now " + report["status"] + ".")
    else:
        print("Please pick 1, 2, or 3.")


def show_open_reports(reports):
    """Print all reports that are still open."""
    open_reports = [report for report in reports if report["status"] == "Open"]
    if len(open_reports) == 0:
        print("There are no open reports.")
    for report in open_reports:
        show_report(report)


# ----- Main program -----

def main():
    reports = load_reports()

    while True:
        print()
        print("=== Lost & Found Matcher ===")
        print("1. Add lost item")
        print("2. Add found item")
        print("3. Search")
        print("4. Suggest matches for a lost item")
        print("5. Change status")
        print("6. Show all open reports")
        print("0. Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_report(reports, "lost")
        elif choice == "2":
            add_report(reports, "found")
        elif choice == "3":
            search_reports(reports)
        elif choice == "4":
            suggest_matches(reports)
        elif choice == "5":
            change_status(reports)
        elif choice == "6":
            show_open_reports(reports)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("That option is not on the menu.")


if __name__ == "__main__":
    main()