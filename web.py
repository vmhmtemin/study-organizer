# web.py - web monitoring (Week 4-5 slides): Acquire -> Structure -> Compare -> Act
#
#   python cli.py monitor                   read announcements from the GitHub API
#   python cli.py monitor --source sample   saved API response, no network
#   python cli.py monitor --source html     saved HTML page, parsed with Beautiful Soup
#   python cli.py watch --every 60          scheduled scan every 60 minutes
#
# Announcements are the milestones of our own repository: each one has a title,
# a due date and a link. GitHub publishes them through its documented REST API.
import json
import os
import time
import unicodedata
from datetime import datetime, UTC
from time import perf_counter
from urllib.parse import urlencode, urljoin

import requests                     # pip install requests
from bs4 import BeautifulSoup       # pip install beautifulsoup4

from materials import COURSES, find_course
from priority import days_left, to_istanbul
from storage import save_tasks
from tasks import check_task, check_title, new_task

API_URL = "https://api.github.com/repos/vmhmtemin/study-organizer/milestones"
REPO_PAGE = "https://github.com/vmhmtemin/study-organizer/"
ALLOWED_HOST = REPO_PAGE                      # a record link must start with this
PER_PAGE = 10                                 # records per API page
MAX_PAGES = 5                                 # request limit for the chain of pages
ATTEMPTS = 3                                  # retry budget: waits of 1 s, then 2 s
STATE_FILE = "monitor_state.json"             # what the last good scan saw
LOG_FILE = "monitor_log.json"                 # what every scan did (also failed ones)


def api_page(number):
    """Address of one API page. urlencode builds the query: no string concatenation."""
    query = urlencode({"state": "open", "per_page": PER_PAGE, "page": number})
    return API_URL + "?" + query


SOURCES = {                                   # short names for --source
    "api": api_page(1),                       # documented JSON API (first choice)
    "sample": "sample",                       # saved API response: no website is contacted
    "html": "sample.html",                    # saved HTML page: no website is contacted
}

# A saved API response in GitHub's milestone format (two pages).
SAMPLE_PAGES = {
    "sample": {
        "items": [
            {"number": 1, "title": "  Python   Study Night  ", "html_url": "milestone/1", "due_on": "2027-01-08T16:00:00Z"},
            {"number": 2, "title": "DSA Workshop", "html_url": "milestone/2", "due_on": "2027-01-12T12:00:00Z"},
        ],
        "next": "sample-page2",
    },
    "sample-page2": {
        "items": [
            {"number": 2, "title": "DSA Workshop", "html_url": "milestone/2", "due_on": "2027-01-12T12:00:00Z"},
            {"number": 3, "title": "Differential Equations Review Session", "html_url": "milestone/3", "due_on": "2027-01-15T09:00:00Z"},
            {"number": 4, "title": "Python Pizza Night", "html_url": "https://other.example/x", "due_on": "2027-01-10T15:00:00Z"},
            {"number": 5, "title": "Algorithm Review", "html_url": "milestone/5", "due_on": None},
        ],
    },
}

# The same kind of facts inside a saved HTML page (Week 4, slide 11).
SAMPLE_HTML = """
<nav><a href="/">Home</a></nav>
<main id="events">
  <h1>Campus opportunities</h1>
  <article class="notice" data-id="1">
    <h2>  Python   Study Night  </h2>
    <time datetime="2027-01-08T16:00:00+00:00">8 Jan, 19:00</time>
    <a href="milestone/1">View details</a>
  </article>
  <article class="notice" data-id="3">
    <h2>Differential Equations Review Session</h2>
    <time datetime="2027-01-15T09:00:00+00:00">15 Jan, 12:00</time>
    <a href="milestone/3">View details</a>
  </article>
</main>
"""


# ---- time helpers: keep the UTC instant, show Istanbul time ----

def show_time(deadline):
    """'2027-01-08T16:00:00+00:00' -> '08 Jan, 19:00' (Istanbul time)."""
    try:
        return to_istanbul(datetime.fromisoformat(deadline)).strftime("%d %b, %H:%M")
    except ValueError:
        return "unknown time"


def istanbul_date(deadline):
    """The day we store in tasks ("" if the text cannot be read)."""
    try:
        return to_istanbul(datetime.fromisoformat(deadline)).strftime("%Y-%m-%d")
    except ValueError:
        return ""


# ---- 1. ACQUIRE: one HTTP request with timeout, status checks and a retry budget ----

def auth_headers():
    """GitHub allows more requests with a token. The token stays out of the code."""
    token = os.environ.get("GITHUB_TOKEN", "")
    if token == "":
        return {}
    return {"Authorization": f"Bearer {token}"}


