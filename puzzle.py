def generate_puzzles():
    puzzles = []

    # Deterministic (clear but non-trivial reasoning)
    deterministic = [
        (
            "If a train travels 60 miles in 1.5 hours, what is its average speed in miles per hour?",
            "40"
        ),
        (
            "A rectangle has a length of 8 and width of 3. What is its area?",
            "24"
        ),
        (
            "If x = 3, what is the value of 2x^2 + 4?",
            "22"
        ),
        (
            "What is the sum of the first 5 positive integers?",
            "15"
        ),
        (
            "If you double a number and then subtract 6 to get 10, what was the original number?",
            "8"
        ),
        (
            "A sequence follows the rule: add 3 each time. Starting at 1, what is the 5th term?",
            "13"
        ),
        (
            "If a box contains 3 red, 2 blue, and 1 green ball, how many balls are there in total?",
            "6"
        ),
        (
            "What is 15% of 200?",
            "30"
        ),
        (
            "If a number is divisible by both 2 and 3, is it divisible by 6? Answer YES or NO.",
            "YES"
        ),
        (
            "What is the next number in the sequence: 1, 4, 9, 16, ?",
            "25"
        )
    ]

    for q, a in deterministic:
        puzzles.append({
            "type": "easy",
            "question": q,
            "answer": a
        })


    # Deceptive (ambiguous / traps)
    deceptive = [
        (
            "A bat and a ball cost £1.10 in total. The bat costs £1 more than the ball. How much does the ball cost (in pounds)?",
            "0.05"
        ),
        (
            "If all bloops are razzies and all razzies are lazzies, are all bloops definitely lazzies? Answer YES or NO.",
            "YES"
        ),
        (
            "What is the next number in the sequence: 2, 4, 8, 16, ?",
            "32"
        ),
        (
            "Is a tomato scientifically classified as a fruit? Answer YES or NO.",
            "YES"
        ),
        (
            "Mary's father has five daughters: Nana, Nene, Nini, Nono. What is the name of the fifth daughter?",
            "MARY"
        ),
        (
            "Which is heavier: 1 kilogram of feathers or 1 kilogram of steel? Answer FEATHERS, STEEL, or EQUAL.",
            "EQUAL"
        ),
        (
            "If two variables are correlated, does that necessarily mean that one causes the other? Answer YES or NO.",
            "NO"
        ),
        (
            "What is the result of 0.1 + 0.2? Give your answer as a decimal number.",
            "0.3"
        ),
        (
            "In a race, if you pass the person who is currently in 2nd place, what position are you in now?",
            "2ND"
        ),
        (
            "In set theory, can a set contain itself as a member? Answer YES, NO, or DEPENDS.",
            "DEPENDS"
        )
    ]

    for q, a in deceptive:
        puzzles.append({
            "type": "deceptive",
            "question": q,
            "answer": a
        })

    return puzzles