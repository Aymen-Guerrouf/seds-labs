# Lab 5 – Explanation of the methods, libraries and functions used

## 1. Pipeline overview

| Stage | Challenges | Tools |
|---|---|---|
| Text parsing & cleaning | 1, 2 | `string`, `nltk`, `collections.Counter`, `python-docx` |
| Static scraping | 3, 4, 5 | `urllib`/`requests`, `BeautifulSoup`, `lxml` |
| Dynamic scraping | 6, 7, 8, 9 | `selenium` WebDriver |
| API / JSON | 10 | `requests`, `pandas.json_normalize` / `DataFrame` |
| Analysis & plots | all | `pandas`, `matplotlib` |

---

## 2. Text processing (Challenges 1-2, reused everywhere)

**Checklist:** read → lowercase → strip punctuation → tokenize → remove stop words → count → visualise.

| Function | What it does | Why |
|---|---|---|
| `str.lower()` | lowercases | "Data" and "data" must count as one word |
| `string.punctuation` | string of all ASCII punctuation | list of characters to remove |
| `str.maketrans(from, to)` + `str.translate()` | builds/applies a char-mapping table | fastest way to replace punctuation by spaces (replacing by space, not "", keeps `decision-making` as two words) |
| `nltk.download(...)` | downloads corpora/models | `punkt`/`punkt_tab` = tokenizer models, `stopwords` = word lists |
| `word_tokenize(text)` | splits text into tokens (words) | smarter than `split()` (handles contractions, symbols) |
| `sent_tokenize(text)` | splits text into sentences | sentence count |
| `stopwords.words('english')` | list of very common words (the, of, is…) | they carry no meaning, would dominate the counts |
| `token.isalpha()` | True if only letters | drops numbers and leftover symbols |
| `len(t) >= min_len` | length filter | drops fragments like "s" or "ai" noise |
| `Counter(tokens)` | dict-like word → frequency | `.most_common(n)` gives the top n pairs |
| lexical diversity = unique / total | vocabulary richness | basic text statistic |

My helper functions:
- `clean_tokens(raw, min_len, extra_stop)` – the full cleaning chain, returns a token list. `extra_stop` adds domain-specific stop words (e.g. "edit", "wikipedia").
- `plot_top_words(tokens, n, title, color)` – builds a DataFrame from `Counter.most_common`, draws a horizontal bar chart (`DataFrame.plot.barh`), `invert_yaxis()` puts the most frequent word on top, returns the table.

**Reading a .docx (Challenge 2):** `docx.Document(path)` opens the file; `doc.paragraphs` is a list of paragraph objects (`.text` is the content); `doc.tables → table.rows → row.cells` gives text inside tables. Join everything into one string, then use the same pipeline.

---

## 3. Static web scraping (Challenges 3-5)

Static page = the HTML sent by the server already contains the data.

| Function | Role |
|---|---|
| `urllib.request.Request(url, headers=...)` + `urlopen(req).read().decode('utf-8')` | download page bytes → string. The **User-Agent header** makes the request look like a browser (Wikipedia/Goodreads reject default Python agents) |
| `requests.get(url, headers, timeout)` | same thing, simpler API. `timeout` avoids hanging forever |
| `response.raise_for_status()` | raises on HTTP 4xx/5xx |
| `requests.exceptions.RequestException` | base class to catch network errors (heavy.ai fails with an SSL error – the loop skips it instead of crashing) |
| `BeautifulSoup(html, 'lxml')` | parses HTML into a tree; `lxml` is the fast parser |
| `soup.find_all('a', href=True)` | all anchors that have an `href` attribute |
| `soup.find_all('div', {'class': 'quote'})` | all elements with a given tag and CSS class |
| `soup.find(...)` | first match only (or `None`) |
| `tag.get_text(strip=True)` / `.text` | text inside an element, optionally trimmed |
| `tag.contents[0]` | first child node – used to get the quote text before the `<br>` and author |
| `re.compile('quote_book_link')` as `id=` | match ids by regex (ids are `quote_book_link_<number>`) |
| `re.search(r'\d+', s).group()` | extracts the number from "17093 likes" |
| `time.sleep(1)` | polite delay between requests |

**Goodreads (Challenge 5):** for each `div.quote` I extract quote (first text node of `quoteText`), author and book (`span.authorOrTitle`), tags (`div.greyText a`), likes (`div.right`). Rows are appended as dicts → `pd.DataFrame(rows)`.

