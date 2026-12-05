"""MCQ bank. Each item: (skill, difficulty 1-3, question, [options], correct_index, explanation)."""

QUESTIONS = [
# ---- Python
("python", 1, "What is the output of print(type([]))?", ["<class 'list'>", "<class 'tuple'>", "<class 'array'>", "list"], 0, "[] is a list literal, so type() returns <class 'list'>."),
("python", 1, "Which of these built-in types is mutable?", ["tuple", "str", "list", "frozenset"], 2, "Lists can be changed in place; tuples, strings and frozensets cannot."),
("python", 2, "What does len({1, 2, 2, 3}) return?", ["4", "3", "2", "Error"], 1, "A set stores unique elements, so the duplicate 2 is dropped."),
("python", 3, "What is printed?\n\ndef f(a, b=[]):\n    b.append(a)\n    return b\nprint(f(1), f(2))", ["[1] [2]", "[1] [1, 2]", "[1, 2] [1, 2]", "Error"], 2, "The default list is created once and shared, so both calls return the same list object."),
# ---- Java
("java", 1, "Which keyword prevents a class from being inherited in Java?", ["static", "final", "abstract", "private"], 1, "A final class cannot be subclassed."),
("java", 1, "What is the default value of an uninitialised int instance variable?", ["null", "0", "undefined", "-1"], 1, "Numeric instance fields default to 0."),
("java", 2, "Which collection does NOT allow duplicate elements?", ["ArrayList", "LinkedList", "HashSet", "Vector"], 2, "Set implementations such as HashSet reject duplicates."),
("java", 3, "What happens if you call t.run() instead of t.start() on a Thread?", ["A new thread starts", "run() executes in the calling thread", "Compile error", "IllegalThreadStateException"], 1, "start() creates a new thread; run() is a normal method call."),
# ---- C++
("cpp", 1, "Which operator accesses a member through a pointer in C++?", [".", "->", "::", "&"], 1, "ptr->member is shorthand for (*ptr).member."),
("cpp", 2, "Why make a base-class destructor virtual?", ["Faster deletion", "So derived objects are destroyed correctly via a base pointer", "To prevent copying", "For template specialisation"], 1, "Without it, deleting through a base pointer skips the derived destructor."),
("cpp", 3, "What is the size of an empty class object in C++?", ["0 bytes", "1 byte", "4 bytes", "8 bytes"], 1, "Each object needs a unique address, so the minimum size is 1 byte."),
# ---- JavaScript
("javascript", 1, "Which is NOT a primitive type in JavaScript?", ["string", "boolean", "object", "symbol"], 2, "object is a reference type."),
("javascript", 2, "What does typeof null return?", ["'null'", "'undefined'", "'object'", "'number'"], 2, "A historical quirk: typeof null is 'object'."),
("javascript", 2, "What is the value of 0.1 + 0.2 === 0.3 ?", ["true", "false", "NaN", "TypeError"], 1, "Floating-point rounding makes the sum 0.30000000000000004."),
("javascript", 3, "What is logged?\nfor (var i = 0; i < 3; i++) setTimeout(() => console.log(i), 0);", ["0 1 2", "3 3 3", "0 0 0", "undefined x3"], 1, "var is function-scoped, so all callbacks see the final i = 3."),
# ---- HTML/CSS
("html_css", 1, "Which tag defines the largest heading?", ["<h6>", "<head>", "<h1>", "<heading>"], 2, "<h1> is the top-level heading."),
("html_css", 1, "Which CSS property sets the space between an element's border and its content?", ["margin", "padding", "gap", "outline"], 1, "Padding is inside the border; margin is outside."),
("html_css", 2, "In a flex container, which property aligns items along the main axis?", ["align-items", "justify-content", "flex-wrap", "align-content"], 1, "justify-content works on the main axis."),
# ---- React
("react", 1, "Which hook manages local state in a function component?", ["useEffect", "useState", "useRef", "useMemo"], 1, "useState returns the state value and a setter."),
("react", 2, "Why do list items need a key prop?", ["For styling", "So React can identify which items changed", "HTML requires it", "For sorting"], 1, "Keys let React reconcile lists efficiently."),
("react", 3, "When does useEffect(fn, []) run?", ["Every render", "Once, after the first render", "Never", "Before the first render"], 1, "An empty dependency array runs the effect after mount only."),
# ---- Node
("nodejs", 1, "Node.js runs JavaScript on which engine?", ["SpiderMonkey", "V8", "Chakra", "JavaScriptCore"], 1, "Node.js is built on Chrome's V8 engine."),
("nodejs", 1, "Which core module creates an HTTP server?", ["fs", "http", "path", "os"], 1, "http.createServer() creates a server."),
("nodejs", 2, "How does Node.js handle concurrent I/O?", ["One thread per request", "Single-threaded event loop with non-blocking I/O", "Blocks until I/O finishes", "Only via Worker threads"], 1, "The event loop delegates I/O and runs callbacks when ready."),
# ---- SQL
("sql", 1, "Which clause filters rows AFTER aggregation?", ["WHERE", "HAVING", "GROUP BY", "ORDER BY"], 1, "HAVING filters groups; WHERE filters rows before grouping."),
("sql", 1, "Which JOIN keeps all rows from the left table?", ["INNER JOIN", "LEFT JOIN", "CROSS JOIN", "SELF JOIN"], 1, "LEFT JOIN keeps unmatched left rows with NULLs on the right."),
("sql", 2, "What does COUNT(column) ignore?", ["Duplicates", "NULL values", "Zeros", "Empty strings"], 1, "COUNT(column) counts only non-NULL values."),
("sql", 3, "Which query returns the second-highest salary?", ["SELECT MAX(salary) FROM e WHERE salary < (SELECT MAX(salary) FROM e)", "SELECT MIN(salary) FROM e", "SELECT salary FROM e LIMIT 2", "SELECT SECOND(salary) FROM e"], 0, "Take the max of values smaller than the overall max."),
# ---- DBMS
("dbms", 1, "Which normal form removes partial dependencies?", ["1NF", "2NF", "3NF", "BCNF"], 1, "2NF removes partial dependency on part of a composite key."),
("dbms", 2, "In ACID, what does 'I' stand for?", ["Integrity", "Isolation", "Indexing", "Idempotence"], 1, "Isolation: concurrent transactions don't interfere."),
("dbms", 3, "Reading another transaction's uncommitted data is called?", ["Lost update", "Dirty read", "Phantom read", "Write skew"], 1, "A dirty read sees uncommitted changes."),
# ---- OS
("os", 1, "Which scheduling algorithm can starve long jobs?", ["Round Robin", "Shortest Job First", "FCFS", "None of these"], 1, "SJF keeps favouring short jobs."),
("os", 2, "Which is NOT a necessary condition for deadlock?", ["Mutual exclusion", "Hold and wait", "Preemption", "Circular wait"], 2, "Deadlock needs NO preemption; preemption would break it."),
("os", 3, "What is thrashing?", ["CPU overheating", "Excessive paging that cuts CPU utilisation", "Disk fragmentation", "Too many threads"], 1, "The system spends more time swapping pages than executing."),
# ---- Networks
("networks", 1, "Which OSI layer handles routing?", ["Data link", "Network", "Transport", "Session"], 1, "The network layer (IP) routes packets."),
("networks", 1, "DNS primarily resolves?", ["IP to MAC", "Domain names to IP addresses", "Ports to processes", "URLs to files"], 1, "DNS maps names to IP addresses."),
("networks", 2, "Which protocol is connectionless?", ["TCP", "UDP", "FTP", "SMTP"], 1, "UDP sends datagrams without a handshake."),
("networks", 3, "Which TCP mechanism prevents overloading the network?", ["Congestion control", "Checksum", "Port numbers", "ARP"], 0, "Congestion control (slow start, AIMD) adapts the sending rate."),
# ---- DSA
("dsa", 1, "Time complexity of binary search on a sorted array?", ["O(n)", "O(log n)", "O(n log n)", "O(1)"], 1, "Each step halves the search space."),
("dsa", 1, "Which data structure is used for BFS?", ["Stack", "Queue", "Heap", "Tree"], 1, "BFS explores level by level using a queue."),
("dsa", 2, "Worst-case time complexity of quicksort?", ["O(n log n)", "O(n^2)", "O(n)", "O(log n)"], 1, "Bad pivots give O(n^2)."),
("dsa", 2, "Which structure offers O(1) average-time lookup by key?", ["Hash table", "Balanced BST", "Linked list", "Sorted array"], 0, "Hash tables give average O(1) lookups."),
("dsa", 3, "Detecting a cycle in a linked list using O(1) extra space uses:", ["A hash set", "Floyd's slow/fast pointers", "Recursion", "Sorting"], 1, "Fast and slow pointers meet inside a cycle."),
# ---- OOP
("oop", 1, "Bundling data with methods and restricting direct access is called?", ["Inheritance", "Encapsulation", "Polymorphism", "Recursion"], 1, "That is encapsulation."),
("oop", 2, "Method overriding is an example of?", ["Compile-time polymorphism", "Runtime polymorphism", "Encapsulation", "Overloading"], 1, "The overridden method is chosen at runtime."),
("oop", 2, "Which relationship is 'has-a'?", ["Inheritance", "Composition", "Overriding", "Interface"], 1, "Composition means one object contains another."),
# ---- Git
("git", 1, "Which command creates a branch and switches to it?", ["git branch -m", "git checkout -b", "git merge", "git stash"], 1, "git checkout -b <name> (or git switch -c)."),
("git", 2, "What does git rebase do?", ["Deletes commits", "Reapplies commits on top of another base", "Pushes to remote", "Creates a tag"], 1, "Rebase replays your commits onto a new base."),
("git", 2, "Which command shows one-line commit history?", ["git log --oneline", "git status", "git diff", "git show"], 0, "--oneline compresses each commit to one line."),
# ---- ML
("machine_learning", 1, "Which is a supervised learning algorithm?", ["K-means", "Linear regression", "PCA", "Apriori"], 1, "Linear regression learns from labelled data."),
("machine_learning", 2, "Overfitting means the model:", ["Performs poorly on training data", "Does well on training data but poorly on unseen data", "Is too simple", "Has no parameters"], 1, "It memorises noise instead of generalising."),
("machine_learning", 3, "Best metric family for a heavily imbalanced classification problem?", ["Accuracy", "Precision/recall and F1", "MSE", "R-squared"], 1, "Accuracy hides poor minority-class performance."),
# ---- Statistics
("statistics", 1, "Median of 3, 7, 1, 9, 5?", ["5", "7", "3", "25"], 0, "Sorted: 1, 3, 5, 7, 9; the middle value is 5."),
("statistics", 2, "P(A)=0.4, P(B)=0.5, independent. P(A and B)?", ["0.9", "0.2", "0.1", "0.45"], 1, "Multiply for independent events: 0.4 x 0.5."),
("statistics", 3, "A p-value below 0.05 typically means:", ["The null hypothesis is true", "Reject the null at the 5% level", "The effect is large", "The test is invalid"], 1, "It's evidence against the null, not a measure of effect size."),
# ---- Aptitude: quant
("aptitude_quant", 1, "Cost price 400, selling price 500. Profit percentage?", ["20%", "25%", "15%", "30%"], 1, "Profit 100 on cost 400 = 25%."),
("aptitude_quant", 2, "A 120 m train crosses a pole in 6 s. Speed in km/h?", ["60", "72", "80", "90"], 1, "120/6 = 20 m/s = 72 km/h."),
("aptitude_quant", 2, "6 workers finish a job in 10 days. Days needed by 4 workers?", ["12", "15", "18", "20"], 1, "Work = 60 man-days; 60/4 = 15."),
("aptitude_quant", 3, "Two pipes fill a tank in 12 and 15 minutes. Together they fill it in?", ["6 min", "6 2/3 min", "7 min", "27 min"], 1, "1/12 + 1/15 = 3/20, so 20/3 = 6 2/3 min."),
# ---- Aptitude: logical
("aptitude_logical", 1, "Next in the series: 2, 6, 12, 20, 30, ?", ["40", "42", "44", "36"], 1, "Differences are 4, 6, 8, 10, 12: next is 42."),
("aptitude_logical", 2, "If CAT = 24 and DOG = 26 (sum of letter positions), BAT = ?", ["21", "22", "23", "24"], 2, "B(2)+A(1)+T(20) = 23."),
("aptitude_logical", 2, "All roses are flowers. Some flowers fade. Which definitely follows?", ["All roses fade", "Some roses fade", "Roses are flowers", "No flowers are roses"], 2, "Only the first premise guarantees that roses are flowers."),
("aptitude_logical", 3, "A is B's sister. B is C's father. C is D's mother. A is D's:", ["Aunt", "Grandmother", "Great-aunt", "Cousin"], 2, "A is C's aunt, so D's great-aunt."),
# ---- Aptitude: verbal
("aptitude_verbal", 1, "Synonym of 'ephemeral':", ["Lasting", "Short-lived", "Ancient", "Heavy"], 1, "Ephemeral means lasting a very short time."),
("aptitude_verbal", 1, "Choose the correct sentence.", ["He don't like tea.", "He doesn't likes tea.", "He doesn't like tea.", "He not like tea."], 2, "With 'doesn't' the main verb stays in base form."),
("aptitude_verbal", 2, "Antonym of 'candid':", ["Honest", "Evasive", "Frank", "Open"], 1, "Candid means frank; evasive is the opposite."),
]

