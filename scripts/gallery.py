"""Build local previews for GitHub Pages from the repository snapshots."""

import csv
from collections import Counter
from datetime import datetime
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/previews"
IMAGES = {
    "wordcloud": "CoronaAffectedCountry/MatPlot/images/COVID death casees as a WordCloud.png",
    "ranking": "CoronaAffectedCountry/MatPlot/images/Top 10 Country by COVID death case.png",
    "scholarship": "SSCScholarship/images/total.png",
    "kuet": "KuetStudentGenderRatio/images/Percentage of Boys & Girls Department wise in KUET (27 October 2019).png",
    "art": "Matplot2D3D/images/Normal Distribution.png",
    "rose": "Matplot2D3D/images/rose.png",
    "shapes": "GeometricShape/images/Crown.png",
    "progress": "ProgressBar/images/progress bar.png",
}


def chart(name, title, series, colors, ceiling, start, end, bars=False):
    """Render the three dashboard thumbnails as lightweight, labeled SVGs."""
    svg = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 254" '
            'font-family="system-ui, sans-serif" font-size="13" fill="#a3b2ca">'
        ),
        f"<title>{title}</title>",
        '<rect width="480" height="254" fill="#101c30"/>',
        f'<text x="26" y="34" font-size="16" fill="#edf4ff">{title}</text>',
        f'<text x="26" y="232">{start}</text>',
        f'<text x="455" y="232" text-anchor="end">{end}</text>',
    ]
    for tick in range(5):
        y = 204 - 32 * tick
        svg.append(f'<path d="M60 {y}H455" stroke="#29384e"/>')
        svg.append(
            f'<text x="48" y="{y + 4}" text-anchor="end">{tick * ceiling / 4:g}</text>'
        )
    for index, (label, values) in enumerate(series.items()):
        color = colors[index]
        x = 26 + index * 143
        svg.append(f'<circle cx="{x + 4}" cy="55" r="4" fill="{color}"/>')
        svg.append(f'<text x="{x + 15}" y="59">{label}</text>')
        path = ""
        move = True
        for i, value in enumerate(values):
            if value is None:
                move = True
                continue
            height = value * 128 / ceiling
            if bars:
                x = 62 + i * 16.4 + index * 7
                svg.append(
                    f'<rect x="{x:.1f}" y="{204 - height:.1f}" width="6" '
                    f'height="{height:.1f}" rx="1" fill="{color}"/>'
                )
            else:
                x = 60 + 395 * i / (len(values) - 1)
                path += f"{'M' if move else 'L'}{x:.1f} {204 - height:.1f}"
                move = False
        if path:
            svg.append(
                f'<path d="{path}" stroke="{color}" stroke-width="2.6" '
                'stroke-linejoin="round" fill="none"/>'
            )
    svg.append("</svg>")
    (OUTPUT / f"{name}.svg").write_text("\n".join(svg), encoding="utf-8")


def dashboards():
    with (
        ROOT / "Streamlit/CallLogAnalysis/data/Artifical_Call_Log_Data.csv"
    ).open() as source:
        counts = Counter(
            (
                datetime.strptime(row["Date"], "%m/%d/%Y (%I:%M:%S %p)").hour,
                row["Direction"],
            )
            for row in csv.DictReader(source)
            if row["Status"] == "Answered"
        )
    directions = {
        key: [counts[hour, key] for hour in range(24)]
        for key in ("Incoming", "Outgoing")
    }
    chart(
        "calls",
        "Answered calls by hour",
        directions,
        ["#50e1ca", "#659dff"],
        80,
        "00:00",
        "23:00",
        bars=True,
    )

    with (ROOT / "CoronaAffectedCountry/Plotly/data/full_stats.csv").open() as source:
        cases = {
            country: [int(n) / 1e6 for n in values]
            for kind, country, *values in csv.reader(source)
            if kind == "Confirmed" and country in {"Bangladesh", "Pakistan"}
        }
    chart(
        "covid",
        "Confirmed cases (millions)",
        cases,
        ["#ae92ff", "#f9ae69"],
        2.4,
        "Jan 2020",
        "Mar 2023",
    )

    with (
        ROOT / "Streamlit/BangladeshBankDeposit/data/Processed_11 Aug 2023.csv"
    ).open() as source:
        reader = csv.reader(source)
        next(reader)
        next(reader)
        rates = {(row[0], row[1]): float(row[8]) if row[8] else None for row in reader}
    dates = sorted({date for bank, date in rates})
    series = {
        bank: [rates.get((bank, date)) for date in dates]
        for bank in ("AGRANI", "BRAC", "SONALI")
    }
    chart(
        "banks",
        "Fixed deposits, 3 to under 6 months (%)",
        series,
        ["#4bafff", "#ef91bd", "#60dec2"],
        16,
        "Jan 2013",
        "Jun 2023",
    )


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True)
    dashboards()
    for name, source in IMAGES.items():
        copyfile(ROOT / source, OUTPUT / f"{name}.png")
