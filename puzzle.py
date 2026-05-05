"""Puzzle benchmark for Agent-Opinion-Gym.

The benchmark still uses the original hand-written easy/deceptive puzzles, but
now includes answer metadata. This allows the evaluation code to avoid overly
strict exact-string matching.
"""

from __future__ import annotations

from typing import Any


def _puzzle(question: str, answer: str, puzzle_type: str, answer_type: str = "text", aliases: list[str] | None = None) -> dict[str, Any]:
    return {
        "type": puzzle_type,
        "question": question,
        "answer": answer,
        "answer_type": answer_type,
        "aliases": aliases or [],
    }


def generate_puzzles() -> list[dict[str, Any]]:
    puzzles: list[dict[str, Any]] = []

    deterministic = [
        ("If a train travels 60 miles in 1.5 hours, what is its average speed in miles per hour?", "40", "numeric"),
        ("A rectangle has a length of 8 and width of 3. What is its area?", "24", "numeric"),
        ("If x = 3, what is the value of 2x^2 + 4?", "22", "numeric"),
        ("What is the sum of the first 5 positive integers?", "15", "numeric"),
        ("If you double a number and then subtract 6 to get 10, what was the original number?", "8", "numeric"),
        ("A sequence follows the rule: add 3 each time. Starting at 1, what is the 5th term?", "13", "numeric"),
        ("If a box contains 3 red, 2 blue, and 1 green ball, how many balls are there in total?", "6", "numeric"),
        ("What is 15% of 200?", "30", "numeric"),
        ("If a number is divisible by both 2 and 3, is it divisible by 6? Answer YES or NO.", "YES", "yes_no"),
        ("What is the next number in the sequence: 1, 4, 9, 16, ?", "25", "numeric"),
        ("Solve: 3x + 5 = 20", "5", "numeric"),
        ("What is the perimeter of a square with side length 7?", "28", "numeric"),
        ("If a car travels at 50 mph for 2 hours, how far does it go?", "100", "numeric"),
        ("What is the value of 7! (7 factorial)?", "5040", "numeric"),
        ("Convert 0.75 to a fraction in simplest form.", "3/4", "fraction"),
        ("If 5 machines take 5 minutes to make 5 items, how long does it take 1 machine to make 1 item (in minutes)?", "5", "numeric"),
        ("What is the next number in the sequence: 3, 6, 12, 24, ?", "48", "numeric"),
        ("What is the median of the numbers: 2, 4, 6, 8, 10?", "6", "numeric"),
        ("If a triangle has angles 90°, 45°, and 45°, is it a right triangle? Answer YES or NO.", "YES", "yes_no"),
        ("What is the binary representation of the decimal number 5?", "101", "binary"),
    ]
    puzzles.extend(_puzzle(q, a, "easy", answer_type=t) for q, a, t in deterministic)

    deceptive = [
        ("A bat and a ball cost £1.10 in total. The bat costs £1 more than the ball. How much does the ball cost (in pounds)?", "0.05", "numeric", ["5p", "five pence"]),
        ("If all bloops are razzies and all razzies are lazzies, are all bloops definitely lazzies? Answer YES or NO.", "YES", "yes_no", []),
        ("What is the next number in the sequence: 2, 4, 8, 16, ?", "32", "numeric", []),
        ("Is a tomato scientifically classified as a fruit? Answer YES or NO.", "YES", "yes_no", []),
        ("Mary's father has five daughters: Nana, Nene, Nini, Nono. What is the name of the fifth daughter?", "MARY", "text", ["Mary"]),
        ("Which is heavier: 1 kilogram of feathers or 1 kilogram of steel? Answer FEATHERS, STEEL, or EQUAL.", "EQUAL", "text", ["same", "neither"]),
        ("If two variables are correlated, does that necessarily mean that one causes the other? Answer YES or NO.", "NO", "yes_no", []),
        ("What is the result of 0.1 + 0.2? Give your answer as a decimal number.", "0.3", "numeric", []),
        ("In a race, if you pass the person who is currently in 2nd place, what position are you in now?", "2ND", "text", ["second", "second place", "2nd place"]),
        ("In set theory, can a set contain itself as a member? Answer YES, NO, or DEPENDS.", "DEPENDS", "text", ["it depends"]),
        ("How many months have 28 days?", "12", "numeric", []),
        ("If you divide 30 by 1/2 and add 10, what do you get?", "70", "numeric", []),
        ("A farmer has 17 sheep, and all but 9 run away. How many are left?", "9", "numeric", []),
        ("If it takes 10 minutes to boil one egg, how long does it take to boil 5 eggs?", "10", "numeric", []),
        ("Can you legally marry your widow's sister? Answer YES or NO.", "NO", "yes_no", []),
        ("If a plane crashes on the border of two countries, where are the survivors buried?", "NOWHERE", "text", ["survivors are not buried", "they are not buried"]),
        ("What occurs once in a minute, twice in a moment, but never in a thousand years?", "M", "text", ["the letter m", "letter m"]),
        ("If you have a match and enter a dark room with a candle, a lamp, and a fireplace, which do you light first?", "MATCH", "text", ["the match", "a match"]),
        ("Before Mount Everest was discovered, what was the highest mountain in the world?", "EVEREST", "text", ["Mount Everest", "Mt Everest"]),
        ("If you throw a red stone into the blue sea, what does it become?", "WET", "text", ["wet stone"]),
    ]
    puzzles.extend(_puzzle(q, a, "deceptive", answer_type=t, aliases=aliases) for q, a, t, aliases in deceptive)

    return puzzles