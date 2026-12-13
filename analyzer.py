
import argparse, re
from collections import Counter
from datetime import datetime
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

PATTERNS = [
 re.compile(r"^(?P<date>\d{1,2}/\d{1,2}/\d{2,4}),\s*(?P<time>\d{1,2}:\d{2}\s*[apAP][mM])\s*-\s*(?:(?P<sender>[^:]+):\s*)?(?P<message>.*)$"),
 re.compile(r"^(?P<date>\d{1,2}/\d{1,2}/\d{2,4}),\s*(?P<time>\d{1,2}:\d{2})\s*-\s*(?:(?P<sender>[^:]+):\s*)?(?P<message>.*)$")
]
STOP = set("the a an and or but is are was were to of in on for with it this that i you we they he she me my your our at as be have has had do did so if not yes no ok okay im hi hello".split())

def parse_dt(d, t):
    s=f"{d} {t.strip().upper()}"
    for fmt in ("%d/%m/%y %I:%M %p","%d/%m/%Y %I:%M %p","%m/%d/%y %I:%M %p","%m/%d/%Y %I:%M %p","%d/%m/%y %H:%M","%d/%m/%Y %H:%M","%m/%d/%y %H:%M","%m/%d/%Y %H:%M"):
        try: return datetime.strptime(s,fmt)
        except ValueError: pass
    raise ValueError(s)

def parse_chat(path):
    out=[]; cur=None
    with Path(path).open(encoding="utf-8-sig", errors="replace") as f:
        for raw in f:
            line=raw.rstrip("\\r\\n")
            m=next((p.match(line) for p in PATTERNS if p.match(line)),None)
            if m:
                if cur: out.append(cur)
                d=m.groupdict()
                try: stamp=parse_dt(d["date"],d["time"])
                except ValueError: cur=None; continue
                cur={"timestamp":stamp,"sender":(d["sender"] or "System").strip(),"message":d["message"].strip()}
            elif cur and line.strip():
                cur["message"] += "\\n"+line.strip()
    if cur: out.append(cur)
    return [x for x in out if x["sender"]!="System"]

def emojis(text):
    result=[]; i=0
    while i<len(text):
        c=ord(text[i])
        if 0x1F300<=c<=0x1FAFF or 0x2600<=c<=0x27BF:
            e=text[i]; i+=1
            while i<len(text) and (ord(text[i]) in (0xFE0F,0x200D,0x1F3FB,0x1F3FC,0x1F3FD,0x1F3FE,0x1F3FF) or 0x1F300<=ord(text[i])<=0x1FAFF):
                e+=text[i]; i+=1
            result.append(e)
        else: i+=1
    return result

def analyze(msgs):
    if not msgs: raise ValueError("No messages found. Check the WhatsApp export format.")
    people=Counter(x["sender"] for x in msgs)
    hours=np.array([x["timestamp"].hour for x in msgs],dtype=int)
    months=Counter(x["timestamp"].strftime("%Y-%m") for x in msgs)
    words=[]; em=[]; media=links=0
    for x in msgs:
        body=x["message"]
        if "<media omitted>" in body.lower(): media+=1
        links+=len(re.findall(r"https?://\S+|www\.\S+",body))
        words += [w.lower() for w in re.findall(r"[A-Za-z']+",body) if len(w)>2 and w.lower() not in STOP]
        em += emojis(body)
    vals=np.array(list(people.values()),dtype=float)
    return dict(total=len(msgs),words=sum(len(re.findall(r"\b\w+\b",x["message"])) for x in msgs),
      people=people,hours=hours,months=months,top_words=Counter(words).most_common(12),
      top_emojis=Counter(em).most_common(10),media=media,links=links,
      avg=float(np.mean(vals)),median=float(np.median(vals)),
      busiest=int(np.bincount(hours,minlength=24).argmax()))

def charts(r, folder):
    folder=Path(folder); folder.mkdir(parents=True,exist_ok=True)
    plt.style.use("ggplot")
    names=list(r["people"]); counts=list(r["people"].values()); order=np.argsort(counts)[::-1]
    plt.figure(figsize=(9,5)); plt.bar(np.array(names)[order],np.array(counts)[order])
    plt.title("Messages by Participant"); plt.xlabel("Participant"); plt.ylabel("Messages")
    plt.xticks(rotation=25,ha="right"); plt.tight_layout(); plt.savefig(folder/"participant_activity.png",dpi=160); plt.close()
    months=sorted(r["months"])
    plt.figure(figsize=(9,5)); plt.plot(months,[r["months"][m] for m in months],marker="o")
    plt.title("Monthly Message Activity"); plt.xlabel("Month"); plt.ylabel("Messages")
    plt.xticks(rotation=35,ha="right"); plt.tight_layout(); plt.savefig(folder/"monthly_activity.png",dpi=160); plt.close()
    plt.figure(figsize=(9,5)); plt.bar(np.arange(24),np.bincount(r["hours"],minlength=24))
    plt.title("Messages by Hour"); plt.xlabel("Hour (24-hour clock)"); plt.ylabel("Messages")
    plt.xticks(np.arange(24)); plt.tight_layout(); plt.savefig(folder/"hourly_activity.png",dpi=160); plt.close()
    if r["top_words"]:
        labels,values=zip(*r["top_words"][:10])
        plt.figure(figsize=(9,5)); plt.barh(list(labels)[::-1],list(values)[::-1])
        plt.title("Most Common Words"); plt.xlabel("Frequency"); plt.tight_layout()
        plt.savefig(folder/"common_words.png",dpi=160); plt.close()

def main():
    ap=argparse.ArgumentParser(description="Analyze a WhatsApp chat export.")
    ap.add_argument("chat_file",nargs="?",default="data/sample_chat.txt")
    ap.add_argument("--output",default="output")
    args=ap.parse_args()
    msgs=parse_chat(args.chat_file); r=analyze(msgs)
    print("\\n=== WHATSAPP CHAT ANALYSIS ===")
    print(f"Messages: {r['total']} | Words: {r['words']} | Participants: {len(r['people'])}")
    print(f"Media placeholders: {r['media']} | Links: {r['links']}")
    print(f"Average messages/participant: {r['avg']:.1f} | Median: {r['median']:.1f}")
    print(f"Busiest hour: {r['busiest']:02d}:00")
    print("\\nTop participants:",r["people"].most_common(5))
    print("Top words:",r["top_words"][:10]); print("Top emojis:",r["top_emojis"][:10])
    charts(r,args.output); print(f"\\nCharts saved to {Path(args.output).resolve()}")

if __name__=="__main__": main()
