"""Skill taxonomy, target roles, learning resources and prerequisites.

Everything the other modules need to 'understand' a skill lives here, so the
platform has ONE shared vocabulary for resumes, job descriptions, assessments,
gap analysis, study plans and interviews.
"""

# canonical_key: (display name, category, [aliases])
SKILLS = {
    "python": ("Python", "Programming", ["python", "python3", "py"]),
    "java": ("Java", "Programming", ["java", "core java", "j2ee", "jdk"]),
    "cpp": ("C++", "Programming", ["c++", "cpp", "c plus plus"]),
    "c": ("C", "Programming", ["c programming", "c language", "embedded c"]),
    "javascript": ("JavaScript", "Web", ["javascript", "js", "es6", "ecmascript"]),
    "typescript": ("TypeScript", "Web", ["typescript"]),
    "html_css": ("HTML & CSS", "Web", ["html", "html5", "css", "css3", "sass", "tailwind", "bootstrap"]),
    "react": ("React", "Web", ["react", "reactjs", "react.js", "redux", "next.js", "nextjs"]),
    "nodejs": ("Node.js", "Web", ["node", "nodejs", "node.js", "express", "expressjs"]),
    "rest_api": ("REST APIs", "Web", ["rest", "restful", "rest api", "api development", "microservices", "graphql"]),
    "spring_boot": ("Spring Boot", "Web", ["spring", "spring boot", "springboot", "hibernate"]),
    "sql": ("SQL", "Data", ["sql", "mysql", "postgresql", "postgres", "oracle sql", "pl/sql", "sqlite"]),
    "mongodb": ("MongoDB / NoSQL", "Data", ["mongodb", "nosql", "mongo", "cassandra", "redis", "dynamodb"]),
    "dbms": ("DBMS", "CS Fundamentals", ["dbms", "database management", "normalization", "database design", "rdbms"]),
    "os": ("Operating Systems", "CS Fundamentals", ["operating system", "operating systems", "os concepts", "process scheduling", "multithreading"]),
    "networks": ("Computer Networks", "CS Fundamentals", ["computer networks", "networking", "tcp/ip", "tcp", "osi model", "http"]),
    "dsa": ("Data Structures & Algorithms", "CS Fundamentals", ["dsa", "data structures", "algorithms", "data structure", "competitive programming", "leetcode"]),
    "oop": ("Object-Oriented Programming", "CS Fundamentals", ["oop", "oops", "object oriented", "object-oriented", "design patterns"]),
    "system_design": ("System Design", "CS Fundamentals", ["system design", "low level design", "high level design", "scalability", "distributed systems"]),
    "git": ("Git & GitHub", "Tools", ["git", "github", "gitlab", "version control", "bitbucket"]),
    "linux": ("Linux", "Tools", ["linux", "unix", "bash", "shell scripting", "ubuntu"]),
    "docker": ("Docker & Kubernetes", "DevOps", ["docker", "kubernetes", "k8s", "containers", "containerization", "ci/cd", "jenkins", "devops"]),
    "aws": ("Cloud (AWS/Azure/GCP)", "DevOps", ["aws", "azure", "gcp", "google cloud", "cloud computing", "ec2", "s3", "lambda"]),
    "testing": ("Software Testing", "Tools", ["testing", "manual testing", "selenium", "junit", "pytest", "test automation", "unit testing", "qa"]),
    "machine_learning": ("Machine Learning", "AI/ML", ["machine learning", "ml", "scikit-learn", "sklearn", "supervised learning", "regression", "classification", "xgboost"]),
    "deep_learning": ("Deep Learning", "AI/ML", ["deep learning", "tensorflow", "pytorch", "keras", "neural network", "neural networks", "cnn", "nlp", "transformers", "llm"]),
    "statistics": ("Statistics & Probability", "AI/ML", ["statistics", "probability", "hypothesis testing", "statistical analysis", "a/b testing"]),
    "pandas_numpy": ("Pandas & NumPy", "AI/ML", ["pandas", "numpy", "data wrangling", "data cleaning", "scipy"]),
    "data_viz": ("Data Visualization / BI", "Data", ["tableau", "power bi", "powerbi", "data visualization", "matplotlib", "seaborn", "dashboards", "looker"]),
    "excel": ("Excel", "Data", ["excel", "advanced excel", "vlookup", "pivot table", "pivot tables", "spreadsheets", "google sheets"]),
    "agile": ("Agile / Scrum", "Professional", ["agile", "scrum", "kanban", "jira", "sprint"]),
    "communication": ("Communication", "Professional", ["communication", "communication skills", "presentation", "teamwork", "leadership", "team player", "collaboration"]),
    "problem_solving": ("Problem Solving", "Professional", ["problem solving", "problem-solving", "analytical", "analytical skills", "critical thinking"]),
    "aptitude_quant": ("Quantitative Aptitude", "Aptitude", ["quantitative aptitude", "quantitative", "aptitude", "numerical ability"]),
    "aptitude_logical": ("Logical Reasoning", "Aptitude", ["logical reasoning", "reasoning", "logical ability", "puzzles"]),
    "aptitude_verbal": ("Verbal Ability", "Aptitude", ["verbal ability", "verbal", "english proficiency", "reading comprehension"]),
}

def skill_name(key):
    return SKILLS.get(key, (key.replace("_", " ").title(),))[0]

