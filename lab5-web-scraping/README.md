# Lab 5 — Data Wrangling: Documents & Web Scraping

**Module:** SEDS (Software Engineering for Data Science) · ESI Sidi Bel Abbès

## Overview

End-to-end text and web data collection pipeline: cleaning text documents,
scraping static pages with `requests`/`BeautifulSoup`, automating dynamic
pages and form interactions with **Selenium**, performing text analysis, and
collecting structured data from a JSON API.

## Challenges solved (10)

| Stage | Challenges | What was done |
|---|---|---|
| Text parsing & cleaning | 1–2 | Tokenised and normalised text with `string`, `nltk`, `collections.Counter`; parsed the 2020 U.S. Cybersecurity & Privacy Annual Report `.docx` (paragraphs + tables) with `python-docx`; produced frequency tables and plots |
| Static web scraping | 3–5 | Fetched HTML with `requests`/`urllib`, parsed with BeautifulSoup + `lxml`; extracted data-science text from several sites and Goodreads quotes (quote, author, book, tags, likes) with pagination-safe error handling; analysed top authors/tags |
| Dynamic scraping (Selenium) | 6–9 | Drove headless Chrome via Selenium: navigation on python.org, paginated scraping of books.toscrape.com, login and form automation on quotes.toscrape.com, then multi-page quote + author-profile scraping with explicit waits and missing-field handling |
| API / JSON | 10 | Queried a public JSON API, normalised nested JSON and built a pandas DataFrame |
| Analysis | all | Frequency analysis, lexical diversity, aggregations, `explode` + `groupby`, matplotlib dashboards |

## Files

| Path | Description |
|---|---|
| `SEDS_Lab5_SOLVED.ipynb` | Fully solved notebook with explanations and outputs |
| `SEDS_Lab5.ipynb` | Original lab notebook |
| `TP5_Explanation.md` | Complete explanation of every library, method and function used |
| `TP5_Explanation.pdf` | Printable version of the explanation |
| `data/2020_Cybersecurity_and_Privacy_Annual_Re.docx` | Source document for Challenge 2 |
| `figures/` | Images used in the notebook |
| `SEDS_Lecture_05.pdf` | Lecture 5 slides |

## How to run

```bash
pip install jupyter pandas numpy matplotlib nltk beautifulsoup4 lxml python-docx selenium webdriver-manager requests
jupyter notebook SEDS_Lab5_SOLVED.ipynb   # run from this folder
```

Notes: Challenges 2–10 need internet access; Selenium challenges need Chrome
(or adjust the browser options). Static scraping uses `time.sleep` and error
handling so one failing site does not stop the notebook.

## Skills

- Text preprocessing and tokenisation with NLTK
- Static and dynamic web scraping with robust locators/waits
- Document parsing (`.docx`) and API consumption
- Turning unstructured web data into clean pandas DataFrames
