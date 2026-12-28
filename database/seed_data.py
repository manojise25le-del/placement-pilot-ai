"""
Seed data for PlacementPilot AI.

Populates SQLite with popular Indian & global placement companies
(TCS, Infosys, Wipro, Accenture, Cognizant, Zoho, Amazon) and a curated
bank of Technical & HR interview questions across roles and difficulties.
"""

from pathlib import Path
from typing import Optional

from database.db import get_connection
from database.repository import create_student, get_student_by_email

COMPANIES = [
    {
        "name": "TCS",
        "industry": "IT Services & Consulting",
        "hiring_focus": "Core Java/Python fundamentals, OOPs, SQL queries, SDLC, and communication clarity",
        "interview_style": "Structured and fundamentals-oriented; probes project ownership, core CS concepts, and adaptability.",
        "description": "Tata Consultancy Services conducts NQT/Digital/Prime interviews focusing on clean programming basics, DBMS, and project clarity.",
    },
    {
        "name": "Infosys",
        "industry": "IT Services & Digital Transformation",
        "hiring_focus": "DBMS & SQL joins, OOP principles, problem-solving logic, and behavioral fitment",
        "interview_style": "Friendly yet detail-oriented; expects clear explanation of final-year/mini projects and core concepts.",
        "description": "Infosys campus hiring (SE / DSE / SP) evaluates algorithmic thinking, clean coding concepts, and structured communication.",
    },
    {
        "name": "Wipro",
        "industry": "Technology Services & Engineering",
        "hiring_focus": "Programming basics, exception handling, collections/data structures, OS & networking basics",
        "interview_style": "Concept verification with scenario-based questions and steady HR evaluation.",
        "description": "Wipro Elite/Turbo hiring looks for reliable fundamentals across language syntax, debugging, and teamwork.",
    },
    {
        "name": "Accenture",
        "industry": "Global Consulting & Technology",
        "hiring_focus": "Full-stack awareness, Python/Java basics, cloud/Agile concepts, and client-facing communication",
        "interview_style": "Conversational and scenario-driven; values clarity of thought, teamwork stories, and practical project demos.",
        "description": "Accenture ASE/AASE interviews blend technical fundamentals with situational judgment and communication skills.",
    },
    {
        "name": "Cognizant",
        "industry": "Digital Engineering & Consulting",
        "hiring_focus": "Java/Python core, SQL normalization & queries, web basics, and logical reasoning",
        "interview_style": "Balanced technical + HR evaluation checking readiness for enterprise delivery teams.",
        "description": "Cognizant GenC / GenC Next focuses on clean coding concepts, SQL queries, and problem-solving approach.",
    },
    {
        "name": "Zoho",
        "industry": "SaaS & Product Engineering",
        "hiring_focus": "Strong DSA logic, modular code design, memory/time complexity, and deep CS fundamentals",
        "interview_style": "Hands-on problem-solving and deep 'why' follow-ups rather than memorized definitions.",
        "description": "Zoho product engineering interviews emphasize clean logic, algorithmic efficiency, and practical engineering sense.",
    },
    {
        "name": "Amazon",
        "industry": "Cloud & E-Commerce Product",
        "hiring_focus": "Data Structures & Algorithms, scalable system thinking, and Leadership Principles (STAR method)",
        "interview_style": "High bar for complexity analysis, edge cases, and behavioral depth using the STAR framework.",
        "description": "Amazon SDE campus interviews combine DSA coding depth with Leadership Principles behavioral questions.",
    },
]


