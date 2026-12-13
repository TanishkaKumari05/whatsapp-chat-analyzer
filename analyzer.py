


import argparse
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt


# --------------------------------
# 1. WHATSAPP MESSAGE PATTERNS
# --------------------------------

PATTERNS = [
    re.compile(
        r"^(?P<date>\d{1,2}/\d{1,2}/\d{2,4}),\s*"
        r"(?P<time>\d{1,2}:\d{2}\s*[apAP][mM])\s*-\s*"
        r"(?:(?P<sender>[^:]+):\s*)?(?P<message>.*)$"
    ),
    re.compile(
        r"^(?P<date>\d{1,2}/\d{1,2}/\d{2,4}),\s*"
        r"(?P<time>\d{1,2}:\d{2})\s*-\s*"
        r"(?:(?P<sender>[^:]+):\s*)?(?P<message>.*)$"
    )
]

STOPWORDS = set("""
the a an and or but is are was were to of in on for with it this
that i you we they he she me my your our at as be have has had do
did so if not yes no ok okay im hi hello
""".split())


# --------------------------------
# 2. DATE AND TIME CONVERSION
# --------------------------------

def parse_dt(date_text, time_text):

    combined = f"{date_text} {time_text.strip().upper()}"

    formats = [
        "%d/%m/%y %I:%M %p",
        "%d/%m/%Y %I:%M %p",
        "%m/%d/%y %I:%M %p",
        "%m/%d/%Y %I:%M %p",
        "%d/%m/%y %H:%M",
        "%d/%m/%Y %H:%M",
        "%m/%d/%y %H:%M",
        "%m/%d/%Y %H:%M"
    ]

    for fmt in formats:
        try:
            return datetime.strptime(combined, fmt)
        except ValueError:
            continue

    raise ValueError(f"Unsupported date format: {combined}")


# --------------------------------
# 3. READ WHATSAPP CHAT
# --------------------------------

def parse_chat(path):

    messages = []
    current = None

    with Path(path).open(
        encoding="utf-8-sig",
        errors="replace"
    ) as file:

        for raw in file:

            line = raw.rstrip("\r\n")

            match = next(
                (p.match(line) for p in PATTERNS if p.match(line)),
                None
            )

            if match:

                if current:
                    messages.append(current)

                data = match.groupdict()

                try:
                    timestamp = parse_dt(
                        data["date"],
                        data["time"]
                    )
                except ValueError:
                    current = None
                    continue

                current = {
                    "timestamp": timestamp,
                    "sender": (data["sender"] or "System").strip(),
                    "message": data["message"].strip()
                }

            elif current and line.strip():

                current["message"] += "\n" + line.strip()

    if current:
        messages.append(current)

    return [
        msg for msg in messages
        if msg["sender"] != "System"
    ]


# --------------------------------
# 4. EMOJI EXTRACTION
# --------------------------------

def extract_emojis(text):

    found = []
    i = 0

    while i < len(text):

        code = ord(text[i])

        if (
            0x1F300 <= code <= 0x1FAFF
            or 0x2600 <= code <= 0x27BF
        ):

            emoji = text[i]
            i += 1

            while i < len(text) and (
                ord(text[i]) in (
                    0xFE0F, 0x200D,
                    0x1F3FB, 0x1F3FC,
                    0x1F3FD, 0x1F3FE,
                    0x1F3FF
                )
                or 0x1F300 <= ord(text[i]) <= 0x1FAFF
            ):

                emoji += text[i]
                i += 1

            found.append(emoji)

        else:
            i += 1

    return found


# --------------------------------
# 5. DATA ANALYSIS USING NUMPY
# --------------------------------

def analyze(msgs):

    if not msgs:
        raise ValueError("No WhatsApp messages found!")

    participants = Counter(
        msg["sender"] for msg in msgs
    )

    hours = np.array([
        msg["timestamp"].hour for msg in msgs
    ], dtype=int)

    monthly = Counter(
        msg["timestamp"].strftime("%Y-%m")
        for msg in msgs
    )

    weekday_hour = np.zeros(
        (7, 24),
        dtype=int
    )

    daily = Counter()
    weekdays = Counter()

    words = []
    emojis = []

    media_count = 0
    link_count = 0

    for msg in msgs:

        timestamp = msg["timestamp"]
        body = msg["message"]

        day = timestamp.weekday()
        hour = timestamp.hour

        weekday_hour[day, hour] += 1

        daily[timestamp.strftime("%Y-%m-%d")] += 1
        weekdays[timestamp.strftime("%A")] += 1

        if "<media omitted>" in body.lower():
            media_count += 1

        link_count += len(
            re.findall(r"https?://\S+|www\.\S+", body)
        )

        words.extend([
            word.lower()
            for word in re.findall(r"[A-Za-z']+", body)
            if len(word) > 2
            and word.lower() not in STOPWORDS
        ])

        emojis.extend(extract_emojis(body))

    participant_counts = np.array(
        list(participants.values()),
        dtype=float
    )

    hourly_counts = np.bincount(
        hours,
        minlength=24
    )

    return {
        "total": len(msgs),

        "total_words": sum(
            len(re.findall(r"\b\w+\b", msg["message"]))
            for msg in msgs
        ),

        "participants": participants,
        "hours": hours,
        "monthly": monthly,
        "weekday_hour": weekday_hour,
        "daily": daily,
        "weekdays": weekdays,

        "top_words": Counter(words).most_common(15),
        "top_emojis": Counter(emojis).most_common(10),

        "media_count": media_count,
        "link_count": link_count,

        "average_messages": float(
            np.mean(participant_counts)
        ),

        "busiest_hour": int(
            hourly_counts.argmax()
        ),

        "busiest_day": max(
            weekdays,
            key=weekdays.get
        )
    }