def fetch(url):
    """Returns (text, ""), or ("", problem). Retries only temporary failures."""
    problem = ""
    for attempt in range(1, ATTEMPTS + 1):
        wait = attempt                                   # 1 s, then 2 s (backoff)
        try:
            r = requests.get(url, headers=auth_headers(), timeout=5)   # never wait forever
        except (requests.ConnectionError, requests.Timeout) as error:
            problem = "no reply from the server"                    # temporary: retry
        else:
            if r.status_code == 200:
                return r.text, ""
            if r.status_code == 403 and r.headers.get("X-RateLimit-Remaining") == "0":
                return "", "API request limit reached (403): try again later"
            if r.status_code in (401, 403):
                return "", f"access denied ({r.status_code}): stop and check permission"
            if r.status_code == 404:
                return "", "page not found (404)"
            if r.status_code == 429:                                 # too many requests
                problem = "too many requests (429)"
                retry_after = r.headers.get("Retry-After", "")
                if retry_after.isdigit():
                    wait = min(int(retry_after), 30)
            elif r.status_code >= 500:
                problem = f"server error ({r.status_code})"         # temporary: retry
            else:
                return "", f"unexpected status {r.status_code}"
        if attempt < ATTEMPTS:
            print(f"  {problem}, retrying in {wait} s ({attempt}/{ATTEMPTS})")
            time.sleep(wait)
    return "", f"{problem} after {ATTEMPTS} attempts"


# ---- 2. STRUCTURE: JSON or HTML -> the same list of raw records ----

def from_milestone(item):
    """One GitHub milestone -> our record fields (id, title, url, deadline)."""
    if not isinstance(item, dict):
        return item                               # clean_record will reject it
    record = {}
    for ours, theirs in [("id", "number"), ("title", "title"),
                         ("url", "html_url"), ("deadline", "due_on")]:
        if theirs in item:
            record[ours] = item[theirs]
    return record


def parse_api(text, number):
    """API page text -> (items, next page address, problem)."""
    try:
        data = json.loads(text)                   # a JSON array becomes a Python list
    except ValueError:
        return [], "", "the response is not valid JSON"
    if not isinstance(data, list):
        return [], "", "the response is not a list of milestones"
    next_page = ""
    if len(data) == PER_PAGE:                     # a full page: there may be more
        next_page = api_page(number + 1)
    items = []
    for item in data:
        items.append(from_milestone(item))
    return items, next_page, ""


def parse_json_file(text):
    """Our own saved JSON file: {"items": [...], "next": "..."}."""
    try:
        data = json.loads(text)
        items = data["items"]                     # read the path one container at a time
    except ValueError:
        return [], "", "the file is not valid JSON"
    except (KeyError, TypeError):
        return [], "", "the file has no 'items' list"
    return items, data.get("next", ""), ""


def parse_html(text):
    """HTML page -> (items, next link, problem). Same record fields as the API."""
    soup = BeautifulSoup(text, "html.parser")
    if soup.select_one("main#events") is None:   # zero cards could also mean a redesign
        return [], "", "page structure changed: main#events not found"
    items = []
    for card in soup.select("main#events article.notice"):
        title = card.select_one("h2")
        when = card.select_one("time[datetime]")
        link = card.select_one("a[href]")
        items.append({
            "id": card.get("data-id", ""),
            "title": title.get_text() if title else "",
            "deadline": when["datetime"] if when else "",
            "url": link["href"] if link else "",        # the href, not the words "View details"
        })
    next_link = soup.select_one('a[rel="next"]')
    return items, next_link["href"] if next_link else "", ""


def read_page(source, number):
    """One page from the API, a saved sample or a local file -> (items, next, problem)."""
    if source in SAMPLE_PAGES:
        page = SAMPLE_PAGES[source]
        items = []
        for item in page["items"]:
            items.append(from_milestone(item))
        return items, page.get("next", ""), ""
    if source == "sample.html":
        return parse_html(SAMPLE_HTML)
    if source.startswith("http"):
        text, problem = fetch(source)
        if problem != "":
            return [], "", problem
        return parse_api(text, number)
    try:
        with open(source, encoding="utf-8") as file:
            text = file.read()
    except FileNotFoundError:
        return [], "", f"source '{source}' was not found"
    if source.endswith(".html"):
        return parse_html(text)
    return parse_json_file(text)


def read_pages(first):
    """Follows 'next' links. Returns (raw records by id, rejected, pages read, problem)."""
    by_id = {}                    # key = ID, value = whole record: a repeated ID is kept once
    rejected = []
    visited = []                  # remembered links: a repeated link would be a loop
    page = first
    while page != "":
        if page in visited:
            print("Stopped: the next page link repeats:", page)
            break
        if len(visited) >= MAX_PAGES:
            print("Stopped: request limit reached.")
            break
        visited.append(page)
        items, next_page, problem = read_page(page, len(visited))
        if problem != "":
            return {}, [], len(visited), problem   # one failed page = the whole scan failed
        if not isinstance(items, list):
            return {}, [], len(visited), "'items' is not a list"
        for raw in items:
            if isinstance(raw, dict) and "id" in raw:
                by_id[str(raw["id"]).strip()] = raw     # same ID again replaces the old copy
            else:
                rejected.append("missing field 'id'  <- " + str(raw)[:50])
        page = next_page
    return by_id, rejected, len(visited), ""