QUESTIONS = [
    # --- TCS ---
    {
        "company_name": "TCS",
        "role": "Java Developer",
        "difficulty": "Easy",
        "interview_type": "Technical",
        "topic": "OOP Concepts",
        "question_text": "Explain the four pillars of Object-Oriented Programming in Java with a real-world example.",
        "expected_points": "Encapsulation (data hiding with private fields + getters/setters), Inheritance (reusing behavior via extends), Polymorphism (overloading & overriding), Abstraction (abstract classes/interfaces).",
        "sample_answer": "The four OOP pillars are Encapsulation, Inheritance, Polymorphism, and Abstraction. For example, in a banking app, an Account class hides balance using private variables (Encapsulation), SavingsAccount extends Account (Inheritance), calculateInterest behaves differently per account type (Polymorphism), and an abstract PaymentService hides internal gateway logic (Abstraction).",
    },
    {
        "company_name": "TCS",
        "role": "Java Developer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "topic": "Java Collections",
        "question_text": "What is the difference between ArrayList and LinkedList in Java, and when would you choose one over the other?",
        "expected_points": "ArrayList uses dynamic array (O(1) random access, slower middle insert/delete); LinkedList uses doubly-linked list (O(1) ends/iterator insert/delete, O(n) random access, higher memory per node).",
        "sample_answer": "ArrayList is backed by a resizable array, giving O(1) index-based access, so it is ideal when reads are frequent. LinkedList uses a doubly linked list with node pointers, making insertions and deletions at ends faster without shifting elements, though random access takes O(n) and it uses extra memory per node.",
    },
    {
        "company_name": "TCS",
        "role": "Java Developer",
        "difficulty": "Hard",
        "interview_type": "Technical",
        "topic": "Java Concurrency & Memory",
        "question_text": "How does HashMap work internally in Java, and what happens during a hash collision in Java 8+?",
        "expected_points": "hashCode() computes bucket index, equals() compares keys, buckets hold linked list nodes that convert to balanced red-black tree (treeify threshold 8) in Java 8+, resizing/load factor 0.75.",
        "sample_answer": "HashMap stores key-value pairs in an array of buckets. It uses key.hashCode() to find the bucket index and equals() to match exact keys. When collisions happen, entries form a linked list, and in Java 8+, once a bucket reaches 8 nodes (and table capacity >= 64), it converts to a balanced Red-Black tree for O(log n) worst-case lookup. When size exceeds capacity * 0.75, it resizes.",
    },
    {
        "company_name": "TCS",
        "role": "Python Developer",
        "difficulty": "Easy",
        "interview_type": "Technical",
        "topic": "Python Core",
        "question_text": "What is the difference between a list, tuple, and set in Python? Give a practical use case for each.",
        "expected_points": "List is mutable & ordered; Tuple is immutable & ordered (faster, hashable if elements hashable); Set is mutable, unordered, stores unique elements for fast O(1) membership checks.",
        "sample_answer": "A list is ordered and mutable, useful for dynamic collections like shopping cart items. A tuple is ordered and immutable, ideal for fixed records such as (latitude, longitude) or dictionary keys. A set is unordered and stores only unique values, making it great for deduplication and fast O(1) membership checks.",
    },
    {
        "company_name": "TCS",
        "role": "Software Engineer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "topic": "SQL & Databases",
        "question_text": "Explain the difference between INNER JOIN, LEFT JOIN, and the WHERE vs HAVING clause in SQL.",
        "expected_points": "INNER JOIN returns matching rows in both tables; LEFT JOIN returns all left rows plus matching right rows (NULL otherwise); WHERE filters rows before grouping while HAVING filters aggregated groups.",
        "sample_answer": "INNER JOIN returns only rows with matching keys in both tables, whereas LEFT JOIN returns all rows from the left table and matched rows from the right (with NULLs where there is no match). WHERE filters individual rows before GROUP BY executes, while HAVING filters grouped results after aggregation like COUNT or AVG.",
    },
    {
        "company_name": "TCS",
        "role": "General",
        "difficulty": "Easy",
        "interview_type": "HR",
        "topic": "Behavioral / HR",
        "question_text": "Tell me about yourself and why you want to start your career with TCS.",
        "expected_points": "Clear academic/technical summary, highlight 1-2 projects, genuine interest in TCS scale/training/enterprise domains, confident and concise delivery.",
        "sample_answer": "I am a final-year Information Science student with strong foundations in Java, Python, and SQL. Recently I built a smart campus web app where I handled backend APIs and database design. I want to join TCS because of its structured onboarding, diverse global enterprise projects, and long-term learning culture where I can contribute quickly.",
    },

    # --- Infosys ---
    {
        "company_name": "Infosys",
        "role": "Python Developer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "topic": "Python Core",
        "question_text": "Explain Python decorators and generators. Where would you use them in a real project?",
        "expected_points": "Decorators wrap functions to add reusable behavior (logging, auth, timing) without altering source; Generators yield items lazily using `yield` saving memory for large streams/files.",
        "sample_answer": "A decorator is a higher-order function that wraps another function to add cross-cutting behavior like authentication checks or execution logging. A generator uses the `yield` keyword to produce values lazily one at a time without loading an entire dataset into memory, which is useful when reading large log files or streaming database records.",
    },
    {
        "company_name": "Infosys",
        "role": "Java Developer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "topic": "Exception Handling",
        "question_text": "What is the difference between checked and unchecked exceptions in Java, and how does try-with-resources work?",
        "expected_points": "Checked exceptions are verified at compile time (e.g., IOException); Unchecked extend RuntimeException and occur at runtime (NullPointerException); try-with-resources auto-closes AutoCloseable resources.",
        "sample_answer": "Checked exceptions like IOException must be handled with try-catch or declared via throws at compile time. Unchecked exceptions extend RuntimeException, such as NullPointerException, and indicate logic bugs caught at runtime. Try-with-resources automatically closes resources implementing AutoCloseable when the try block exits, preventing memory or connection leaks.",
    },
    {
        "company_name": "Infosys",
        "role": "Software Engineer",
        "difficulty": "Easy",
        "interview_type": "Technical",
        "topic": "DBMS & Normalization",
        "question_text": "What is database normalization, and why do we use 1NF, 2NF, and 3NF?",
        "expected_points": "Reduces redundancy and update/insert/delete anomalies; 1NF atomic values, 2NF no partial dependency on composite key, 3NF no transitive dependency on non-key attributes.",
        "sample_answer": "Normalization organizes relational tables to eliminate duplicate data and prevent insertion, update, and deletion anomalies. 1NF ensures atomic column values, 2NF removes partial dependencies on part of a composite primary key, and 3NF removes transitive dependencies where non-key columns depend on other non-key columns.",
    },
    {
        "company_name": "Infosys",
        "role": "Software Engineer",
        "difficulty": "Hard",
        "interview_type": "Technical",
        "topic": "System Design & APIs",
        "question_text": "How do REST APIs maintain statelessness, and how would you secure a REST endpoint using JWT?",
        "expected_points": "Each request carries all auth/context needed (no server session state); JWT contains header, payload, signature signed by server secret; sent in Authorization Bearer header and verified per request.",
        "sample_answer": "A REST API is stateless when the server stores no client session state between requests—every call carries complete context. With JWT, after login the server signs a token containing user claims and expiry. The client sends it in the Authorization: Bearer header, and the backend verifies the cryptographic signature and expiration on every request.",
    },
    {
        "company_name": "Infosys",
        "role": "General",
        "difficulty": "Medium",
        "interview_type": "HR",
        "topic": "Behavioral / HR",
        "question_text": "Describe a technical challenge you faced in your college project and how you resolved it.",
        "expected_points": "Clear problem context, debugging steps taken, collaboration or research, final outcome and lesson learned.",
        "sample_answer": "During our college mini-project, our SQL queries slowed down when filtering hundreds of records due to repeated connections and missing indexes. I profiled the endpoint, switched to parameterized queries with an index on the lookup column, and reused a connection helper, cutting response time significantly and teaching me to measure bottlenecks first.",
    },

    # --- Wipro ---
    {
        "company_name": "Wipro",
        "role": "Java Developer",
        "difficulty": "Easy",
        "interview_type": "Technical",
        "topic": "Java Basics",
        "question_text": "What is the difference between `==` and `.equals()` in Java, especially when comparing Strings?",
        "expected_points": "`==` compares object references (memory addresses) or primitive values; `.equals()` compares actual content/value when overridden as in String; mention String pool briefly.",
        "sample_answer": "In Java, `==` compares primitive values or whether two object references point to the same memory location, whereas `.equals()` compares logical content (because String overrides it to check characters). Two `new String('abc')` objects have different references (`==` is false) but equal content (`.equals()` is true).",
    },
    {
        "company_name": "Wipro",
        "role": "Python Developer",
        "difficulty": "Easy",
        "interview_type": "Technical",
        "topic": "Python Memory & Mutability",
        "question_text": "What is the difference between shallow copy and deep copy in Python? How do mutable default arguments cause bugs?",
        "expected_points": "Shallow copy (`copy.copy`) copies outer container but shares nested mutable references; deep copy (`copy.deepcopy`) recursively clones nested objects. Mutable default arguments are evaluated once at function definition.",
        "sample_answer": "A shallow copy creates a new outer object but keeps references to nested mutable objects, while deep copy duplicates nested objects recursively so edits stay isolated. Similarly, using a mutable list like `def add_item(x, items=[])` reuses the same list across function calls because default arguments are evaluated once at definition time; using `items=None` avoids this bug.",
    },
    {
        "company_name": "Wipro",
        "role": "Software Engineer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "topic": "Operating Systems",
        "question_text": "Explain the difference between a process and a thread, and what causes a deadlock.",
        "expected_points": "Process has isolated memory space; threads share process memory (lighter context switch). Deadlock needs mutual exclusion, hold & wait, no preemption, circular wait.",
        "sample_answer": "A process is an independent execution unit with its own memory space, while threads are lightweight execution paths inside a process sharing the same heap memory. A deadlock happens when threads wait forever for resources held by each other, requiring four conditions: mutual exclusion, hold and wait, no preemption, and circular wait.",
    },
    {
        "company_name": "Wipro",
        "role": "General",
        "difficulty": "Easy",
        "interview_type": "HR",
        "topic": "Behavioral / HR",
        "question_text": "Are you comfortable relocating or working across different technology stacks if a project requires it?",
        "expected_points": "Positive adaptability, willingness to learn new tools quickly while leveraging core CS fundamentals.",
        "sample_answer": "Yes, I am comfortable relocating and flexible with technology stacks. Because my core foundations in problem-solving, OOP, and databases are strong, I can ramp up on new enterprise frameworks quickly and contribute wherever the team needs me.",
    },

    # --- Accenture ---
    {
        "company_name": "Accenture",
        "role": "Software Engineer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "topic": "SDLC & Agile",
        "question_text": "Compare Waterfall and Agile methodologies, and explain how Git branching supports Agile teams.",
        "expected_points": "Waterfall is sequential/upfront specs; Agile is iterative sprints with continuous feedback. Git feature branches, PR reviews, and CI checks let teammates ship features safely in parallel.",
        "sample_answer": "Waterfall follows fixed sequential phases suitable when requirements rarely change, whereas Agile delivers working software in short iterative sprints with continuous feedback. In Agile, Git feature branches allow developers to work independently without breaking main, using pull requests for code review and automated checks before merging.",
    },
    {
        "company_name": "Accenture",
        "role": "Python Developer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "topic": "Web & APIs",
        "question_text": "How do Python virtual environments work, and why should API keys never be hardcoded in source code?",
        "expected_points": "Virtual environments isolate project dependencies and versions per project; hardcoding API keys risks leaks in Git history—use `.env` + environment variables (`os.getenv`) and `.gitignore`.",
        "sample_answer": "A Python virtual environment isolates packages for each project so different apps don't clash on library versions. API keys should never be hardcoded because pushing code to GitHub exposes credentials to anyone; instead, we load them from environment variables via `.env` and exclude `.env` in `.gitignore`.",
    },
    {
        "company_name": "Accenture",
        "role": "Java Developer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "topic": "Spring & Backend Basics",
        "question_text": "What is Dependency Injection (Inversion of Control) in Java frameworks like Spring Boot, and why is it useful?",
        "expected_points": "Framework supplies required dependencies instead of class creating them with `new`; promotes loose coupling, easier unit testing with mocks, and cleaner maintainability.",
        "sample_answer": "Dependency Injection is a pattern where an external container provides a class's dependencies—often through constructor injection—rather than the class instantiating them directly. In Spring Boot, this creates loose coupling so implementations can be swapped or mocked cleanly during unit testing.",
    },
    {
        "company_name": "Accenture",
        "role": "General",
        "difficulty": "Medium",
        "interview_type": "HR",
        "topic": "Behavioral / HR",
        "question_text": "Tell me about a time you disagreed with a teammate during a project and how you handled it.",
        "expected_points": "Respectful listening, evaluating pros/cons objectively (data/prototypes), reaching consensus without ego.",
        "sample_answer": "In a hackathon project, a teammate wanted a complex NoSQL setup while I preferred SQLite for relational data. Instead of arguing opinions, we listed our query requirements and deadline constraints together, saw that relational joins saved us hours, and agreed on SQLite while giving them ownership of the analytics schema.",
    },

    # --- Cognizant ---
    {
        "company_name": "Cognizant",
        "role": "Java Developer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "topic": "OOP & Interfaces",
        "question_text": "When would you choose an interface over an abstract class in Java?",
        "expected_points": "Abstract class shares state/constructors and common partial implementation for closely related classes (single inheritance); interface defines a capability contract supporting multiple implementations (plus default/static methods).",
        "sample_answer": "I choose an abstract class when closely related classes share common state or base code, since classes can only extend one class. I choose an interface to define a capability contract—like Comparable or PaymentProcessor—that unrelated classes can implement, especially since Java supports implementing multiple interfaces.",
    },
    {
        "company_name": "Cognizant",
        "role": "Python Developer",
        "difficulty": "Hard",
        "interview_type": "Technical",
        "topic": "Python Internals",
        "question_text": "What is the Global Interpreter Lock (GIL) in CPython, and how do you handle CPU-bound vs I/O-bound tasks in Python?",
        "expected_points": "GIL allows only one thread to execute Python bytecode at a time per process; use `threading`/`asyncio` for I/O-bound tasks (network/DB wait) and `multiprocessing` for CPU-bound parallelism.",
        "sample_answer": "The GIL is a mutex in CPython ensuring only one thread executes Python bytecode at once, protecting reference counting memory management. For I/O-bound work like API calls or file I/O, threading or asyncio works well because the GIL is released while waiting. For CPU-bound workloads like heavy math, `multiprocessing` bypasses the GIL using separate processes.",
    },
    {
        "company_name": "Cognizant",
        "role": "Software Engineer",
        "difficulty": "Easy",
        "interview_type": "Technical",
        "topic": "Computer Networks",
        "question_text": "Explain what happens at a high level when you type a URL into a browser and press Enter.",
        "expected_points": "DNS resolution to IP, TCP handshake (+ TLS handshake for HTTPS), HTTP GET request, server processes & sends HTTP response, browser parses HTML/CSS/JS to render page.",
        "sample_answer": "First, the browser resolves the domain name to an IP address via DNS. Next, it establishes a TCP connection (and TLS handshake for HTTPS) with the server. Then it sends an HTTP GET request, receives the HTML/CSS/JS response, and parses the DOM and assets to render the webpage.",
    },

    # --- Zoho ---
    {
        "company_name": "Zoho",
        "role": "Software Engineer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "topic": "Data Structures & Algorithms",
        "question_text": "How would you detect a cycle in a singly linked list in O(1) extra space, and why does that algorithm work?",
        "expected_points": "Floyd's tortoise and hare (slow moves 1 step, fast moves 2 steps); relative speed is 1 node per step inside the cycle so fast must meet slow without extra memory.",
        "sample_answer": "We use Floyd's cycle-finding algorithm with two pointers: slow moves 1 step and fast moves 2 steps per iteration. If there is no cycle, fast reaches null. If a cycle exists, once both pointers enter the loop, fast closes the gap by 1 node per step, guaranteeing they meet in O(n) time and O(1) space.",
    },
    {
        "company_name": "Zoho",
        "role": "Java Developer",
        "difficulty": "Hard",
        "interview_type": "Technical",
        "topic": "DSA & Problem Solving",
        "question_text": "Design an LRU (Least Recently Used) Cache supporting O(1) get and put operations. Which data structures would you combine?",
        "expected_points": "HashMap (key -> node for O(1) lookup) + Doubly Linked List (O(1) move-to-front on access and O(1) evict tail when full); mention Java LinkedHashMap alternative.",
        "sample_answer": "An LRU Cache combines a HashMap and a Doubly Linked List. The HashMap maps keys directly to list nodes for O(1) lookup. The Doubly Linked List keeps most-recently-used items at the head and least-recently-used at the tail, letting us promote accessed nodes or evict the tail in O(1) time.",
    },
    {
        "company_name": "Zoho",
        "role": "Python Developer",
        "difficulty": "Medium",
        "interview_type": "Technical",
        "topic": "DSA & Problem Solving",
        "question_text": "Given an array of integers and a target sum, how do you find two numbers that add up to the target in O(n) time?",
        "expected_points": "Single pass dictionary/hash map storing `{num: index}`; check if `target - num` is already in seen map before inserting current num; compare against O(n^2) brute force.",
        "sample_answer": "Instead of an O(n^2) nested loop, we iterate once using a Python dictionary (`seen`) mapping values to their indices. For each element `x`, we compute `need = target - x`; if `need` exists in `seen`, we immediately return `[seen[need], i]`. Otherwise we store `seen[x] = i`, achieving O(n) time and O(n) space.",
    },

    # --- Amazon ---
    {
        "company_name": "Amazon",
        "role": "Software Engineer",
        "difficulty": "Hard",
        "interview_type": "Technical",
        "topic": "Data Structures & Algorithms",
        "question_text": "How would you find the Kth largest element in an unsorted stream of integers efficiently, and what is the time complexity?",
        "expected_points": "Maintain a Min-Heap of size K; push new elements and pop min if heap exceeds K; root of heap is Kth largest; O(n log k) time and O(k) space (compare with sorting O(n log n)).",
        "sample_answer": "For a stream, sorting each time is too slow. Instead, we maintain a Min-Heap of size K. As each number arrives, we insert it, and if heap size exceeds K we pop the smallest element. At any moment, the top of the Min-Heap is the Kth largest element, using O(n log k) time and only O(k) memory.",
    },
    {
        "company_name": "Amazon",
        "role": "Python Developer",
        "difficulty": "Hard",
        "interview_type": "Technical",
        "topic": "Scalability & Caching",
        "question_text": "If an API endpoint suddenly receives 10x traffic and database reads become a bottleneck, how would you diagnose and fix it?",
        "expected_points": "Profile slow queries/indexes, add read caching (Redis/in-memory TTL cache), connection pooling, pagination/rate limiting, and read replicas if needed.",
        "sample_answer": "I would first inspect query plans (`EXPLAIN`) and add missing indexes on hot filters. Next, I'd introduce a cache-aside layer (like Redis) for frequently read, slowly changing responses, add pagination and connection pooling so DB connections aren't exhausted, and use rate limiting or read replicas under heavy read load.",
    },
    {
        "company_name": "Amazon",
        "role": "General",
        "difficulty": "Hard",
        "interview_type": "HR",
        "topic": "Behavioral / STAR",
        "question_text": "Tell me about a time you took ownership of a problem outside your assigned task or fixed a mistake early. Use the STAR format.",
        "expected_points": "Situation, Task, Action (proactive ownership without waiting to be asked), Result (measurable impact or prevented failure).",
        "sample_answer": "Situation: During our semester project demo prep, I noticed our teammates' form validation wasn't handling empty spaces or duplicate emails. Task: Even though I only owned the PDF module, I didn't want our team demo to fail. Action: I added centralized input checks, wrote quick tests, and walked the team through it. Result: Our live demo ran with zero crashes and earned full marks.",
    },
    {
        "company_name": "Cognizant",
        "role": "General",
        "difficulty": "Easy",
        "interview_type": "HR",
        "topic": "Behavioral / HR",
        "question_text": "What are your top technical strengths and one area you are currently working to improve?",
        "expected_points": "Honest core strength backed by a project example, plus a constructive growth area with concrete steps being taken to improve.",
        "sample_answer": "My main strength is backend problem-solving in Python and SQL—I enjoy structuring clean databases and debugging API logic. One area I am actively improving is timed algorithmic coding speed, which I practice daily by solving medium array and tree problems.",
    },
    {
        "company_name": "Zoho",
        "role": "General",
        "difficulty": "Medium",
        "interview_type": "HR",
        "topic": "Behavioral / HR",
        "question_text": "Why do you prefer building software products, and how do you approach learning an unfamiliar technology quickly?",
        "expected_points": "Curiosity for end-to-end engineering, structured learning (official docs, small prototype, debugging), ownership mindset.",
        "sample_answer": "I enjoy seeing real users interact with features I build, from UI to database. When learning a new framework, I read the official quickstart, build a tiny working prototype in an hour, and test edge cases so I understand how it works under the hood.",
    },
    {
        "company_name": "General",
        "role": "General",
        "difficulty": "Medium",
        "interview_type": "HR",
        "topic": "Career & Teamwork",
        "question_text": "Where do you see yourself in the next two to three years as a software engineer?",
        "expected_points": "Focus on mastering fundamentals, writing reliable production code, collaborating in agile teams, and taking feature ownership.",
        "sample_answer": "In the next two to three years, I want to grow into a dependable full-stack or backend engineer who writes clean, tested code, learns system scalability from senior mentors, and takes end-to-end ownership of key product modules.",
    },
    {
        "company_name": "General",
        "role": "Python Developer",
        "difficulty": "Easy",
        "interview_type": "Technical",
        "topic": "Python Core",
        "question_text": "What are list comprehensions and dictionary comprehensions in Python, and when should you avoid overly complex ones?",
        "expected_points": "Concise syntax for transforming/filtering iterables faster than manual append loops; avoid deeply nested comprehensions that hurt readability.",
        "sample_answer": "List and dictionary comprehensions let you build new collections in one readable line, such as `[x * x for x in nums if x > 0]`. They are cleaner and often faster than manual loops, though if multiple nested loops or complex conditions reduce readability, a standard loop or helper function is better.",
    },
    {
        "company_name": "General",
        "role": "Java Developer",
        "difficulty": "Easy",
        "interview_type": "Technical",
        "topic": "Java Basics",
        "question_text": "What is the difference between `final`, `finally`, and `finalize` in Java?",
        "expected_points": "`final` restricts variables/methods/classes from modification/override/inheritance; `finally` block always executes after try-catch for cleanup; `finalize` is deprecated GC hook.",
        "sample_answer": "`final` makes a variable constant, prevents a method from being overridden, or stops a class from being inherited. `finally` is an exception-handling block that always runs after `try`/`catch` for resource cleanup. `finalize()` was a legacy garbage-collector callback that is now deprecated in modern Java.",
    },
]