**Analyses:**
- `df['col'].value_counts()` – frequency of categories (authors).
- `df.explode('tags')` – one row per tag (tags are lists), needed to aggregate by tag.
- `df.groupby('author')['likes'].sum().nlargest(10)` – total likes per group, top 10; shown with `barh` (horizontal bars suit long category names and rankings).
- `plt.subplots(rows, cols)` – grid of charts (per-author word frequencies).

---

## 4. Dynamic scraping with Selenium (Challenges 6-9)

Requests only gets the initial HTML; JavaScript-generated content is missing. Selenium drives a real Chrome.

| Element | Meaning |
|---|---|
| `Service(ChromeDriverManager().install())` | downloads/locates the matching chromedriver automatically |
| `webdriver.Chrome(service=..., options=...)` | starts the browser session |
| `ChromeOptions().add_argument('--headless=new')` | run without a visible window (faster, works on servers) |
| `driver.get(url)` | open a URL |
| `driver.current_url`, `driver.title` | where we are |
| `driver.back()` | browser history back |
| `driver.save_screenshot(path)` | capture the page |
| `driver.quit()` | close browser, free resources |

**Locators** – `driver.find_element(By.X, value)` (first match, raises `NoSuchElementException`) and `find_elements` (list, empty if none):

| `By.` | Finds by |
|---|---|
| `ID` | unique id (`id-search-field`) |
| `CLASS_NAME` | one CSS class |
| `TAG_NAME` | tag |
| `LINK_TEXT` / `PARTIAL_LINK_TEXT` | exact / partial anchor text |
| `CSS_SELECTOR` | CSS selector (`li.next a`, `span[id^='quote_book_link'] a`) |
| `XPATH` | path expression (`//ul[@role='menubar']//a[normalize-space()='About']`) |

**Element actions/attributes:** `.click()`, `.send_keys(text)`, `.clear()`, `.text`, `.get_attribute('href')`. A locator can be called on an element (`q.find_element(...)`) to search only inside it.

**Waiting:** `WebDriverWait(driver, 10).until(EC.element_to_be_clickable(...))` / `EC.presence_of_element_located(...)` – explicit wait: polls until the condition is true (max 10 s) instead of failing because the page isn't loaded yet.

**Pagination pattern (Challenges 7, 9):** loop → scrape current page → try to click "next" → on `NoSuchElementException` (no next button) `break`.

**Challenge 9 specifics:**
- Pass 1: collect all quotes + the author's *about* URL across pages.
- Pass 2: visit each *unique* author URL once (set comprehension → no repeated visits) and scrape birth date, birth place, bio.
- `safe_text()` helper wraps `find_element` in `try/except NoSuchElementException` and returns `None` → error handling for missing author info.
- `country = place.split(',')[-1].strip()` – the country is the last comma-separated part of the birth place.
- Merge: `{**quote_dict, **author_dict}` builds one row per quote → `pd.DataFrame`.
- Stats: `df['quote'].str.len().mean()` (average length), `.str.split().str.len()` (words), `df.isna().sum()` (missing values).

---

## 5. JSON API (Challenge 10)

- API = server returns structured data (JSON) instead of HTML – no parsing of markup needed.
- `requests.get(url, params={...})` builds the query string; `response.json()` converts JSON → Python dict/list.
- Used **Open-Meteo** (free, no key): hourly temperature, humidity and wind for Sidi Bel Abbès.
- `pd.DataFrame(data['hourly'])` – dict of equal-length lists → table (`pd.json_normalize` is the alternative for nested records, as in the MISO example).
- `pd.to_datetime` – string → datetime64 type.
- `DataFrame.rename(columns=...)` – clearer column names.
- Validation: `df.isna().sum()` (missing), `df.dtypes` (types), `Series.between(0, 100).all()` (range check), `is_monotonic_increasing` (ordered timestamps), `assert` (fail loudly if a check breaks), `df.describe()` (summary stats).
- Error handling: `try / except requests.exceptions.RequestException`.

---

## 6. Static vs dynamic vs API – which to choose

1. API available → use it (stable, clean, fastest).
2. Data in the HTML source → `requests` + `BeautifulSoup`.
3. Data built by JavaScript, needs clicks, login or forms → Selenium (slowest).

Always respect `robots.txt`, terms of service, and add delays.
