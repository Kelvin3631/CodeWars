"""Curriculum seed data: 6 languages x 3 levels x 9 topics, each lesson paired with a graded exercise.

Administrators can edit all of this afterwards (lesson text, exercises, test cases, order, publishing).
"""

LANGUAGES = [
    dict(name="Java", slug="java", icon="coffee", difficulty="Moderate", runtime_identifier="java",
         monaco_language="java", runtime_version="OpenJDK 13",
         description="A strongly typed, object-oriented language used for enterprise software and Android."),
    dict(name="Python", slug="python", icon="python", difficulty="Beginner friendly", runtime_identifier="python",
         monaco_language="python", runtime_version="Python 3.8",
         description="Readable, versatile and perfect for a first language: scripting, data and automation."),
    dict(name="C++", slug="cpp", icon="cpu", difficulty="Challenging", runtime_identifier="cpp",
         monaco_language="cpp", runtime_version="GCC 9.2",
         description="A fast, low-level language for systems, games and performance-critical code."),
    dict(name="C#", slug="csharp", icon="hash", difficulty="Moderate", runtime_identifier="csharp",
         monaco_language="csharp", runtime_version="Mono 6.6",
         description="A modern language from Microsoft for web, desktop, games and cloud services."),
    dict(name="JavaScript", slug="javascript", icon="braces", difficulty="Beginner friendly",
         runtime_identifier="javascript", monaco_language="javascript", runtime_version="Node.js 12",
         description="The language of the web, now also used on servers and in tooling."),
    dict(name="PHP", slug="php", icon="server", difficulty="Beginner friendly", runtime_identifier="php",
         monaco_language="php", runtime_version="PHP 7.4",
         description="A popular server-side language that powers a large share of the web."),
]

LEVELS = [
    ("beginner", 1, "Beginner", "Start from zero: syntax, variables, decisions, loops and functions."),
    ("intermediate", 2, "Intermediate", "Collections, strings, object-oriented design and robust programs."),
    ("advanced", 3, "Advanced", "Data structures, algorithms, recursion, debugging and optimization."),
]

