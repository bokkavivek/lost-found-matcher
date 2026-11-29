# Lost & Found Matcher

A command-line tool, written in Python, that records lost and found item reports and suggests possible matches between them. It scores each suggestion on category, location, and description keywords.

A match is only a suggestion. It is not proof of ownership, so always verify before returning an item.

## Features

- Register lost and found items with an ID, category, description, location, and date
- Validate required fields, category, date format, and that the date is not in the future
- Store contact references as codes only; emails and phone numbers are rejected
- Search open reports by category and/or location (location matching is fuzzy)
- Suggest possible matches with a confidence score from 0 to 100%
- Mark reports as Open, Matched, or Returned
- Show all open reports
- Save all data to a JSON file

## Requirements

- Python 3.8 or newer
- No third-party packages; the project uses only the standard library

## Getting Started

1. Clone or download the project and move into its folder.
2. Run the program:

   ```bash
   python lost_found_matcher.py
   ```

3. A data file, `lost_found_data.json`, is created automatically in the current folder the first time you save a report.

## Usage

The program shows a menu:

```
=== Lost & Found Matcher ===
1. Register lost item
2. Register found item
3. Search items
4. Suggest matches for a lost item
5. Update status (Open/Matched/Returned)
6. Show all open reports
0. Exit
```

### Example workflow

1. Choose **1** and register a lost item:
   - Category: Electronics
   - Description: Black wireless earbuds
   - Location: Metro Station
   - Date: 2026-09-15
   - Contact reference: `USR-4821` (optional)
2. Choose **2** and register the found item:
   - Category: Electronics
   - Description: Black wireless earbuds case
   - Location: Metro Station
   - Date: 2026-09-15
3. Choose **4** and enter the lost report ID (for example, `L101`) to see suggestions.

Example output:

```
POSSIBLE MATCH FOUND
Lost Report: L101
Found Report: F205
Category: Electronics
Location Match: Yes
Keyword Match: Partial
Date Gap: 0 day(s)
Confidence: 94%
Status: Review Required
Note: This is a suggestion only. Verify ownership before returning any item.
```

## How Matching Works

Each lost report is compared with every open found report. The score is out of 100:

| Criterion | Points | Rule |
|---|---|---|
| Category | 40 | Exact category match |
| Location | 25 | Full match, substring match, or text similarity of at least 0.80 |
| Keywords | up to 25 | Share of keywords matched, scaled to 25 points |
| Date | 10 | Reports are within 3 days of each other |

Keyword matching uses these steps:

1. Text is lowercased and whitespace is collapsed.
2. Stopwords such as "the" and "with" are removed.
3. Simple plurals are reduced (for example, "earbuds" becomes "earbud").
4. Each keyword is compared with the other report's keywords. A word matches if it is identical or has a similarity of at least 0.85, which allows for small typos.

Keyword labels are "Strong" (similarity of 0.8 or more), "Partial" (0.3 or more), or "None."

Scores of 50% or higher are marked **Review Required**. Lower scores are marked **Low Confidence**. Suggestions below 30% are hidden.

## Data Format

Reports are stored as a JSON list in `lost_found_data.json`:

```json
[
  {
    "id": "L101",
    "type": "lost",
    "category": "Electronics",
    "description": "black wireless earbuds",
    "location": "metro station",
    "date": "2026-09-15",
    "contact_ref": "USR-4821",
    "status": "Open"
  }
]
```

- `id`: `L` for lost reports and `F` for found reports, followed by a number
- `status`: `Open`, `Matched`, or `Returned`
- `contact_ref`: optional code that identifies the reporter without exposing personal details

## Configuration

These constants are at the top of `lost_found_matcher.py`:

| Constant | Default | Purpose |
|---|---|---|
| `DATA_FILE` | `lost_found_data.json` | Where reports are saved |
| `CATEGORIES` | Electronics, Bags, Wallet, Keys, Clothing, Documents, Jewelry, Pets, Other | Allowed categories |
| `FUZZY_THRESHOLD` | 0.85 | Word similarity needed for a keyword match |
| `LOCATION_THRESHOLD` | 0.80 | Text similarity needed for a location match |
| `DATE_WINDOW_DAYS` | 3 | Maximum day gap that earns date points |
| `SUGGEST_MIN_SCORE` | 30 | Lowest score shown as a suggestion |
| `REVIEW_MIN_SCORE` | 50 | Score at which a match is marked "Review Required" |

## Project Structure

```
lost-found-matcher/
├── main.py   # Main program
├── lost_found_data.json    # Created on first save
└── README.md
```

## Limitations

- Data is stored in a single local JSON file, so the tool is for one user or one desk, not concurrent use.
- Keyword matching is based on word similarity, not meaning. "Headphones" and "earbuds" will not match.
- Contact references are not verified. Your organization should decide how they are issued and used.

## Possible Extensions

- Add tests for the matching functions
- Replace the JSON file with SQLite for larger data sets
- Add a web interface with FastAPI
- Use embeddings for semantic matching of descriptions