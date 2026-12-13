# WhatsApp Chat Analyzer

A Python project that analyzes exported WhatsApp conversations and turns chat activity into useful statistics and charts.

## Features
- Total messages, words, media placeholders and links
- Participant-wise message counts
- Monthly and hourly activity trends
- Most active hour
- Common-word and emoji frequency
- NumPy-based statistical calculations
- Matplotlib charts saved as PNG files
- Supports multi-line messages in common WhatsApp text exports

## Tech stack
Python 3.10+, NumPy, Matplotlib, and Python standard library modules.

## Project structure
```text
whatsapp-chat-analyzer/
├── data/sample_chat.txt
├── output/
├── analyzer.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Setup
```bash
python -m venv .venv
```
Windows:
```bash
.venv\Scripts\activate
```
macOS/Linux:
```bash
source .venv/bin/activate
```
Install:
```bash
pip install -r requirements.txt
```

## Run with sample data
```bash
python analyzer.py
```

## Run with your own WhatsApp export
1. Open a WhatsApp chat.
2. Choose Export chat → Without media.
3. Save the `.txt` file in the project folder.
4. Run:
```bash
python analyzer.py "your_chat_export.txt"
```
Charts are saved in `output/`. Use `--output charts_folder` to choose another folder.

## Generated charts
- `participant_activity.png`
- `monthly_activity.png`
- `hourly_activity.png`
- `common_words.png`

## Privacy
The project runs locally and does not upload chat data. Never commit your personal chat export to GitHub. Use the included synthetic sample data, or anonymize data and obtain consent before sharing.

## Limitations
WhatsApp export formats vary by device, language and region. This parser supports common day/month and month/day date formats with 12-hour or 24-hour times. Other formats may require parser adjustments. Word filtering is a basic English stopword list; emoji extraction is a lightweight Unicode approach.

## Future improvements
- Streamlit dashboard
- Sentiment analysis
- Weekday/hour heatmap
- Participant-specific analysis
- Automated parser tests

## Author
Add your name and GitHub profile here.