# Role -> {skill: importance (1-3)}
ROLES = {
    "sde": {
        "title": "Software Development Engineer",
        "blurb": "Product and service companies hiring for core coding roles.",
        "skills": {"dsa": 3, "oop": 2, "java": 2, "python": 2, "sql": 2, "dbms": 2, "os": 2, "networks": 1,
                   "git": 1, "system_design": 1, "problem_solving": 2, "aptitude_quant": 1, "aptitude_logical": 1, "communication": 1},
    },
    "fullstack": {
        "title": "Full-Stack Web Developer",
        "blurb": "Startups and product teams building web applications.",
        "skills": {"javascript": 3, "html_css": 3, "react": 2, "nodejs": 2, "sql": 2, "mongodb": 1,
                   "rest_api": 2, "git": 2, "dsa": 1, "communication": 1},
    },
    "data_analyst": {
        "title": "Data Analyst",
        "blurb": "Analytics roles in consulting, fintech and e-commerce.",
        "skills": {"sql": 3, "excel": 2, "python": 2, "pandas_numpy": 2, "statistics": 2, "data_viz": 2,
                   "communication": 2, "aptitude_quant": 1},
    },
    "data_scientist": {
        "title": "Data Scientist / ML Engineer",
        "blurb": "AI/ML teams working on models and data products.",
        "skills": {"python": 3, "machine_learning": 3, "statistics": 3, "pandas_numpy": 2, "deep_learning": 2,
                   "sql": 2, "dsa": 1, "git": 1},
    },
    "devops": {
        "title": "Cloud & DevOps Engineer",
        "blurb": "Infrastructure, automation and cloud operations.",
        "skills": {"linux": 3, "aws": 3, "docker": 3, "git": 2, "networks": 2, "os": 2, "python": 1},
    },
    "mass_recruiter": {
        "title": "IT Services (Mass Recruiter)",
        "blurb": "Large-scale hiring drives (aptitude-heavy first rounds).",
        "skills": {"aptitude_quant": 3, "aptitude_logical": 3, "aptitude_verbal": 3, "java": 1, "python": 1,
                   "sql": 1, "dbms": 1, "communication": 2},
    },
}
TARGET_LEVEL = 70  # proficiency considered 'ready'

RESOURCES = {
    "python": [("Official Python Tutorial", "https://docs.python.org/3/tutorial/"), ("Practice on LeetCode", "https://leetcode.com/problemset/")],
    "java": [("Oracle Java Tutorials", "https://docs.oracle.com/javase/tutorial/")],
    "cpp": [("learncpp.com", "https://www.learncpp.com/")],
    "javascript": [("MDN JavaScript Guide", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide")],
    "html_css": [("MDN Learn Web Development", "https://developer.mozilla.org/en-US/docs/Learn_web_development")],
    "react": [("React Docs: Learn", "https://react.dev/learn")],
    "nodejs": [("Node.js Learn", "https://nodejs.org/en/learn")],
    "sql": [("SQLBolt interactive lessons", "https://sqlbolt.com/"), ("Practice on LeetCode (Database)", "https://leetcode.com/problemset/database/")],
    "dbms": [("Database System Concepts (book site)", "https://www.db-book.com/")],
    "os": [("OSTEP free textbook", "https://pages.cs.wisc.edu/~remzi/OSTEP/")],
    "networks": [("Cloudflare Learning Center", "https://www.cloudflare.com/learning/")],
    "dsa": [("NeetCode roadmap", "https://neetcode.io/roadmap"), ("LeetCode problems", "https://leetcode.com/problemset/")],
    "git": [("Pro Git book", "https://git-scm.com/book/en/v2")],
    "docker": [("Docker Get Started", "https://docs.docker.com/get-started/")],
    "aws": [("AWS Skill Builder", "https://skillbuilder.aws/")],
    "linux": [("Linux Journey", "https://linuxjourney.com/")],
    "machine_learning": [("Google ML Crash Course", "https://developers.google.com/machine-learning/crash-course")],
    "statistics": [("Khan Academy: Statistics & Probability", "https://www.khanacademy.org/math/statistics-probability")],
    "pandas_numpy": [("pandas: 10 minutes to pandas", "https://pandas.pydata.org/docs/user_guide/10min.html")],
    "aptitude_quant": [("IndiaBix Aptitude", "https://www.indiabix.com/aptitude/questions-and-answers/")],
    "aptitude_logical": [("IndiaBix Logical Reasoning", "https://www.indiabix.com/logical-reasoning/questions-and-answers/")],
    "aptitude_verbal": [("IndiaBix Verbal Ability", "https://www.indiabix.com/verbal-ability/questions-and-answers/")],
}

def resources_for(skill):
    if skill in RESOURCES:
        return RESOURCES[skill]
    q = skill_name(skill).replace(" ", "+")
    return [("Search: learn " + skill_name(skill), "https://www.google.com/search?q=learn+" + q)]

# learn A before B
PREREQS = {
    "dsa": ["python", "java", "cpp"], "oop": ["python", "java", "cpp"], "react": ["javascript", "html_css"],
    "nodejs": ["javascript"], "rest_api": ["javascript", "python", "java"], "machine_learning": ["python", "statistics", "pandas_numpy"],
    "deep_learning": ["machine_learning"], "pandas_numpy": ["python"], "system_design": ["dsa", "dbms", "networks"],
    "docker": ["linux"], "aws": ["linux", "networks"], "typescript": ["javascript"], "spring_boot": ["java"],
    "data_viz": ["excel", "sql"],
}
