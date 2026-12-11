""" Sesions 14:  score the /classify prompt on complaints we labelled by hand. start the server first """

import httpx
import pandas as pd

URL = "http://127.0.0.1:8008/classify"

def count_correct (cases,answers):
    correct = 0
    for case, answer in zip(cases, answers):
        if case["category"] == answer.get("category") and case["urgency"] == answer.get("urgency"):
            correct += 1
    return correct


if __name__ == "__main__":
    cases = pd.read_csv("s14_cases.csv").to_dict("records")
    answers = []
    for case in cases:
        answer = httpx.post(URL, json={"text": case["text"]}, timeout=60).json()
        answers.append(answer)
        mark = "ok " if count_correct([case], [answer]) == 1 else "MISS"
        print(mark, case["category"], case["urgency"], "->", answer.get("category"), 
answer.get("urgency"), "|", case["text"][:45])
    print(f"{count_correct(cases, answers)} of {len(cases)} correct")