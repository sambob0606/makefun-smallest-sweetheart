import json, os, re

MOOD_WORD = dict(zip(
    "happy sad tired anxious angry excited lonely bored".split(),
    "glad sorry rest breathe unfair woohoo together puzzle".split(),
))


def long_enough(word):
    return len(word.encode("utf-16-le")) >= 6


def words_of(text):
    return re.findall(r"[^\W_]+", text)


def is_name(word):
    return word != "I" and word[0].isupper()


def names_of(text):
    return [w for w in words_of(text) if is_name(w)]


def answer(case):
    message = case["message"]
    msg_keys = {w.lower() for w in words_of(message) if long_enough(w)}
    recalled = []
    previous = None
    for turn in case["history"]:
        if turn.startswith("user: "):
            line = turn[6:]
            brought = any(long_enough(w) and w.lower() in msg_keys for w in words_of(line))
            if brought:
                for n in names_of(line):
                    if n not in recalled:
                        recalled.append(n)
        elif turn.startswith("companion: "):
            previous = turn[11:]
    reply = case["name"] + ", " + MOOD_WORD[case["mood"]]
    for n in recalled:
        reply += " " + n
    if previous is not None:
        mine = [w.lower() for w in words_of(reply)]
        theirs = [w.lower() for w in words_of(previous)]
        if mine == theirs:
            reply += " again"
    remember = []
    seen = []
    for n in names_of(message):
        if n not in seen:
            seen.append(n)
    for n in seen:
        if remember and len(remember[-1]) + 1 + len(n) <= 100:
            remember[-1] += " " + n
        elif len(remember) < 10:
            remember.append(n)
    return {"reply": reply, "remember": remember}


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for fname in sorted(os.listdir(in_dir)):
        if not fname.endswith(".in"):
            continue
        with open(os.path.join(in_dir, fname), "rb") as fh:
            case = json.loads(fh.read().decode("utf-8"))
        payload = json.dumps(answer(case), ensure_ascii=False)
        out_name = fname[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w", encoding="utf-8") as fh:
            fh.write(payload + "\n")


if __name__ == "__main__":
    main()
