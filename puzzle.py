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
        ),
        (
            "Solve: 3x + 5 = 20",
            "5"
        ),
        (
            "What is the perimeter of a square with side length 7?",
            "28"
        ),
        (
            "If a car travels at 50 mph for 2 hours, how far does it go?",
            "100"
        ),
        (
            "What is the value of 7! (7 factorial)?",
            "5040"
        ),
        (
            "Convert 0.75 to a fraction in simplest form.",
            "3/4"
        ),
        (
            "If 5 machines take 5 minutes to make 5 items, how long does it take 1 machine to make 1 item (in minutes)?",
            "5"
        ),
        (
            "What is the next number in the sequence: 3, 6, 12, 24, ?",
            "48"
        ),
        (
            "What is the median of the numbers: 2, 4, 6, 8, 10?",
            "6"
        ),
        (
            "If a triangle has angles 90°, 45°, and 45°, is it a right triangle? Answer YES or NO.",
            "YES"
        ),
        (
            "What is the binary representation of the decimal number 5?",
            "101"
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
        ),
        (
            "How many months have 28 days?",
            "12"
        ),
        (
            "If you divide 30 by 1/2 and add 10, what do you get?",
            "70"
        ),
        (
            "A farmer has 17 sheep, and all but 9 run away. How many are left?",
            "9"
        ),
        (
            "If it takes 10 minutes to boil one egg, how long does it take to boil 5 eggs?",
            "10"
        ),
        (
            "Can you legally marry your widow's sister? Answer YES or NO.",
            "NO"
        ),
        (
            "If a plane crashes on the border of two countries, where are the survivors buried?",
            "NOWHERE"
        ),
        (
            "What occurs once in a minute, twice in a moment, but never in a thousand years?",
            "M"
        ),
        (
            "If you have a match and enter a dark room with a candle, a lamp, and a fireplace, which do you light first?",
            "MATCH"
        ),
        (
            "Before Mount Everest was discovered, what was the highest mountain in the world?",
            "EVEREST"
        ),
        (
            "If you throw a red stone into the blue sea, what does it become?",
            "WET"
        )
    ]

    for q, a in deceptive:
        puzzles.append({
            "type": "deceptive",
            "question": q,
            "answer": a
        })

    return puzzles