# Mock-interview bank: (kind, skill, question, expected keywords)
INTERVIEW_QUESTIONS = [
    ("hr", None, "Tell me about yourself.", ["education", "project", "skill", "internship", "interest", "goal", "strength", "college", "learn"]),
    ("hr", None, "Why should we hire you?", ["skill", "learn", "contribute", "team", "project", "value", "motivated", "company", "role"]),
    ("hr", None, "Where do you see yourself in five years?", ["grow", "learn", "role", "lead", "skill", "contribute", "company", "responsib", "goal"]),
    ("hr", None, "What are your greatest strengths and one weakness?", ["strength", "weakness", "improve", "example", "learn", "working on", "feedback", "overcome"]),
    ("hr", None, "Why do you want to join our company?", ["research", "product", "culture", "growth", "values", "learn", "role", "contribute", "mission"]),
    ("behavioral", None, "Describe a time you handled a conflict within a team.", ["situation", "task", "action", "result", "team", "listen", "resolve", "communicat", "outcome"]),
    ("behavioral", None, "Tell me about a project where you faced a major challenge. How did you overcome it?", ["challenge", "problem", "solution", "action", "result", "learn", "team", "deadline", "outcome"]),
    ("behavioral", None, "Describe a time you failed. What did you learn?", ["failed", "mistake", "learn", "improve", "action", "result", "feedback", "changed", "next time"]),
    ("technical", "python", "Explain the difference between a list and a tuple in Python.", ["mutable", "immutable", "tuple", "list", "hashable", "dictionary key", "memory", "performance"]),
    ("technical", "python", "What are decorators in Python and where would you use them?", ["function", "wrapper", "higher-order", "logging", "authentication", "closure", "decorator", "@"]),
    ("technical", "java", "Explain how HashMap works internally.", ["hash", "bucket", "collision", "equals", "hashcode", "linked list", "tree", "resize", "load factor"]),
    ("technical", "java", "Abstract class vs interface: what is the difference?", ["multiple inheritance", "default method", "abstract method", "constructor", "implements", "extends", "state"]),
    ("technical", "dsa", "Explain BFS vs DFS with use cases.", ["queue", "stack", "level", "shortest path", "recursion", "visited", "graph", "complexity"]),
    ("technical", "dsa", "How would you detect a cycle in a linked list?", ["slow", "fast", "pointer", "floyd", "hash set", "o(1)", "space", "meet"]),
    ("technical", "sql", "Explain the different types of SQL joins.", ["inner", "left", "right", "full", "cross", "matching", "null", "on"]),
    ("technical", "sql", "What is an index and when can it hurt performance?", ["b-tree", "lookup", "write", "insert", "update", "overhead", "selectivity", "scan"]),
    ("technical", "dbms", "What is normalization and why do we use it?", ["redundancy", "anomaly", "1nf", "2nf", "3nf", "dependency", "trade-off", "denormalization"]),
    ("technical", "dbms", "Explain ACID properties with an example.", ["atomicity", "consistency", "isolation", "durability", "transaction", "rollback", "commit", "bank"]),
    ("technical", "os", "Difference between a process and a thread?", ["address space", "memory", "context switch", "lightweight", "shared", "stack", "heap", "isolation"]),
    ("technical", "os", "What is a deadlock and how can it be prevented?", ["mutual exclusion", "hold and wait", "no preemption", "circular wait", "ordering", "avoidance", "banker", "resource"]),
    ("technical", "networks", "What happens when you type a URL into a browser and press Enter?", ["dns", "tcp", "handshake", "http", "tls", "server", "render", "ip", "response"]),
    ("technical", "oop", "Explain the four pillars of OOP with examples.", ["encapsulation", "inheritance", "polymorphism", "abstraction", "example", "class", "object"]),
    ("technical", "javascript", "What is a closure in JavaScript?", ["function", "lexical", "scope", "outer", "variable", "private", "callback", "memory"]),
    ("technical", "react", "Explain props vs state in React.", ["immutable", "parent", "component", "re-render", "local", "hook", "usestate", "pass"]),
    ("technical", "machine_learning", "Explain the bias-variance trade-off.", ["underfitting", "overfitting", "complexity", "training", "validation", "regularization", "generalization", "bias", "variance"]),
    ("technical", "statistics", "What is a p-value and how do you interpret it?", ["null hypothesis", "probability", "significance", "0.05", "reject", "evidence", "extreme", "test"]),
    ("technical", "git", "What is the difference between git merge and git rebase?", ["history", "linear", "commit", "branch", "conflict", "merge commit", "rewrite", "public"]),
    ("technical", "docker", "How is a container different from a virtual machine?", ["kernel", "isolation", "image", "lightweight", "hypervisor", "os", "portable", "startup"]),
    ("technical", "aws", "Explain the difference between EC2 and Lambda.", ["server", "serverless", "scaling", "pay", "event", "instance", "managed", "execution", "cost"]),
]