def clean_record(raw):
    """Returns (record, "") or (None, problem). A bad record is never repaired by guessing."""
    for field in ["id", "title", "url", "deadline"]:
        if field not in raw:
            return None, f"missing field '{field}'"
    record_id = str(raw["id"]).strip()
    if record_id == "" or "|" in record_id:
        return None, "id is empty or contains |"
    title = unicodedata.normalize("NFC", " ".join(str(raw["title"]).split()))  # strip + split + join
    if title == "":
        return None, "title is empty"
    url = urljoin(REPO_PAGE, str(raw["url"]).strip())   # relative link + base URL
    if not url.startswith(ALLOWED_HOST):              # allowed scheme (https) and host
        return None, "link is not on the allowed host"
    if raw["deadline"] is None:
        return None, "no deadline given (unknown, not guessed)"
    deadline = str(raw["deadline"]).strip()
    try:
        moment = datetime.fromisoformat(deadline)
    except ValueError:
        return None, f"deadline '{deadline[:25]}' cannot be read"
    if moment.utcoffset() is None:
        return None, "deadline needs an explicit UTC offset"
    return {"id": record_id, "title": title, "url": url, "deadline": deadline}, ""


# ---- 3. COMPARE: saved state (JSON) against the current scan ----

def load_json(filename, empty):
    try:
        with open(filename, encoding="utf-8") as file:
            return json.loads(file.read())     # JSON text becomes Python values
    except FileNotFoundError:
        return empty                           # first run: nothing was saved yet
    except ValueError:
        print(f"Warning: {filename} is damaged; starting from empty state.")
        return empty


def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as file:
        file.write(json.dumps(data, indent=2))  # Python values become JSON text


def find_events(records, saved):
    """Compares each record with what we saw before.
    Returns (kind, record, old value): ("new", r, ""), ("renamed", r, old title), ("changed", r, old deadline)."""
    events = []
    for record_id in records:
        record = records[record_id]
        if record_id not in saved:
            events.append(("new", record, ""))
        else:
            if saved[record_id]["title"] != record["title"]:      # same ID = same announcement
                events.append(("renamed", record, saved[record_id]["title"]))
            if saved[record_id]["deadline"] != record["deadline"]:
                events.append(("changed", record, saved[record_id]["deadline"]))
        # same title and deadline again: no event, no news for the student
    return events


def rename_task(tasks, record, old_title):
    """The announcement got a new title: update our task instead of making a second one."""
    if check_title(record["title"]) != "":
        return False
    for task in tasks:
        if task["title"] == old_title:
            task["title"] = record["title"]
            return True
    return False


def move_task_deadline(tasks, record):
    """Moves the deadline of the task we already have. True if a task changed."""
    deadline = istanbul_date(record["deadline"])
    for task in tasks:
        if task["title"] == record["title"] and task["deadline"] != deadline and not task["done"]:
            task["deadline"] = deadline
            return True
    return False


def add_task_for(record, tasks):
    """Adds a relevant, upcoming announcement as a task. True if tasks changed."""
    course = find_course(record["title"])              # the same keyword rule as study files
    if course == "unsorted":
        return False                                   # not one of our courses: not relevant
    deadline = istanbul_date(record["deadline"])
    if days_left(deadline) < 0:
        return False                                   # the deadline has already passed
    for task in tasks:
        if task["title"] == record["title"] and task["course"] == course:
            return False                               # we already have this task
    if check_task(record["title"], course, deadline, "medium") != "":
        return False
    tasks.append(new_task(record["title"], course, deadline, "medium", ""))
    return True


# ---- 4. ACT: a useful message, sent once, with the result recorded ----

def build_message(kind, record, old_deadline):
    """A message for the student: what changed, until when, and where to act."""
    course = find_course(record["title"])
    name = COURSES.get(course, "Campus")
    if kind == "new":
        title = "New announcement"
        body = f"{record['title']} ({name}). Deadline: {show_time(record['deadline'])} Istanbul."
    else:
        title = "Deadline changed"
        body = (f"{record['title']} ({name}): {show_time(old_deadline)} -> "
                f"{show_time(record['deadline'])} Istanbul.")
    return title, body + " Open: " + record["url"]


