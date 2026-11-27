# web.py - web monitoring (Week 4-5 slides): Acquire -> Structure -> Compare -> Act
#
#   python cli.py monitor                   read our JSON feed (API) over HTTP
#   python cli.py monitor --source html     read the same facts from an HTML page
#   python cli.py monitor --source sample   saved sample response, no network
#   python cli.py watch --every 60          scheduled scan every 60 minutes
#
# The feed lives in our own GitHub repo (feed/ folder), so we are allowed to read it.
import json
import os
import time
import unicodedata
from datetime import datetime, UTC
from time import perf_counter
from urllib.parse import urljoin

import requests                     # pip install requests
from bs4 import BeautifulSoup       # pip install beautifulsoup4

from materials import COURSES, find_course
from priority import days_left, to_istanbul
from storage import save_tasks
from tasks import check_task, check_title, new_task

FEED_BASE = "https://raw.githubusercontent.com/vmhmtemin/study-organizer/main/feed/"
SOURCES = {                                   # short names for --source
    "api": FEED_BASE + "page1.json",          # documented JSON feed (first choice)
    "html": FEED_BASE + "news.html",          # same facts inside HTML markup
    "sample": "sample",                       # saved response: no website is contacted
}
ALLOWED_HOST = "https://raw.githubusercontent.com/"   # a record link must start with this
MAX_PAGES = 5                                 # request limit for the chain of pages
ATTEMPTS = 3                                  # retry budget: waits of 1 s, then 2 s
STATE_FILE = "monitor_state.json"             # what the last good scan saw
LOG_FILE = "monitor_log.json"                 # what every scan did (also failed ones)

# A saved sample response (two pages). Page 1 points to page 2 with "next".
SAMPLE_PAGES = {
    "sample": {
        "items": [
            {"id": "A1", "title": "  Python   Study Night  ", "url": "news.html#A1", "deadline": "2027-01-08T16:00:00+00:00"},
            {"id": "A2", "title": "DSA Workshop", "url": "news.html#A2", "deadline": "2027-01-12T12:00:00+00:00"},
        ],
        "next": "sample-page2",
    },
    "sample-page2": {
        "items": [
            {"id": "A2", "title": "DSA Workshop", "url": "news.html#A2", "deadline": "2027-01-12T12:00:00+00:00"},
            {"id": "A3", "title": "Differential Equations Review Session", "url": "news.html#A3", "deadline": "2027-01-15T09:00:00+00:00"},
            {"id": "A5", "title": "Python Pizza Night", "url": "https://other.example/x", "deadline": "2027-01-10T15:00:00+00:00"},
            {"id": "A6", "title": "Algorithm Review", "url": "news.html#A6", "deadline": "03/04/2027"},
        ],
    },
}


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

def fetch(url):
    """Returns (text, ""), or ("", problem). Retries only temporary failures."""
    problem = ""
    for attempt in range(1, ATTEMPTS + 1):
        wait = attempt                                   # 1 s, then 2 s (backoff)
        try:
            r = requests.get(url, timeout=5)        # never wait forever
        except (requests.ConnectionError, requests.Timeout) as error:
            problem = "no reply from the server"                    # temporary: retry
        else:
            if r.status_code == 200:
                return r.text, ""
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

def parse_json(text):
    """JSON text -> (items, next link, problem)."""
    try:
        data = json.loads(text)                   # JSON objects become dictionaries
        items = data["items"]                     # read the path one container at a time
    except ValueError:
        return [], "", "the response is not valid JSON"
    except (KeyError, TypeError):
        return [], "", "the response has no 'items' list"
    return items, data.get("next", ""), ""


def parse_html(text):
    """HTML page -> (items, next link, problem). Same record fields as the JSON feed."""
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


def read_page(source):
    """One page from the sample, a local .json file or a URL -> (items, next, problem)."""
    if source in SAMPLE_PAGES:
        page = SAMPLE_PAGES[source]
        return page["items"], page.get("next", ""), ""
    if source.startswith("http"):
        text, problem = fetch(source)
    else:
        try:
            with open(source, encoding="utf-8") as file:
                text = file.read()
            problem = ""
        except FileNotFoundError:
            return [], "", f"source '{source}' was not found"
    if problem != "":
        return [], "", problem
    if source.endswith(".html"):
        return parse_html(text)
    return parse_json(text)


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
        items, next_page, problem = read_page(page)
        if problem != "":
            return {}, [], len(visited), problem   # one failed page = the whole scan failed
        if not isinstance(items, list):
            return {}, [], len(visited), "'items' is not a list"
        for raw in items:
            if isinstance(raw, dict) and "id" in raw:
                by_id[str(raw["id"]).strip()] = (raw, page)    # keep the page for urljoin
            else:
                rejected.append("missing field 'id'  <- " + str(raw)[:50])
        if next_page != "" and page.startswith("http"):
            next_page = urljoin(page, next_page)               # relative link + page URL
        page = next_page
    return by_id, rejected, len(visited), ""


def clean_record(raw, page):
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
    base = page if page.startswith("http") else FEED_BASE
    url = urljoin(base, str(raw["url"]).strip())
    if not url.startswith(ALLOWED_HOST):              # allowed scheme (https) and host
        return None, "link is not on the allowed host"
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
    source = SOURCES.get(source, source)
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
        raw, page = raws[record_id]
        record, why = clean_record(raw, page)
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
