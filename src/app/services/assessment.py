import csv
import io
import json
import math
import statistics
import regex


def questions(file):
    text = file.read().decode("utf-8-sig")
    if file.filename.lower().endswith(".csv"):
        rows = list(csv.DictReader(io.StringIO(text), strict=True))
    else:
        rows = json.loads(text)
    if not isinstance(rows, list) or not 1 <= len(rows) <= 1000:
        raise ValueError
    for row in rows:
        kind, prompt = row["type"], row["text"].strip()
        opts, key = row.get("options", []), row["answer"]
        if isinstance(opts, str):
            opts = opts.split("|") if opts else []
        points = float(row.get("points", 1))
        difficulty = row.get("difficulty", "easy")
        if not prompt or not 0 < points <= 100000 or difficulty not in ("easy","medium","hard"):
            raise ValueError
        if kind == "true_false":
            opts = ["True","False"]
        if not isinstance(opts,list) or not all(isinstance(x,str) and x.strip() for x in opts):
            raise ValueError
        if kind in ("mcq","true_false","multiple_select"):
            keys = key.split("|") if kind == "multiple_select" and isinstance(key,str) else (key if kind=="multiple_select" else [key])
            if len(set(map(str.casefold,opts))) != len(opts) or len(opts)<2 or not isinstance(keys,list) or not keys or not set(keys)<=set(opts):
                raise ValueError
            if kind == "multiple_select":
                key = json.dumps(keys)
        elif kind == "short_answer" and isinstance(key,str) and key.strip():
            if key.startswith("regex:"):
                regex.compile(key[6:])
        else:
            raise ValueError
        topic = row.get("topic","")
        if not isinstance(topic,str):
            raise ValueError
        yield prompt,kind,topic,difficulty,json.dumps(opts),key,points


def stats(attempts):
    scores = [100*a["score"]/a["max_score"] for a in attempts if a["max_score"]]
    if not scores:
        return None
    bins = [0]*5
    items = {}
    for score in scores:
        bins[min(4,int(score/20))] += 1
    for a in sorted(attempts,key=lambda a:a["score"],reverse=True):
        for r in a["answers"]:
            items.setdefault(r["question_text"]+" #"+str(r["question_id"]),[]).append(r["earned_points"]/r["points"])
    indices = []
    for name, values in items.items():
        n = max(1,math.ceil(len(values)*.27))
        diff = statistics.mean(values[:n])-statistics.mean(values[-n:]) if len(values)>1 else None
        indices.append((name, statistics.mean(values), diff))
    return statistics.mean(scores),statistics.median(scores),bins,indices


def invalid_pattern(answer):
    if not answer.startswith("regex:"):
        return False
    try:
        regex.compile(answer[6:])
        return not answer[6:]
    except regex.error:
        return True