def send(title, body):
    """Publishes to an ntfy topic if STUDY_NTFY_URL is set. Returns the result as text."""
    topic_url = os.environ.get("STUDY_NTFY_URL", "")       # secrets stay out of the code
    if topic_url == "":
        return "shown here only (STUDY_NTFY_URL is not set)"
    headers = {"Title": title}
    token = os.environ.get("STUDY_NTFY_TOKEN", "")
    if token != "":
        headers["Authorization"] = f"Bearer {token}"
    try:
        r = requests.post(topic_url, data=body.encode("utf-8"), headers=headers, timeout=10)
        r.raise_for_status()
    except requests.HTTPError:
        return f"FAILED: the service answered {r.status_code}"     # e.g. 401/403: check the token
    except requests.RequestException:
        return "FAILED: could not reach the notification service"  # visible, never labelled as sent
    return "sent"                                           # accepted, not proof it was read


# ---- one scan: acquire -> structure -> compare -> act ----

def run_monitor(source, tasks):
    """One bounded scan. Returns True if it finished, False if it failed."""
    source = SOURCES.get(source, source)       # "api", "sample", "html" or your own source
    start = perf_counter()                                  # stopwatch: elapsed = now - start
    entry = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "source": source}
    log = load_json(LOG_FILE, [])

    raws, rejected, pages, problem = read_pages(source)
    if problem != "":
        print("Scan failed:", problem)
        print("Nothing was changed. The last good state is kept.")  # failure is not "0 items"
        entry["result"] = "failed: " + problem
        save_json(LOG_FILE, (log + [entry])[-50:])
        return False

    records = {}
    for record_id in raws:
        raw = raws[record_id]
        record, why = clean_record(raw)
        if record is None:
            rejected.append(why + "  <- " + str(raw)[:50])
        else:
            records[record["id"]] = record

    state = load_json(STATE_FILE, {"records": {}, "notified": [], "pending": []})
    events = find_events(records, state["records"])
    tasks_changed = False
    results = []

    waiting = state.get("pending", [])                      # messages that failed last time
    state["pending"] = []
    for message in waiting:
        outcome = send(message["title"], message["body"])
        print("Retrying an unsent notification:", outcome)
        results.append(message["key"] + " -> " + outcome)
        if outcome.startswith("FAILED"):
            state["pending"].append(message)                # still failing: keep it for later
        else:
            state["notified"].append(message["key"])

    for kind, record, old in events:
        if kind == "changed" and move_task_deadline(tasks, record):
            tasks_changed = True
        if kind == "new" and add_task_for(record, tasks):
            tasks_changed = True
        if kind == "renamed":
            if rename_task(tasks, record, old):
                tasks_changed = True
                print(f"Task renamed: {old} -> {record['title']}")
            continue                                          # a new title alone is not an alert
        if find_course(record["title"]) == "unsorted":
            continue                                        # remembered, but not worth an alert
        key = f"{kind}|{record['id']}|{record['deadline']}"
        if key in state["notified"]:
            continue                                        # already sent: never send twice
        title, body = build_message(kind, record, old)
        print(title.upper() + ":", body)
        outcome = send(title, body)
        print("  Notification:", outcome)
        results.append(key + " -> " + outcome)
        if outcome.startswith("FAILED"):                    # keep it and retry on the next scan
            state["pending"].append({"key": key, "title": title, "body": body})
        else:
            state["notified"].append(key)

    state["records"] = records                              # save only after a good scan
    state["last_scan"] = entry["at"]
    save_json(STATE_FILE, state)
    if tasks_changed:
        save_tasks(tasks)

    if len(records) == 0 and len(rejected) == 0:
        print("No current announcements.")                 # a valid empty list, not an error
    for line in rejected:
        print("  Rejected:", line)
    seconds = perf_counter() - start
    print(f"Scan finished: {len(records)} valid, {len(rejected)} rejected, "
          f"{len(events)} new/changed. Pages: {pages}. Time: {seconds:.2f} s.")
    entry.update({"result": "ok", "pages": pages, "valid": len(records),
                  "rejected": len(rejected), "notifications": results,
                  "seconds": round(seconds, 2)})
    save_json(LOG_FILE, (log + [entry])[-50:])              # keep the last 50 scans
    return True


def run_watch(source, minutes, load_tasks):
    """Scheduled scans. APScheduler owns the timer; one scan at a time, missed runs coalesce."""
    from apscheduler.schedulers.blocking import BlockingScheduler   # pip install "apscheduler<4"

    def job():
        run_monitor(source, load_tasks())                   # fresh tasks for every run

    scheduler = BlockingScheduler(timezone="Europe/Istanbul")
    scheduler.add_job(job, "interval", minutes=minutes,
                      next_run_time=datetime.now(UTC),      # first scan right now
                      max_instances=1,                      # skip a start while a scan runs
                      coalesce=True,                        # many missed starts -> one scan
                      misfire_grace_time=300)
    print(f"Watching every {minutes} minute(s). Press Ctrl+C to stop.")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("Watch stopped.")