# --------------------------------
# 6. CREATE VISUALISATIONS
# --------------------------------

def charts(report, folder):

    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)

    plt.style.use("ggplot")

    # CHART 1: PARTICIPANT ACTIVITY

    names = list(report["participants"].keys())
    counts = list(report["participants"].values())

    order = np.argsort(counts)[::-1]

    plt.figure(figsize=(9, 5))

    bars = plt.bar(
        np.array(names)[order],
        np.array(counts)[order],
        color="steelblue"
    )

    plt.title("Messages by Participant")
    plt.xlabel("Participant")
    plt.ylabel("Number of Messages")

    plt.bar_label(bars, padding=3)

    plt.xticks(rotation=25)
    plt.tight_layout()

    plt.savefig(
        folder / "participant_activity.png",
        dpi=160
    )

    plt.close()


    # CHART 2: MONTHLY ACTIVITY

    months = sorted(report["monthly"])

    monthly_values = [
        report["monthly"][month]
        for month in months
    ]

    plt.figure(figsize=(10, 5))

    plt.plot(
        months,
        monthly_values,
        marker="o",
        linewidth=2,
        color="darkorange"
    )

    for x, y in zip(months, monthly_values):
        plt.annotate(
            str(y),
            (x, y),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center"
        )

    plt.title("Monthly Message Activity")
    plt.xlabel("Month")
    plt.ylabel("Number of Messages")

    plt.xticks(rotation=35)
    plt.tight_layout()

    plt.savefig(
        folder / "monthly_activity.png",
        dpi=160
    )

    plt.close()


    # CHART 3: HOURLY ACTIVITY

    hourly_counts = np.bincount(
        report["hours"],
        minlength=24
    )

    plt.figure(figsize=(10, 5))

    bars = plt.bar(
        np.arange(24),
        hourly_counts,
        color="coral"
    )

    plt.title("Messages by Hour")
    plt.xlabel("Hour (24-hour clock)")
    plt.ylabel("Number of Messages")

    plt.xticks(np.arange(24))
    plt.bar_label(bars, padding=2)

    plt.tight_layout()

    plt.savefig(
        folder / "hourly_activity.png",
        dpi=160
    )

    plt.close()


    # CHART 4: COMMON WORDS

    top_words = report["top_words"][:10]

    if top_words:

        labels, values = zip(*top_words)

        plt.figure(figsize=(10, 6))

        bars = plt.barh(
            list(labels)[::-1],
            list(values)[::-1],
            color="mediumpurple"
        )

        plt.title("Most Common Words")
        plt.xlabel("Frequency")

        plt.bar_label(bars, padding=3)

        plt.tight_layout()

        plt.savefig(
            folder / "common_words.png",
            dpi=160
        )

        plt.close()


    # CHART 5: WEEKDAY ACTIVITY HEATMAP

    plt.figure(figsize=(12, 6))

    plt.imshow(
        report["weekday_hour"],
        aspect="auto",
        cmap="YlOrRd"
    )

    plt.title("WhatsApp Activity by Weekday and Hour")
    plt.xlabel("Hour of Day")
    plt.ylabel("Day of Week")

    plt.xticks(np.arange(24))

    plt.yticks(
        np.arange(7),
        [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday"
        ]
    )

    plt.colorbar(
        label="Number of Messages"
    )

    plt.tight_layout()

    plt.savefig(
        folder / "weekday_heatmap.png",
        dpi=160
    )

    plt.close()


# --------------------------------
# 7. DISPLAY ANALYSIS RESULTS
# --------------------------------

def print_report(report):

    print("\n========== WHATSAPP CHAT ANALYSIS ==========")

    print("Total messages:", report["total"])
    print("Total words:", report["total_words"])

    print(
        "Number of participants:",
        len(report["participants"])
    )

    print(
        "Average messages per participant:",
        round(report["average_messages"], 2)
    )

    print(
        "Busiest hour:",
        f"{report['busiest_hour']:02d}:00"
    )

    print(
        "Busiest day:",
        report["busiest_day"]
    )

    print("\nTop Participants:")

    for name, count in report["participants"].most_common():
        print(name, ":", count)

    print("\nTop Words:")

    for word, count in report["top_words"][:10]:
        print(word, ":", count)

    print("\nTop Emojis:")

    for emoji, count in report["top_emojis"]:
        print(emoji, ":", count)

    print("============================================")


# --------------------------------
# 8. MAIN PROGRAM
# --------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="WhatsApp Chat Analyzer"
    )

    parser.add_argument(
        "chat_file",
        nargs="?",
        default="data/sample_chat.txt"
    )

    parser.add_argument(
        "--output",
        default="output"
    )

    args = parser.parse_args()

    messages = parse_chat(args.chat_file)

    report = analyze(messages)

    print_report(report)

    charts(report, args.output)

    print(
        "\nAll charts saved successfully in:",
        Path(args.output).resolve()
    )


if __name__ == "__main__":
    main()
