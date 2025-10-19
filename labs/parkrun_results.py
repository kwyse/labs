import datetime as dt
import re

import matplotlib.pyplot as plt
import matplotlib.ticker as tck
import numpy as np
import polars as pl
import typer
from bs4 import BeautifulSoup

from common import net as nt

TIME_REGEX = re.compile(r"^(\d+\:)?\d{2}\:\d{2}")


def main(location: str, event: int) -> None:
    url = f"https://www.parkrun.org.uk/{location}/results/{event}/"
    html = nt.read_html(url, f"parkrun-{location}-{event}")

    time = pl.col("Time").map_elements(parse_time).str.to_time("%H:%M:%S") - dt.time()
    df = parse_html(html).with_columns((time).alias("time"))

    render_frequencies(df["time"].dt.total_seconds().to_numpy(), location, event)


def parse_html(raw: str) -> pl.DataFrame:
    """
    Extracts the results table from full HTML document.
    """
    table = BeautifulSoup(raw, "html.parser").find("table", {"class": "Results-table"})
    rows = []
    for tr in table.find_all("tr")[1:]:
        cells = [td.get_text(strip=True) for td in tr.find_all("td")]
        if cells:
            rows.append(cells)

    header = [th.get_text(strip=True) for th in table.find("tr").find_all("th")]
    return pl.DataFrame(rows, schema=header, orient="row")


def parse_time(raw: str) -> str | None:
    """
    Extracts a consistent time representation.

    The raw times don't have an hour value if they're under an hour. Often times are
    suffixed with PB metadata. All extra data is removed and times are normalized to
    %H:%M:%S.
    """
    parsed = TIME_REGEX.match(raw)
    if parsed and parsed.groups() and parsed.groups()[0]:
        return parsed.group()
    return "0:" + parsed.group() if parsed else None


def render_frequencies(times: np.array, location: str, event: int) -> None:
    plt.hist(times, bins=64, edgecolor="black")

    def format_time(x, pos):
        m, s = divmod(int(x), 60)
        return f"{m}:{s:02d}"

    plt.gca().xaxis.set_major_formatter(tck.FuncFormatter(format_time))
    plt.gca().xaxis.set_major_locator(tck.MultipleLocator(60 * 5))

    plt.xlabel("Finish time")
    plt.ylabel("Number of runners")
    plt.title(f"Parkrun finish times ({location.capitalize()} #{event})")
    plt.show()


if __name__ == "__main__":
    typer.run(main)
