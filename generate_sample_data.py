
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

participants = ["Aanya", "Rohan", "Meera", "Arjun", "Priya"]

messages = [
    "Good morning everyone!",
    "How is the project going?",
    "I completed my work today.",
    "Can you share the latest update?",
    "Let's discuss this tomorrow.",
    "The results look really good!",
    "I will check and get back to you.",
    "Thank you for sharing.",
    "That sounds like a great idea!",
    "We should finish this soon.",
    "I have uploaded the new file.",
    "Let's schedule a meeting.",
    "Everything is working perfectly.",
    "Can someone help me with this?",
    "Great work everyone!",
    "See you tomorrow!",
    "I agree with your suggestion.",
    "Let's review the progress.",
    "The data analysis is complete.",
    "Have a wonderful day!"
]

start_date = datetime(2026, 7, 1)
end_date = datetime(2026, 12, 13)

total_messages = 1000
chat_lines = []

date_range = (end_date - start_date).days

for _ in range(total_messages):
    random_days = random.randint(0, date_range)
    random_minutes = random.randint(0, 1439)

    timestamp = start_date + timedelta(
        days=random_days,
        minutes=random_minutes
    )

    sender = random.choice(participants)
    message = random.choice(messages)

    if random.random() < 0.25:
        message += " " + random.choice(
            ["😊", "😂", "👍", "🎉", "❤️", "🚀"]
        )

    time_text = timestamp.strftime("%I:%M %p").lower()
    date_text = timestamp.strftime("%d/%m/%y")

    line = f"{date_text}, {time_text} - {sender}: {message}"
    chat_lines.append((timestamp, line))

chat_lines.sort(key=lambda x: x[0])

output_path = Path("data") / "sample_chat.txt"
output_path.parent.mkdir(exist_ok=True)

with output_path.open("w", encoding="utf-8") as file:
    for timestamp, line in chat_lines:
        file.write(line + "\n")

print("Sample dataset generated successfully!")
print("Total messages:", len(chat_lines))
print("Participants:", len(participants))
print("Period: July to December 2026")
print("Saved to:", output_path)