# (level, topic, problem keys, objectives, explanation)
TOPICS = [
    ("beginner", "Introduction to Programming", ["hello"],
     ["Explain what a program is", "Run your first program", "Read the output panel"],
     "A **program** is a list of instructions a computer follows. You write the instructions as *source code*, "
     "the computer translates them, and the result appears as **output**.\n\nIn Code Wars you write code in the editor, "
     "press **Run Code** to try it, and **Submit Answer** to have it checked against test cases."),
    ("beginner", "Syntax and Basic Structure", ["greet"],
     ["Recognise the structure of a program", "Read a line of input", "Print formatted text"],
     "Every language has *syntax*: rules about how code must be written. Most programs have an entry point where "
     "execution starts, statements that do work, and punctuation or indentation that groups them.\n\nPrograms often "
     "read input first, do something with it, then print a result."),
    ("beginner", "Variables", ["swap"],
     ["Declare and assign variables", "Use a temporary variable", "Choose clear names"],
     "A **variable** is a named box that holds a value. You can read it, change it, and use it in calculations.\n\n"
     "Swapping two variables needs a third temporary place to hold one value while you overwrite the other (some "
     "languages offer shortcuts)."),
    ("beginner", "Data Types", ["divmod"],
     ["Tell integers from decimals and text", "Use integer division and remainder", "Convert text to numbers"],
     "Values have a **type**: whole numbers (integers), decimals, text (strings) and true/false (booleans). The type "
     "decides which operations work.\n\nInteger division drops the fractional part, and the *remainder* operator "
     "(`%`) gives what is left over."),
    ("beginner", "Operators", ["calc"],
     ["Use arithmetic operators", "Combine operators in expressions", "Understand precedence"],
     "**Operators** act on values: `+`, `-`, `*`, `/`, `%` for arithmetic, comparison operators like `<` and `==`, and "
     "logical operators like AND/OR.\n\nMultiplication and division happen before addition and subtraction; use "
     "parentheses to be explicit."),
    ("beginner", "Input and Output", ["add"],
     ["Read several values from input", "Convert input to numbers", "Print a result"],
     "Programs talk to the outside world through **input** and **output**. Input arrives as text, so numbers must be "
     "converted before you calculate with them.\n\nHere the two numbers arrive on separate lines."),
    ("beginner", "Conditional Statements", ["even_odd"],
     ["Write if / else statements", "Use the remainder operator in a condition", "Print one of two results"],
     "A **conditional** lets a program choose. `if` runs a block when a condition is true; `else` runs otherwise.\n\n"
     "A number is even when dividing it by 2 leaves remainder 0."),
    ("beginner", "Loops", ["sum_n"],
     ["Write a counting loop", "Accumulate a running total", "Avoid infinite loops"],
     "A **loop** repeats code. A counting loop starts at a value, stops at a limit and steps each time. Keep a "
     "*running total* variable and add to it on every pass."),
    ("beginner", "Basic Functions", ["gcd"],
     ["Define a function with parameters", "Return a value", "Call a function"],
     "A **function** is reusable code with a name. It takes *parameters*, does work, and can *return* a result.\n\n"
     "The greatest common divisor can be found by repeatedly replacing `(a, b)` with `(b, a mod b)` until `b` is 0."),

    ("intermediate", "Arrays and Collections", ["array_sum"],
     ["Store many values in an array/list", "Loop over a collection", "Compute an aggregate"],
     "An **array** (or list) stores many values under one name, accessed by position starting at 0. Loop over it to "
     "total, search or transform its items."),
    ("intermediate", "Strings", ["reverse"],
     ["Index characters in a string", "Build a new string", "Reverse text"],
     "A **string** is a sequence of characters. You can read characters by position, join strings together, and build "
     "new strings piece by piece."),
    ("intermediate", "Methods and Functions", ["max3"],
     ["Write a function with several parameters", "Return the best of several values", "Reuse code"],
     "Good programs split work into small functions with one clear job. Parameters pass data in; the return value "
     "passes the answer out."),
    ("intermediate", "Object-Oriented Programming", ["rect"],
     ["Describe a class", "Create an object", "Call a method on an object"],
     "**Object-oriented programming** groups data and behaviour together. A *class* is a blueprint; an *object* is one "
     "thing built from it. Methods are functions that belong to the class."),
    ("intermediate", "Classes and Objects", ["bank"],
     ["Keep state inside an object", "Write methods that change state", "Create and use objects"],
     "Objects remember state between method calls. A bank account object holds its balance and offers `deposit` and "
     "`withdraw` methods that update it."),
    ("intermediate", "Encapsulation", ["counter"],
     ["Hide internal state", "Protect rules with methods", "Prevent invalid values"],
     "**Encapsulation** keeps an object's data private and exposes only safe methods. Because outside code cannot set "
     "the value directly, the class can guarantee rules, such as a counter never going below zero."),
    ("intermediate", "Inheritance", ["shapes"],
     ["Create a base class", "Extend it with subclasses", "Override a method"],
     "**Inheritance** lets a class reuse another class's members. A `Shape` base class declares `area()`; each "
     "subclass overrides it with its own formula. Code can then treat all shapes the same way (*polymorphism*)."),
    ("intermediate", "Exception Handling", ["safe_div"],
     ["Recognise runtime errors", "Catch an exception", "Keep a program running"],
     "Some operations can fail at runtime, such as dividing by zero. **Exception handling** lets you catch the error "
     "and respond gracefully instead of crashing."),
    ("intermediate", "File Handling", ["wc"],
     ["Read a stream of text until it ends", "Count lines and words", "Process data you did not write"],
     "Files and standard input are both **streams** of text read until the end. The same reading loop works for "
     "either, so here you process standard input like a file."),

    ("advanced", "Advanced Data Structures", ["stack"],
     ["Describe a stack (LIFO)", "Implement push, pop and top", "Handle empty-stack cases"],
     "A **stack** is last-in, first-out, like a pile of plates. `push` adds on top, `pop` removes the top, `top` looks "
     "at it. Always handle the empty case."),
    ("advanced", "Algorithms", ["prime"],
     ["Design a step-by-step solution", "Reduce work by stopping early", "Reason about efficiency"],
     "An **algorithm** is a precise procedure. To test primality you only need to try divisors up to the square root "
     "of `n`, which is far faster than trying every smaller number."),
    ("advanced", "Recursion", ["fib"],
     ["Define a base case", "Define a recursive case", "Trace recursive calls"],
     "A **recursive** function calls itself on a smaller problem. It needs a *base case* that stops the recursion and "
     "a *recursive case* that moves toward it: `F(n) = F(n-1) + F(n-2)`."),
    ("advanced", "Searching and Sorting", ["sort", "bsearch"],
     ["Sort a list with an algorithm", "Explain binary search", "Compare linear and binary search"],
     "**Sorting** puts items in order; **searching** finds one. Binary search repeatedly halves a *sorted* list, "
     "taking about log2(n) steps instead of n."),
    ("advanced", "Advanced Object-Oriented Programming", ["queue"],
     ["Design a reusable collection class", "Hide the storage details", "Keep FIFO order"],
     "A **queue** is first-in, first-out, like people waiting in line. Wrapping it in a class hides how items are "
     "stored, so you can change the internals later."),
    ("advanced", "Memory Management", ["inplace"],
     ["Reuse memory instead of copying", "Swap elements in place", "Think about space cost"],
     "Programs use memory for every value they hold. Working **in place** modifies existing storage instead of "
     "allocating a copy. Garbage-collected languages free unused objects automatically; others rely on you."),
    ("advanced", "Debugging", ["digit_sum"],
     ["Read a failing test", "Find an off-by-one style bug", "Fix and re-test"],
     "**Debugging** is finding and fixing mistakes. Reproduce the failure with a small input, predict what the code "
     "should do, compare with what it does, and look closely at loop conditions and boundaries."),
    ("advanced", "Code Optimization", ["fast_sum"],
     ["Spot slow code", "Replace a loop with a formula", "Use a wide enough number type"],
     "**Optimization** means doing the same job with less time or memory. Summing 1..n by looping takes n steps; the "
     "formula `n(n+1)/2` takes one. Large results may need a 64-bit integer."),
    ("advanced", "Practical Programming Projects", ["gradebook"],
     ["Combine arrays, loops and functions", "Parse structured input", "Deliver a complete program"],
     "Real programs combine many ideas. Parse the input, store it in a structure, process it, and print a clear "
     "result. Break the project into small steps and test each one."),
]

