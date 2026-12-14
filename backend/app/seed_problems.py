"""Language-agnostic coding problem bank (stdin -> stdout).

Expected outputs are produced by the reference implementation `ref` at seed time, so test data can
never drift from the problem definition. Each problem lists visible sample inputs and hidden inputs.
"""
import random

_rng = random.Random(20260101)  # deterministic hidden data


def _lines(s: str) -> list[str]:
    return s.replace("\r\n", "\n").split("\n")


def _ints(s: str) -> list[int]:
    return [int(x) for x in s.split()]


def _rand_list(n: int, lo: int = -50, hi: int = 99) -> list[int]:
    return [_rng.randint(lo, hi) for _ in range(n)]


def _nums_input(nums: list[int]) -> str:
    return f"{len(nums)}\n{' '.join(map(str, nums))}"


# ---------- reference solutions ----------
def r_hello(_): return "Hello, Code Wars!"
def r_greet(s): return f"Hello, {_lines(s)[0].strip()}!"
def r_swap(s): a, b = _ints(s); return f"{b} {a}"
def r_divmod(s): a, b = _ints(s); return f"{a // b} {a % b}"
def r_calc(s): a, b = _ints(s); return f"{a + b}\n{a - b}\n{a * b}"
def r_add(s): a, b = _ints(s); return str(a + b)
def r_even_odd(s): return "Even" if int(s) % 2 == 0 else "Odd"
def r_sum_n(s): n = int(s); return str(n * (n + 1) // 2)
def r_gcd(s):
    a, b = _ints(s)
    while b:
        a, b = b, a % b
    return str(a)
def r_array_sum(s): return str(sum(_ints(s)[1:]))
def r_reverse(s): return _lines(s)[0][::-1]
def r_max3(s): return str(max(_ints(s)))
def r_rect(s): w, h = _ints(s); return str(w * h)
def r_bank(s):
    ls = [l for l in _lines(s) if l.strip()]
    bal = int(ls[0])
    for l in ls[1:]:
        cmd, amt = l.split(); amt = int(amt)
        if cmd == "deposit":
            bal += amt
        elif cmd == "withdraw" and amt <= bal:
            bal -= amt
    return str(bal)
def r_counter(s):
    c, out = 0, []
    for l in [x.strip() for x in _lines(s) if x.strip()]:
        if l == "inc": c += 1
        elif l == "dec": c = max(0, c - 1)
        elif l == "get": out.append(str(c))
    return "\n".join(out)
def r_shapes(s):
    out = []
    for l in [x for x in _lines(s) if x.strip()]:
        p = l.split()
        if p[0] == "rect": out.append(str(int(p[1]) * int(p[2])))
        elif p[0] == "square": out.append(str(int(p[1]) ** 2))
        elif p[0] == "triangle": out.append(str(int(p[1]) * int(p[2]) // 2))
    return "\n".join(out)
def r_safe_div(s):
    a, b = _ints(s)
    return "Error: division by zero" if b == 0 else str(int(a / b) if (a % b == 0) else a // b)
def r_wc(s):
    text = s
    lines = [l for l in _lines(text) if l != ""] if text.strip() else []
    return f"{len(lines)} {len(text.split())}"
def r_stack(s):
    st, out = [], []
    for l in [x.strip() for x in _lines(s) if x.strip()]:
        p = l.split()
        if p[0] == "push": st.append(int(p[1]))
        elif p[0] == "pop":
            if st: st.pop()
        elif p[0] == "top": out.append(str(st[-1]) if st else "empty")
    return "\n".join(out)
def r_queue(s):
    q, out = [], []
    for l in [x.strip() for x in _lines(s) if x.strip()]:
        p = l.split()
        if p[0] == "enqueue": q.append(int(p[1]))
        elif p[0] == "dequeue": out.append(str(q.pop(0)) if q else "empty")
    return "\n".join(out)
def r_prime(s):
    n = int(s)
    if n < 2: return "Not prime"
    i = 2
    while i * i <= n:
        if n % i == 0: return "Not prime"
        i += 1
    return "Prime"
def r_fib(s):
    a, b = 0, 1
    for _ in range(int(s)): a, b = b, a + b
    return str(a)
def r_sort(s): return " ".join(map(str, sorted(_ints(s)[1:])))
def r_bsearch(s):
    ls = _lines(s); arr = _ints(ls[1]); t = int(ls[2])
    return str(arr.index(t)) if t in arr else "-1"
def r_inplace_reverse(s): return " ".join(map(str, _ints(s)[1:][::-1]))
def r_fast_sum(s): n = int(s); return str(n * (n + 1) // 2)
def r_digit_sum(s): return str(sum(int(c) for c in s.strip()))
def r_gradebook(s):
    ls = [l for l in _lines(s) if l.strip()]
    n = int(ls[0]); rows = [l.split() for l in ls[1:1 + n]]
    best = max(rows, key=lambda r: int(r[1]))  # first max wins on ties
    avg = sum(int(r[1]) for r in rows) // n
    return f"{best[0]}\n{avg}"


def _bank_sessions():
    return [
        "100\ndeposit 50\nwithdraw 30",
        "50\nwithdraw 80\ndeposit 10",
        "0\ndeposit 5\ndeposit 5\nwithdraw 10",
        "200\nwithdraw 200\nwithdraw 1",
    ]


PROBLEMS: dict[str, dict] = {
    "hello": dict(
        title="Say Hello", kind="output_based", ref=r_hello,
        description="Write a program that prints exactly `Hello, Code Wars!` followed by a newline.\n\n**Input:** none\n\n**Output:** `Hello, Code Wars!`",
        samples=[""], hidden=[""],
    ),
    "greet": dict(
        title="Greet the Student", kind="write_program", ref=r_greet,
        description="Read a name on one line and print `Hello, <name>!`.\n\n**Input:** one line containing a name\n\n**Output:** the greeting",
        samples=["Ada"], hidden=["Grace Hopper", "Linus"],
    ),
    "swap": dict(
        title="Swap Two Values", kind="write_program", ref=r_swap,
        description="Read two integers `a b` on one line and print them swapped as `b a`. Use variables to hold the values.\n\n**Input:** `a b`\n\n**Output:** `b a`",
        samples=["3 7"], hidden=["-5 12", "0 0", "100 -100"],
    ),
    "divmod": dict(
        title="Quotient and Remainder", kind="write_program", ref=r_divmod,
        description="Read two positive integers `a b` (b > 0). Print the integer quotient and the remainder separated by a space.\n\n**Input:** `a b`\n\n**Output:** `quotient remainder`",
        samples=["17 5"], hidden=["20 4", "3 7", "1000000 7"],
    ),
    "calc": dict(
        title="Operators at Work", kind="write_program", ref=r_calc,
        description="Read two integers `a b` on one line. Print three lines: `a + b`, `a - b`, and `a * b`.\n\n**Input:** `a b`\n\n**Output:** three lines",
        samples=["6 3"], hidden=["-4 9", "0 15", "12345 6789"],
    ),
    "add": dict(
        title="Add Two Numbers", kind="write_program", ref=r_add,
        description="Read two integers, **one per line**, and print their sum.\n\n**Input:** two lines, one integer each\n\n**Output:** the sum",
        samples=["5\n10"], hidden=["20\n30", "-5\n5", "-100\n-250", "2000000000\n1000000000"],
    ),
    "even_odd": dict(
        title="Even or Odd", kind="write_program", ref=r_even_odd,
        description="Read one integer. Print `Even` if it is even, otherwise print `Odd`.\n\n**Input:** one integer\n\n**Output:** `Even` or `Odd`",
        samples=["4", "7"], hidden=["0", "-3", "-8", "1001"],
    ),
    "sum_n": dict(
        title="Sum from 1 to N", kind="write_program", ref=r_sum_n,
        description="Read an integer `n` (1 ≤ n ≤ 1000). Use a loop to print the sum 1 + 2 + … + n.\n\n**Input:** `n`\n\n**Output:** the sum",
        samples=["5"], hidden=["1", "10", "100", "1000"],
    ),
    "gcd": dict(
        title="Greatest Common Divisor", kind="write_program", ref=r_gcd,
        description="Write a function that returns the greatest common divisor of two positive integers, then use it. \n\n**Input:** `a b`\n\n**Output:** the GCD",
        samples=["12 18"], hidden=["17 5", "100 75", "270 192", "7 7"],
    ),
    "array_sum": dict(
        title="Sum of an Array", kind="write_program", ref=r_array_sum,
        description="The first line has `n`, the second line has `n` integers. Store them in an array/list and print their sum.\n\n**Input:**\n```\nn\na1 a2 ... an\n```\n**Output:** the sum",
        samples=["5\n1 2 3 4 5"], hidden=[_nums_input(_rand_list(8)), _nums_input([-1, -2, -3]), _nums_input([42]), _nums_input(_rand_list(30))],
    ),
    "reverse": dict(
        title="Reverse a String", kind="write_program", ref=r_reverse,
        description="Read one line of text and print it reversed.\n\n**Input:** one line (letters, digits, spaces)\n\n**Output:** the reversed line",
        samples=["stressed"], hidden=["Code Wars", "a", "racecar", "Hello World 123"],
    ),
    "max3": dict(
        title="Largest of Three", kind="write_program", ref=r_max3,
        description="Write a method `max3(a, b, c)` that returns the largest value, then call it with the three integers read from one line.\n\n**Input:** `a b c`\n\n**Output:** the largest",
        samples=["3 9 4"], hidden=["-1 -5 -3", "7 7 7", "100 2 99", "0 -1 0"],
    ),
    "rect": dict(
        title="Rectangle Class", kind="practical", ref=r_rect,
        description="Create a `Rectangle` class with width and height and an `area()` method. Read `w h` and print the area using your class.\n\n**Input:** `w h`\n\n**Output:** the area",
        samples=["3 4"], hidden=["10 10", "1 99", "250 40"],
    ),
    "bank": dict(
        title="Bank Account", kind="practical", ref=r_bank,
        description="Model a `BankAccount` object. The first line is the starting balance. Each following line is `deposit X` or `withdraw X`. A withdrawal larger than the balance is ignored. Print the final balance.\n\n**Input:** starting balance, then commands until the end of input\n\n**Output:** the final balance",
        samples=["100\ndeposit 50\nwithdraw 30"], hidden=_bank_sessions(),
    ),
    "counter": dict(
        title="Protected Counter", kind="practical", ref=r_counter,
        description="Build a counter object whose value can only change through methods (encapsulation) and can never go below 0. Commands, one per line: `inc`, `dec`, `get`. Print the value for every `get`.\n\n**Input:** commands until the end of input\n\n**Output:** one line per `get`",
        samples=["inc\ninc\nget\ndec\nget"], hidden=["dec\nget\ninc\nget", "inc\ndec\ndec\ndec\nget\ninc\nget", "get\nget"],
    ),
    "shapes": dict(
        title="Shape Areas", kind="practical", ref=r_shapes,
        description="Use inheritance: a base `Shape` with an `area()` method and subclasses for each shape. Each input line is `rect w h`, `square s` or `triangle b h`. Print the area of each shape on its own line (`triangle` area is `b*h/2`; inputs always make it a whole number).\n\n**Input:** shapes until the end of input\n\n**Output:** one area per line",
        samples=["rect 3 4\nsquare 5\ntriangle 6 4"], hidden=["square 1\nsquare 12", "triangle 10 10\nrect 2 50\nsquare 9", "rect 7 7"],
    ),
    "safe_div": dict(
        title="Safe Division", kind="write_program", ref=r_safe_div,
        description="Read integers `a b` and print the integer result of `a / b` (rounded down). If `b` is 0, catch the error and print `Error: division by zero` instead of crashing. Use exception handling.\n\n**Input:** `a b`\n\n**Output:** the result or the error message",
        samples=["10 2", "7 0"], hidden=["9 4", "0 5", "5 0", "100 -3".replace("-3", "3")],
    ),
    "wc": dict(
        title="Count Lines and Words", kind="write_program", ref=r_wc,
        description="Read all of standard input as if it were a text file. Print the number of non-empty lines and the number of words, separated by a space.\n\n**Input:** several lines of text\n\n**Output:** `lines words`",
        samples=["the quick brown fox\njumps over\nthe lazy dog"], hidden=["one", "a b c\n\nd e", "hello world\nhello code wars\nbye"],
    ),
    "stack": dict(
        title="Build a Stack", kind="practical", ref=r_stack,
        description="Implement a stack. Commands (one per line): `push X`, `pop` (ignored if empty), `top` (prints the top value, or `empty`).\n\n**Input:** commands until the end of input\n\n**Output:** one line per `top`",
        samples=["push 3\npush 8\ntop\npop\ntop\npop\ntop"], hidden=["top", "push 1\npush 2\npush 3\npop\npop\ntop", "push 5\npop\npop\ntop\npush 9\ntop"],
    ),
    "prime": dict(
        title="Prime Check", kind="write_program", ref=r_prime,
        description="Read `n` and print `Prime` or `Not prime`. Remember 0 and 1 are not prime.\n\n**Input:** `n` (0 ≤ n ≤ 1,000,000)\n\n**Output:** `Prime` or `Not prime`",
        samples=["7", "10"], hidden=["0", "1", "2", "97", "100", "999983", "1000000"],
    ),
    "fib": dict(
        title="Recursive Fibonacci", kind="write_program", ref=r_fib,
        description="Using recursion, print the n-th Fibonacci number where F(0)=0, F(1)=1.\n\n**Input:** `n` (0 ≤ n ≤ 25)\n\n**Output:** F(n)",
        samples=["6"], hidden=["0", "1", "10", "20", "25"],
    ),
    "sort": dict(
        title="Sort Numbers", kind="write_program", ref=r_sort,
        description="The first line has `n`, the second has `n` integers. Print them in ascending order separated by spaces. Try writing a sorting algorithm yourself.\n\n**Input:**\n```\nn\na1 ... an\n```\n**Output:** sorted numbers",
        samples=["5\n5 2 9 1 3"], hidden=[_nums_input(_rand_list(10)), _nums_input([3, 3, 1, 1, 2]), _nums_input([7]), _nums_input(_rand_list(40))],
    ),
    "bsearch": dict(
        title="Binary Search", kind="write_program", ref=r_bsearch,
        description="Line 1: `n`. Line 2: `n` integers in ascending order (all different). Line 3: a target. Print the 0-based index of the target, or `-1` if absent. Use binary search.\n\n**Output:** the index or -1",
        samples=["5\n1 3 5 7 9\n7"], hidden=["5\n1 3 5 7 9\n4", "1\n10\n10", "6\n-20 -5 0 8 15 40\n-20", "6\n-20 -5 0 8 15 40\n40", "6\n-20 -5 0 8 15 40\n100"],
    ),
    "queue": dict(
        title="Build a Queue", kind="practical", ref=r_queue,
        description="Implement a queue as a class. Commands: `enqueue X` and `dequeue` (prints the removed value, or `empty`).\n\n**Input:** commands until the end of input\n\n**Output:** one line per `dequeue`",
        samples=["enqueue 1\nenqueue 2\ndequeue\ndequeue\ndequeue"], hidden=["dequeue", "enqueue 4\ndequeue\nenqueue 5\nenqueue 6\ndequeue\ndequeue"],
    ),
    "inplace": dict(
        title="Reverse In Place", kind="write_program", ref=r_inplace_reverse,
        description="Read `n` and `n` integers into an array. Reverse the array **in place** by swapping elements (no second array), then print it separated by spaces.\n\n**Input:**\n```\nn\na1 ... an\n```\n**Output:** the reversed array",
        samples=["4\n1 2 3 4"], hidden=["1\n5", "5\n9 8 7 6 5", _nums_input(_rand_list(12))],
    ),
    "digit_sum": dict(
        title="Debug: Sum of Digits", kind="debugging", ref=r_digit_sum,
        description="The program below should print the sum of the digits of a non-negative integer, but it contains a bug. Find it and fix it.\n\n**Input:** `n`\n\n**Output:** the digit sum",
        samples=["123"], hidden=["1", "100", "9", "99999", "0", "4096"],
    ),
    "fast_sum": dict(
        title="Optimize: Huge Sum", kind="write_program", ref=r_fast_sum,
        description="Print 1 + 2 + … + n for `n` up to 1,000,000,000. A simple loop is too slow and a 32-bit integer overflows, so find a better approach and use a 64-bit type.\n\n**Input:** `n`\n\n**Output:** the sum",
        samples=["10"], hidden=["1000000", "1000000000", "999999999"],
    ),
    "gradebook": dict(
        title="Project: Grade Book", kind="practical", ref=r_gradebook,
        description="Build a small grade book. Line 1 is `n`. Then `n` lines of `name score`. Print the name of the top scorer (the first one listed if tied) and, on the next line, the average score rounded down.\n\n**Input:**\n```\nn\nname score\n...\n```\n**Output:** two lines",
        samples=["3\nAda 90\nLin 75\nSam 90"], hidden=["1\nZed 50", "4\nA 10\nB 20\nC 30\nD 41", "2\nMia 100\nNoa 99"],
    ),
}


def build_cases(key: str) -> list[dict]:
    p = PROBLEMS[key]
    cases = []
    for i, inp in enumerate(p["samples"]):
        cases.append(dict(input_data=inp, expected_output=p["ref"](inp), is_hidden=False, points=1))
    for inp in p["hidden"]:
        cases.append(dict(input_data=inp, expected_output=p["ref"](inp), is_hidden=True, points=1))
    return cases
