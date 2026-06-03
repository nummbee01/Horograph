import requests
from bs4 import BeautifulSoup

from textual.app import App, ComposeResult
from textual.containers import VerticalScroll
from textual.widgets import Static


URL = "https://www.free-horoscope.com/horoscopes/today/virgo.html"


def scrape_virgo():
    headers = {"User-Agent": "Mozilla/5.0"}

    response = requests.get(URL, headers=headers, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "html.parser")

    horoscope = {}

    sections = soup.find_all("div", class_="astro-section-glass")

    for section in sections:
        title = section.find("h2")

        if not title:
            continue

        category = title.text.strip()

        if category not in [
            "Mood",
            "Love",
            "Money",
            "Work",
            "Leisure",
        ]:
            continue

        horoscope[category] = []

        for col in section.find_all("div", class_="chart-col"):

            day_tag = col.find("span", class_="bar-day")
            bar = col.find("div", class_="bar-fill")

            if not day_tag:
                continue

            value = 0

            if bar and bar.has_attr("style"):
                style = bar["style"]

                try:
                    value = int(
                        style.split("height:")[-1]
                        .replace("%", "")
                        .replace(";", "")
                        .strip()
                    )
                except:
                    value = 0

            horoscope[category].append(
                {
                    "day": day_tag.text.strip(),
                    "value": value,
                }
            )

    return horoscope


def make_chart(data, width=40):
    lines = []

    for item in data:
        day = item["day"]
        value = item["value"]

        bars = "█" * int((value / 100) * width)

        lines.append(
            f"{day:<4} {value:>3}% │{bars}"
        )

    return "\n".join(lines)


class HoroscopeTUI(App):

    CSS = """
    Screen {
        background: black;
    }

    Static {
        margin: 1;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("r", "refresh_data", "Refresh"),
    ]

    def compose(self) -> ComposeResult:
        self.content = Static("Loading...")
        yield VerticalScroll(self.content)

    def on_mount(self):
        self.load_data()

    def load_data(self):
        try:
            data = scrape_virgo()

            output = []
            output.append("♍ VIRGO HOROSCOPE\n")

            for category, values in data.items():

                output.append(
                    f"\n{'=' * 60}\n"
                    f"{category.upper()}\n"
                    f"{'=' * 60}\n"
                )

                output.append(make_chart(values))

            self.content.update("\n".join(output))

        except Exception as e:
            self.content.update(f"Error:\n{e}")

    def action_refresh_data(self):
        self.load_data()


if __name__ == "__main__":
    HoroscopeTUI().run()