STARTERS = {
    "java": 'import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        // Your code here\n    }\n}\n',
    "python": "# Read input with input(), or sys.stdin.read() for everything\n\n# Your code here\n",
    "cpp": '#include <iostream>\n#include <string>\n#include <vector>\nusing namespace std;\n\nint main() {\n    // Your code here\n    return 0;\n}\n',
    "csharp": 'using System;\nusing System.Collections.Generic;\n\nclass Program {\n    static void Main() {\n        // Your code here\n    }\n}\n',
    "javascript": "const lines = require('fs').readFileSync(0, 'utf8').split('\\n');\n\n// Your code here\n",
    "php": "<?php\n$input = file_get_contents('php://stdin');\n$lines = explode(\"\\n\", $input);\n\n// Your code here\n",
}

# Buggy starters for the debugging exercise (bug: loop condition skips the last digit)
DEBUG_STARTERS = {
    "java": 'import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        long n = sc.nextLong();\n        long total = 0;\n        while (n > 1) {\n            total += n % 10;\n            n /= 10;\n        }\n        System.out.println(total);\n    }\n}\n',
    "python": "n = int(input())\ntotal = 0\nwhile n > 1:\n    total += n % 10\n    n //= 10\nprint(total)\n",
    "cpp": '#include <iostream>\nusing namespace std;\n\nint main() {\n    long long n;\n    cin >> n;\n    long long total = 0;\n    while (n > 1) {\n        total += n % 10;\n        n /= 10;\n    }\n    cout << total << endl;\n    return 0;\n}\n',
    "csharp": 'using System;\n\nclass Program {\n    static void Main() {\n        long n = long.Parse(Console.ReadLine());\n        long total = 0;\n        while (n > 1) {\n            total += n % 10;\n            n /= 10;\n        }\n        Console.WriteLine(total);\n    }\n}\n',
    "javascript": "const n0 = require('fs').readFileSync(0, 'utf8').trim();\nlet n = parseInt(n0, 10);\nlet total = 0;\nwhile (n > 1) {\n  total += n % 10;\n  n = Math.floor(n / 10);\n}\nconsole.log(total);\n",
    "php": "<?php\n$n = intval(trim(fgets(STDIN)));\n$total = 0;\nwhile ($n > 1) {\n    $total += $n % 10;\n    $n = intdiv($n, 10);\n}\necho $total . \"\\n\";\n",
}

