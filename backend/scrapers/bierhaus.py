import re
from datetime import datetime

from scrapers.base import RestaurantScraper

HEADING_RE = re.compile(r"^h[1-6]$")
DATE_RE = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.")


class BierhausScraper(RestaurantScraper):
    def __init__(self):
        super().__init__(
            "Bierhaus",
            "https://www.bierhaus.fi/menut/kamppi/index.html#viikon-lounas",
            "https://maps.app.goo.gl/idZc7S8n4pU6dztH7",
            "14,80€",
            "10:30 - 14:00",
        )
        self.lang_urls = {
            "fi": "https://www.bierhaus.fi/menut/kamppi/index.html",
            "en": "https://www.bierhaus.fi/en/menus/kamppi/index.html",
        }

    def parse_menu(self, soup, lang):
        # Avoid class names: find the heading carrying today's date ("Ke 2.12." /
        # "Wed 2.12."), then take the list items that follow it until the next heading.
        now = datetime.now()
        for heading in soup.find_all(HEADING_RE):
            match = DATE_RE.search(heading.get_text(" ", strip=True))
            if match and (int(match[1]), int(match[2])) == (now.day, now.month):
                break
        else:
            return self.menu_fallback[lang]

        menu_items = []
        for el in heading.find_all_next(True):
            if HEADING_RE.match(el.name):
                break
            if el.name != "li":
                continue
            # First text chunk is the dish, the rest are diet marks ("L", "G" or "(V, G)")
            parts = [s.strip() for s in el.find_all(string=True) if s.strip()]
            if not parts:
                continue
            name, marks = parts[0], parts[1:]
            menu_items.append(f"{name} {', '.join(marks)}" if marks else name)
        return menu_items if menu_items else self.menu_fallback[lang]