def seed_database(db_path: Optional[Path] = None, include_demo_student: bool = True) -> None:
    """
    Insert default companies, curated questions, and an optional demo student account
    without duplicating existing entries.
    """
    with get_connection(db_path) as conn:
        for company in COMPANIES:
            conn.execute(
                """
                INSERT OR IGNORE INTO companies (
                    name, industry, hiring_focus, interview_style, description
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    company["name"],
                    company["industry"],
                    company["hiring_focus"],
                    company["interview_style"],
                    company["description"],
                ),
            )

        company_rows = conn.execute("SELECT id, name FROM companies").fetchall()
        company_id_map = {row["name"].lower(): row["id"] for row in company_rows}

        existing_texts = {
            row["question_text"]
            for row in conn.execute("SELECT question_text FROM questions").fetchall()
        }
        for q in QUESTIONS:
            if q["question_text"] in existing_texts:
                continue
            cid = company_id_map.get(q["company_name"].lower())
            conn.execute(
                """
                INSERT INTO questions (
                    company_id, company_name, role, difficulty,
                    interview_type, topic, question_text,
                    expected_points, sample_answer
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cid,
                    q["company_name"],
                    q["role"],
                    q["difficulty"],
                    q["interview_type"],
                    q["topic"],
                    q["question_text"],
                    q["expected_points"],
                    q["sample_answer"],
                ),
            )

    if include_demo_student:
        demo_email = "demo.student@placementpilot.ai"
        if not get_student_by_email(demo_email, db_path=db_path):
            create_student(
                name="Aarav Sharma",
                email=demo_email,
                password="demo123",
                skills="Java, Python, SQL, OOP, Data Structures, Git",
                branch="Information Science & Engineering",
                academic_year="Final Year (7th Sem)",
                experience_level="Fresher (2 Mini Projects)",
                db_path=db_path,
            )