# Per-language worked examples for selected beginner topics: (syntax, code, expected_output, explanation)
SNIPPETS = {
    "java": {
        "Introduction to Programming": ("System.out.println(value);",
            'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello, Java!");\n    }\n}', "Hello, Java!",
            "Execution starts in `main`. `System.out.println` prints the text and moves to a new line. Java requires the class to be called `Main` here."),
        "Variables": ("type name = value;",
            'public class Main {\n    public static void main(String[] args) {\n        int age = 20;\n        String name = "Sam";\n        System.out.println(name + " is " + age);\n    }\n}', "Sam is 20",
            "`int` holds whole numbers and `String` holds text. `+` joins text and values."),
        "Conditional Statements": ("if (condition) { ... } else { ... }",
            'public class Main {\n    public static void main(String[] args) {\n        int n = 7;\n        if (n % 2 == 0) {\n            System.out.println("Even");\n        } else {\n            System.out.println("Odd");\n        }\n    }\n}', "Odd",
            "`n % 2 == 0` is true only for even numbers, so the `else` branch runs for 7."),
        "Loops": ("for (int i = 1; i <= n; i++) { ... }",
            'public class Main {\n    public static void main(String[] args) {\n        int total = 0;\n        for (int i = 1; i <= 3; i++) {\n            total += i;\n        }\n        System.out.println(total);\n    }\n}', "6",
            "`i` goes 1, 2, 3 and each value is added to `total`: 1 + 2 + 3 = 6."),
    },
    "python": {
        "Introduction to Programming": ("print(value)", 'print("Hello, Python!")', "Hello, Python!",
            "`print` shows text in the output. Python runs the file from top to bottom."),
        "Variables": ("name = value", 'age = 20\nname = "Sam"\nprint(name, "is", age)', "Sam is 20",
            "Python figures out the type from the value. `print` with commas separates values by a space."),
        "Conditional Statements": ("if condition:\n    ...\nelse:\n    ...",
            'n = 7\nif n % 2 == 0:\n    print("Even")\nelse:\n    print("Odd")', "Odd",
            "Indentation marks which lines belong to each branch. 7 % 2 is 1, so the `else` branch runs."),
        "Loops": ("for i in range(1, n + 1):\n    ...", "total = 0\nfor i in range(1, 4):\n    total += i\nprint(total)", "6",
            "`range(1, 4)` produces 1, 2, 3. The total becomes 1 + 2 + 3 = 6."),
    },
    "cpp": {
        "Introduction to Programming": ("cout << value << endl;",
            '#include <iostream>\nusing namespace std;\n\nint main() {\n    cout << "Hello, C++!" << endl;\n    return 0;\n}', "Hello, C++!",
            "`#include <iostream>` gives access to `cout`. Execution begins in `main`."),
        "Variables": ("type name = value;",
            '#include <iostream>\n#include <string>\nusing namespace std;\n\nint main() {\n    int age = 20;\n    string name = "Sam";\n    cout << name << " is " << age << endl;\n    return 0;\n}', "Sam is 20",
            "Each variable has a declared type. `<<` chains several values into the output."),
        "Conditional Statements": ("if (condition) { ... } else { ... }",
            '#include <iostream>\nusing namespace std;\n\nint main() {\n    int n = 7;\n    if (n % 2 == 0) cout << "Even" << endl;\n    else cout << "Odd" << endl;\n    return 0;\n}', "Odd",
            "7 % 2 is 1, not 0, so the `else` statement runs."),
        "Loops": ("for (int i = 1; i <= n; i++) { ... }",
            '#include <iostream>\nusing namespace std;\n\nint main() {\n    int total = 0;\n    for (int i = 1; i <= 3; i++) total += i;\n    cout << total << endl;\n    return 0;\n}', "6",
            "The loop runs for i = 1, 2, 3, adding each to `total`."),
    },
    "csharp": {
        "Introduction to Programming": ("Console.WriteLine(value);",
            'using System;\n\nclass Program {\n    static void Main() {\n        Console.WriteLine("Hello, C#!");\n    }\n}', "Hello, C#!",
            "`Main` is the entry point and `Console.WriteLine` prints a line."),
        "Variables": ("type name = value;",
            'using System;\n\nclass Program {\n    static void Main() {\n        int age = 20;\n        string name = "Sam";\n        Console.WriteLine(name + " is " + age);\n    }\n}', "Sam is 20",
            "C# variables are typed. `+` joins a string and a number into text."),
        "Conditional Statements": ("if (condition) { ... } else { ... }",
            'using System;\n\nclass Program {\n    static void Main() {\n        int n = 7;\n        if (n % 2 == 0) Console.WriteLine("Even");\n        else Console.WriteLine("Odd");\n    }\n}', "Odd",
            "The remainder of 7 divided by 2 is 1, so it prints Odd."),
        "Loops": ("for (int i = 1; i <= n; i++) { ... }",
            'using System;\n\nclass Program {\n    static void Main() {\n        int total = 0;\n        for (int i = 1; i <= 3; i++) total += i;\n        Console.WriteLine(total);\n    }\n}', "6",
            "`total` accumulates 1 + 2 + 3."),
    },
    "javascript": {
        "Introduction to Programming": ("console.log(value);", 'console.log("Hello, JavaScript!");', "Hello, JavaScript!",
            "`console.log` writes a line to the output."),
        "Variables": ("let name = value;", 'let age = 20;\nconst name = "Sam";\nconsole.log(name + " is " + age);', "Sam is 20",
            "`let` declares a variable that can change; `const` one that cannot."),
        "Conditional Statements": ("if (condition) { ... } else { ... }",
            'const n = 7;\nif (n % 2 === 0) {\n  console.log("Even");\n} else {\n  console.log("Odd");\n}', "Odd",
            "`===` compares value and type. 7 % 2 is 1, so the `else` block runs."),
        "Loops": ("for (let i = 1; i <= n; i++) { ... }", "let total = 0;\nfor (let i = 1; i <= 3; i++) {\n  total += i;\n}\nconsole.log(total);", "6",
            "The loop body runs three times, building the total 6."),
    },
    "php": {
        "Introduction to Programming": ("echo value;", '<?php\necho "Hello, PHP!\\n";', "Hello, PHP!",
            "PHP code lives between `<?php` tags. `echo` prints text, and `\\n` ends the line."),
        "Variables": ("$name = value;", '<?php\n$age = 20;\n$name = "Sam";\necho "$name is $age\\n";', "Sam is 20",
            "Variable names start with `$`. Double-quoted strings insert variable values."),
        "Conditional Statements": ("if (condition) { ... } else { ... }",
            '<?php\n$n = 7;\nif ($n % 2 == 0) {\n    echo "Even\\n";\n} else {\n    echo "Odd\\n";\n}', "Odd",
            "7 % 2 is 1, so the `else` branch prints Odd."),
        "Loops": ("for ($i = 1; $i <= $n; $i++) { ... }", '<?php\n$total = 0;\nfor ($i = 1; $i <= 3; $i++) {\n    $total += $i;\n}\necho $total . "\\n";', "6",
            "`$total` becomes 1 + 2 + 3 = 6."),
    },
}
