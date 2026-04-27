import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime


class CampusEventScraper:
    """A web scraper that collects campus event data and stores it in a SQLite database.

    This class is responsible for fetching HTML content from a campus events webpage,
    parsing the event details (title, location, and date) using BeautifulSoup, and
    saving the results to the CampusConnect SQLite database. It is designed to be
    run periodically to keep the events table up to date with the latest information
    from the campus events website.

    Attributes:
        url (str): The URL of the campus events webpage to scrape.
        db_path (str): The file path to the SQLite database where scraped events
            will be stored (e.g., "db/campusconnect.db").
    """

    def __init__(self, url, db_path="db/campusconnect.db"):
        """Initialize the CampusEventScraper with a target URL and database path.

        Stores the URL to scrape and the path to the SQLite database so both are
        accessible to all methods in the class without needing to pass them
        as arguments each time.

        Args:
            url (str): The full URL of the campus events page to scrape
                (e.g., "https://www.university.edu/events").
            db_path (str, optional): The relative or absolute file path to the
                SQLite database file. Defaults to "db/campusconnect.db".
        """
        self.url = url
        self.db_path = db_path

    def fetch_page(self):
        """Fetch the raw HTML content of the campus events webpage.

        Sends an HTTP GET request to the URL stored in self.url and returns the
        response text as a raw HTML string. This is the first step before parsing;
        think of it like downloading a web page so you can read it offline.

        Returns:
            str: The full HTML content of the page as a string.

        Raises:
            requests.exceptions.RequestException: If the HTTP request fails due
                to a network error, timeout, or a non-200 status code.
        """
        response = requests.get(self.url)
        response.raise_for_status()
        return response.text

    def parse_events(self, html):
        """Parse event details from raw HTML content using BeautifulSoup.

        Takes the raw HTML string returned by fetch_page() and uses BeautifulSoup
        to locate and extract each event's title, location, and date. This method
        acts like a highlighter - it scans through the whole document and pulls
        out only the relevant pieces of information.

        The parser expects each event to be wrapped in a div with class "event",
        with child elements h2.event-title, p.event-location, and p.event-date.

        Args:
            html (str): A string containing the raw HTML content of the events page,
                as returned by fetch_page().

        Returns:
            list of dict: A list where each item is a dictionary representing one
                event, with the keys "title" (str), "location" (str), and
                "date" (str). Returns an empty list if no events are found.
        """
        soup = BeautifulSoup(html, "html.parser")
        events = []
        for event_div in soup.find_all("div", class_="event"):
            title = event_div.find("h2", class_="event-title")
            location = event_div.find("p", class_="event-location")
            date = event_div.find("p", class_="event-date")
            events.append({
                "title": title.text.strip() if title else "Unknown Title",
                "location": location.text.strip() if location else "Unknown Location",
                "date": date.text.strip() if date else "Unknown Date",
            })
        return events

    def save_events(self, events):
        """Save a list of parsed events to the CampusConnect SQLite database.

        Connects to the SQLite database at self.db_path and inserts each event
        from the provided list into the events table. Duplicate entries are
        ignored using INSERT OR IGNORE so the same event is never stored twice.
        Think of this method like a librarian filing new books - it only adds
        items that are not already on the shelf.

        Args:
            events (list of dict): A list of event dictionaries, each containing
                "title" (str), "location" (str), and "date" (str) keys, as
                returned by parse_events().

        Returns:
            None
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        for event in events:
            cursor.execute(
                "INSERT OR IGNORE INTO events (title, location, date) VALUES (?, ?, ?)",
                (event["title"], event["location"], event["date"])
            )
        conn.commit()
        conn.close()

    def run(self):
        """Execute the full scrape-parse-save pipeline in one call.

        This is the main entry point for the scraper. It orchestrates the three
        steps of the scraping workflow: fetching the page HTML, parsing the event
        data from it, and saving the results to the database. Calling run() is
        like pressing the start button on the whole assembly line.

        Returns:
            int: The number of events that were parsed and passed to save_events().
                Returns 0 if the page fetch fails or no events are found.
        """
        html = self.fetch_page()
        events = self.parse_events(html)
        self.save_events(events)
        return len(events)
