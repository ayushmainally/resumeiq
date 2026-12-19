"""
ResumeIQ - Step 2a: the knowledge base (our own hand-written data).
For each job: the skills it needs, most important first.
"""
from urllib.parse import quote_plus

# Jobs the AI was trained on (44) + newer jobs covered by skill lists only (10)
JOB_SKILLS = {
    # ---------- Tech jobs ----------
    "Data Science": ["python", "statistics", "sql", "pandas", "numpy", "machine learning", "data visualization", "scikit-learn", "deep learning", "git"],
    "Python Developer": ["python", "flask", "django", "sql", "rest api", "git", "html", "javascript", "pandas", "docker"],
    "Java Developer": ["java", "sql", "spring boot", "hibernate", "rest api", "git", "maven", "junit", "microservices", "javascript"],
    "Dotnet Developer": ["c#", ".net", "asp.net", "sql server", "entity framework", "html", "javascript", "rest api", "git", "azure"],
    "Web Designing": ["html", "css", "javascript", "responsive design", "figma", "bootstrap", "adobe photoshop", "wordpress", "ui design", "seo"],
    "Devops Engineer": ["linux", "git", "docker", "ci/cd", "jenkins", "kubernetes", "aws", "terraform", "python", "monitoring"],
    "Database": ["sql", "mysql", "database design", "data modeling", "postgresql", "oracle", "pl/sql", "performance tuning", "mongodb", "backup and recovery"],
    "Hadoop": ["hadoop", "hdfs", "mapreduce", "hive", "spark", "kafka", "sql", "java", "python", "linux"],
    "Etl Developer": ["sql", "etl", "data warehouse", "data modeling", "informatica", "talend", "python", "unix", "performance tuning", "data quality"],
    "Sap Developer": ["sap", "abap", "sql", "sap hana", "sap fiori", "odata", "sap mm", "sap sd", "debugging", "documentation"],
    "Blockchain": ["blockchain", "cryptography", "solidity", "ethereum", "smart contracts", "web3", "javascript", "python", "git", "node.js"],
    "Testing": ["manual testing", "test cases", "bug tracking", "jira", "regression testing", "sql", "api testing", "selenium", "agile", "documentation"],
    "Automation Testing": ["selenium", "test automation", "java", "python", "testng", "api testing", "git", "jenkins", "sql", "agile"],
    "Network Security Engineer": ["networking", "tcp/ip", "firewalls", "linux", "vpn", "cybersecurity", "siem", "penetration testing", "python", "cloud security"],
    "Information Technology": ["troubleshooting", "networking", "windows server", "linux", "sql", "technical support", "cloud computing", "cybersecurity", "python", "git"],
    "Business Analyst": ["business analysis", "requirements gathering", "sql", "excel", "power bi", "tableau", "jira", "agile", "stakeholder management", "documentation"],
    # ---------- Newer tech jobs (skill lists only, model not trained on them) ----------
    "AI Engineer": ["python", "machine learning", "deep learning", "pytorch", "tensorflow", "nlp", "llm", "prompt engineering", "rest api", "docker", "git"],
    "Machine Learning Engineer": ["python", "statistics", "machine learning", "scikit-learn", "pytorch", "tensorflow", "sql", "mlops", "docker", "aws"],
    "Generative AI Engineer": ["python", "llm", "prompt engineering", "transformers", "hugging face", "rag", "langchain", "vector database", "fastapi", "docker"],
    "Data Analyst": ["excel", "sql", "python", "statistics", "data cleaning", "data visualization", "power bi", "tableau", "pandas", "communication"],
    "Data Engineer": ["python", "sql", "etl", "data warehouse", "spark", "airflow", "kafka", "aws", "docker", "git"],
    "Cloud Engineer": ["linux", "networking", "aws", "azure", "docker", "kubernetes", "terraform", "python", "ci/cd", "monitoring"],
    "Cybersecurity Analyst": ["networking", "linux", "cybersecurity", "firewalls", "siem", "vulnerability assessment", "penetration testing", "incident response", "cryptography", "python"],
    "Full Stack Developer": ["html", "css", "javascript", "react", "node.js", "sql", "mongodb", "rest api", "git", "docker"],
    "Mobile App Developer": ["flutter", "kotlin", "android", "react native", "java", "swift", "firebase", "rest api", "git", "ui design"],
    "UI/UX Designer": ["figma", "ui design", "ux design", "user research", "wireframing", "prototyping", "design thinking", "usability testing", "adobe xd", "typography"],
    # ---------- Non-tech jobs ----------
    "Accountant": ["accounting", "excel", "tally", "gst", "taxation", "bookkeeping", "financial reporting", "auditing", "sap", "communication"],
    "Advocate": ["legal research", "legal writing", "drafting", "litigation", "contract law", "civil law", "criminal law", "case management", "negotiation", "communication"],
    "Agriculture": ["agronomy", "crop management", "soil science", "irrigation", "pest management", "farm management", "gis", "data analysis", "supply chain", "sustainability"],
    "Apparel": ["fashion design", "textile", "pattern making", "merchandising", "trend forecasting", "adobe illustrator", "quality control", "inventory management", "supply chain", "sales"],
    "Arts": ["creativity", "drawing", "painting", "adobe photoshop", "adobe illustrator", "photography", "art history", "portfolio", "teaching", "communication"],
    "Automobile": ["automotive engineering", "diagnostics", "autocad", "solidworks", "ev technology", "manufacturing", "quality control", "lean", "maintenance", "supply chain"],
    "Aviation": ["aviation safety", "flight operations", "regulations", "navigation", "air traffic", "crew resource management", "emergency procedures", "maintenance", "customer service", "communication"],
    "BPO": ["communication", "english", "customer service", "call handling", "crm", "ticketing", "typing", "problem solving", "data entry", "sales"],
    "Banking": ["banking operations", "kyc", "loans", "customer service", "financial analysis", "risk management", "compliance", "accounting", "excel", "sales"],
    "Business Development": ["sales", "lead generation", "market research", "crm", "negotiation", "communication", "presentation", "strategy", "networking", "excel"],
    "Chef": ["cooking", "food safety", "menu planning", "kitchen management", "inventory management", "baking", "cost control", "plating", "team leadership", "creativity"],
    "Civil Engineer": ["autocad", "structural analysis", "surveying", "estimation", "site supervision", "staad pro", "construction", "quality control", "ms project", "project management"],
    "Construction": ["site management", "blueprint reading", "estimation", "autocad", "scheduling", "budgeting", "safety", "quality control", "project management", "team leadership"],
    "Consultant": ["consulting", "problem solving", "data analysis", "excel", "powerpoint", "client management", "strategy", "research", "communication", "project management"],
    "Designer": ["adobe photoshop", "adobe illustrator", "figma", "typography", "color theory", "layout design", "branding", "ui design", "creativity", "portfolio"],
    "Digital Media": ["social media", "content creation", "seo", "copywriting", "video editing", "adobe premiere", "google analytics", "photography", "branding", "communication"],
    "Electrical Engineering": ["circuit design", "power systems", "plc", "control systems", "matlab", "autocad", "embedded systems", "electrical maintenance", "troubleshooting", "project management"],
    "Engineering": ["engineering design", "autocad", "solidworks", "matlab", "problem solving", "quality control", "maintenance", "safety", "documentation", "project management"],
    "Finance": ["financial analysis", "excel", "financial modeling", "budgeting", "forecasting", "accounting", "valuation", "risk management", "reporting", "sql"],
    "Fitness": ["personal training", "exercise programming", "nutrition", "anatomy", "client assessment", "group classes", "first aid", "cpr", "motivation", "communication"],
    "HR": ["recruitment", "onboarding", "employee relations", "payroll", "hris", "performance management", "labor law", "training and development", "communication", "excel"],
    "Healthcare": ["patient care", "medical terminology", "electronic health records", "infection control", "hipaa", "first aid", "documentation", "teamwork", "time management", "communication"],
    "Mechanical Engineer": ["solidworks", "autocad", "cad", "thermodynamics", "ansys", "manufacturing", "matlab", "quality control", "maintenance", "project management"],
    "Operations Manager": ["operations management", "supply chain", "process improvement", "lean", "inventory management", "budgeting", "kpi", "excel", "team leadership", "communication"],
    "PMO": ["project management", "pmo", "agile", "ms project", "jira", "risk management", "stakeholder management", "budgeting", "reporting", "documentation"],
    "Public Relations": ["media relations", "press release", "content writing", "social media", "event management", "crisis management", "branding", "research", "networking", "communication"],
    "Sales": ["sales", "lead generation", "negotiation", "crm", "customer relationship", "presentation", "market research", "target achievement", "communication", "excel"],
    "Teacher": ["teaching", "lesson planning", "classroom management", "curriculum development", "assessment", "child psychology", "mentoring", "patience", "ms office", "communication"],
}

# Jobs whose skill lists are strong enough to judge a resume by skills alone (tech jobs + newer jobs)
TECH_JOBS = set(list(JOB_SKILLS)[:26])

# Jobs that the AI model was NOT trained on (only used for the "desired job" feature)
NEW_JOBS = {
    "AI Engineer", "Machine Learning Engineer", "Generative AI Engineer", "Data Analyst",
    "Data Engineer", "Cloud Engineer", "Cybersecurity Analyst", "Full Stack Developer",
    "Mobile App Developer", "UI/UX Designer",
}

# Other ways people write the same skill on a resume
ALIASES = {
    "machine learning": ["ml"], "deep learning": ["neural network", "neural networks"],
    "javascript": ["js"], "node.js": ["nodejs", "node js"], "react": ["reactjs", "react.js"],
    "c#": ["c sharp"], ".net": ["dotnet", ".net core"], "scikit-learn": ["sklearn", "scikit learn"],
    "nlp": ["natural language processing"], "llm": ["llms", "large language model", "large language models"],
    "rag": ["retrieval augmented generation", "retrieval-augmented generation"],
    "ci/cd": ["cicd", "ci cd", "continuous integration"], "aws": ["amazon web services"],
    "azure": ["microsoft azure"], "kubernetes": ["k8s"], "power bi": ["powerbi"],
    "excel": ["ms excel", "microsoft excel", "advanced excel"], "git": ["github", "gitlab"],
    "adobe photoshop": ["photoshop"], "adobe illustrator": ["illustrator"],
    "rest api": ["rest apis", "restful", "restful api", "api development"],
    "spring boot": ["springboot"], "linux": ["unix", "ubuntu"], "sql": ["mysql", "postgresql", "sql server"],
    "problem solving": ["problem-solving"], "team leadership": ["team lead", "leadership"],
    "ms project": ["microsoft project"], "seo": ["search engine optimization"],
    "ui design": ["ui/ux", "ui ux"], "ux design": ["ui/ux", "ui ux"],
    "customer service": ["customer support"], "financial modeling": ["financial modelling"],
    "communication": ["communication skills"], "data visualization": ["data visualisation"],
    "html": ["html5"], "css": ["css3"], "tensorflow": ["keras"],
}

# Rough weeks needed to learn each skill from scratch (default = 2)
WEEKS = {
    "python": 4, "sql": 3, "java": 6, "javascript": 5, "machine learning": 6, "deep learning": 6,
    "statistics": 4, "docker": 2, "kubernetes": 4, "aws": 4, "azure": 4, "terraform": 3,
    "react": 4, "node.js": 4, "flutter": 5, "kotlin": 5, "swift": 5, "c#": 5, "spring boot": 4,
    "django": 3, "flask": 2, "html": 2, "css": 3, "git": 1, "excel": 2, "power bi": 2,
    "tableau": 2, "spark": 4, "hadoop": 4, "kafka": 3, "llm": 3, "prompt engineering": 1,
    "rag": 2, "cybersecurity": 5, "penetration testing": 5, "networking": 4, "linux": 3,
}

# Hand-picked free learning links (official / well-known pages)
RESOURCES = {
    "python": [("Kaggle Learn: Python", "https://www.kaggle.com/learn/python"), ("W3Schools Python", "https://www.w3schools.com/python/")],
    "sql": [("Kaggle Learn: Intro to SQL", "https://www.kaggle.com/learn/intro-to-sql"), ("W3Schools SQL", "https://www.w3schools.com/sql/")],
    "mysql": [("W3Schools MySQL", "https://www.w3schools.com/mysql/")],
    "java": [("Dev.java Learn", "https://dev.java/learn/"), ("W3Schools Java", "https://www.w3schools.com/java/")],
    "javascript": [("JavaScript.info", "https://javascript.info/"), ("MDN JavaScript Guide", "https://developer.mozilla.org/en-US/docs/Learn_web_development")],
    "html": [("freeCodeCamp", "https://www.freecodecamp.org/learn"), ("W3Schools HTML", "https://www.w3schools.com/html/")],
    "css": [("W3Schools CSS", "https://www.w3schools.com/css/"), ("MDN Learn Web Development", "https://developer.mozilla.org/en-US/docs/Learn_web_development")],
    "react": [("React official tutorial", "https://react.dev/learn")],
    "node.js": [("Node.js Learn", "https://nodejs.org/en/learn")],
    "git": [("Pro Git book (free)", "https://git-scm.com/book/en/v2"), ("GitHub Get Started", "https://docs.github.com/en/get-started")],
    "docker": [("Docker Get Started", "https://docs.docker.com/get-started/")],
    "kubernetes": [("Kubernetes Basics", "https://kubernetes.io/docs/tutorials/kubernetes-basics/")],
    "linux": [("Linux Journey", "https://linuxjourney.com/")],
    "terraform": [("HashiCorp Terraform Tutorials", "https://developer.hashicorp.com/terraform/tutorials")],
    "aws": [("AWS Skill Builder (free tier)", "https://skillbuilder.aws/")],
    "azure": [("Microsoft Learn: Azure", "https://learn.microsoft.com/en-us/training/azure/")],
    "machine learning": [("Kaggle Learn: Intro to ML", "https://www.kaggle.com/learn/intro-to-machine-learning"), ("Google ML Crash Course", "https://developers.google.com/machine-learning/crash-course")],
    "deep learning": [("Kaggle Learn: Deep Learning", "https://www.kaggle.com/learn/intro-to-deep-learning"), ("fast.ai", "https://www.fast.ai/")],
    "pandas": [("Kaggle Learn: Pandas", "https://www.kaggle.com/learn/pandas")],
    "numpy": [("NumPy Beginners Guide", "https://numpy.org/learn/")],
    "scikit-learn": [("scikit-learn Tutorials", "https://scikit-learn.org/stable/tutorial/index.html")],
    "tensorflow": [("TensorFlow Tutorials", "https://www.tensorflow.org/tutorials")],
    "pytorch": [("PyTorch Tutorials", "https://pytorch.org/tutorials/")],
    "statistics": [("Khan Academy Statistics", "https://www.khanacademy.org/math/statistics-probability")],
    "data visualization": [("Kaggle Learn: Data Visualization", "https://www.kaggle.com/learn/data-visualization")],
    "excel": [("Exceljet", "https://exceljet.net/")],
    "power bi": [("Microsoft Learn: Power BI", "https://learn.microsoft.com/en-us/training/powerplatform/power-bi")],
    "tableau": [("Tableau Free Training", "https://www.tableau.com/learn/training")],
    "nlp": [("Hugging Face NLP Course", "https://huggingface.co/learn/nlp-course")],
    "llm": [("Hugging Face LLM Course", "https://huggingface.co/learn/llm-course")],
    "transformers": [("Hugging Face NLP Course", "https://huggingface.co/learn/nlp-course")],
    "hugging face": [("Hugging Face Learn", "https://huggingface.co/learn")],
    "prompt engineering": [("Prompting Guide", "https://www.promptingguide.ai/")],
    "spark": [("Spark Quick Start", "https://spark.apache.org/docs/latest/quick-start.html")],
    "selenium": [("Selenium Documentation", "https://www.selenium.dev/documentation/")],
    "c#": [("Microsoft: C# Tour", "https://learn.microsoft.com/en-us/dotnet/csharp/tour-of-csharp/")],
    ".net": [("Microsoft .NET Learn", "https://dotnet.microsoft.com/en-us/learn")],
    "flutter": [("Flutter Learn", "https://docs.flutter.dev/get-started/learn-flutter")],
    "kotlin": [("Android Basics with Kotlin", "https://developer.android.com/courses")],
    "android": [("Android Developer Courses", "https://developer.android.com/courses")],
    "figma": [("Figma Learn", "https://help.figma.com/hc/en-us/categories/360002051613-Get-started")],
    "mongodb": [("MongoDB University", "https://learn.mongodb.com/")],
    "solidity": [("CryptoZombies", "https://cryptozombies.io/")],
    "cybersecurity": [("TryHackMe (free rooms)", "https://tryhackme.com/")],
    "penetration testing": [("TryHackMe (free rooms)", "https://tryhackme.com/")],
    "networking": [("Cloudflare Learning Center", "https://www.cloudflare.com/learning/")],
    "rest api": [("RESTful API Tutorial", "https://restfulapi.net/")],
    "ci/cd": [("GitHub Actions Quickstart", "https://docs.github.com/en/actions/quickstart")],
}


# ---------------------------------------------------------------------------
# Non-tech jobs, rewritten after checking how REAL resumes of each job are worded
# (e.g. real banking resumes say "loans", "teller", "mortgage", not "kyc").
# ---------------------------------------------------------------------------
JOB_SKILLS.update({
    "Banking": ["customer service", "loans", "banking operations", "teller operations", "mortgage", "credit analysis", "investments", "deposits", "compliance", "sales"],
    "Teacher": ["teaching", "lesson planning", "classroom management", "curriculum development", "student assessment", "parent communication", "differentiated instruction", "communication", "mentoring", "technology integration"],
    "Arts": ["teaching", "art education", "lesson planning", "classroom management", "curriculum development", "creativity", "student assessment", "communication", "adobe photoshop", "portfolio"],
    "Accountant": ["accounting", "general ledger", "reconciliation", "financial statements", "accounts payable", "accounts receivable", "journal entries", "auditing", "taxation", "excel"],
    "Finance": ["financial analysis", "accounting", "financial reporting", "forecasting", "budgeting", "general ledger", "auditing", "reconciliation", "taxation", "excel"],
    "Advocate": ["patient advocacy", "case management", "communication", "healthcare", "child welfare", "counseling", "documentation", "community outreach", "legal research", "negotiation"],
    "Agriculture": ["agriculture", "research", "laboratory", "plant science", "environmental science", "food safety", "data analysis", "grant writing", "soil science", "crop management"],
    "Apparel": ["merchandising", "fashion", "inventory management", "retail sales", "visual merchandising", "product development", "customer service", "buying", "trend forecasting", "quality control"],
    "Automobile": ["customer service", "claims processing", "automotive knowledge", "communication", "problem solving", "data entry", "sales", "documentation", "crm", "quality control"],
    "Aviation": ["aviation maintenance", "aircraft", "safety", "inspection", "troubleshooting", "flight operations", "regulations", "navigation", "teamwork", "leadership"],
    "BPO": ["customer service", "communication", "crm", "call handling", "escalation handling", "data entry", "problem solving", "english", "teamwork", "metrics"],
    "Business Development": ["business development", "sales", "lead generation", "market research", "client relationship", "negotiation", "revenue growth", "strategic planning", "marketing", "presentation"],
    "Chef": ["cooking", "menu planning", "food safety", "kitchen management", "inventory management", "culinary arts", "cost control", "baking", "team leadership", "creativity"],
    "Construction": ["construction management", "site supervision", "contractors", "subcontractors", "budgeting", "scheduling", "safety", "blueprint reading", "estimation", "quality control"],
    "Consultant": ["consulting", "project management", "sql", "problem solving", "client management", "requirements gathering", "implementation", "communication", "data analysis", "documentation"],
    "Designer": ["graphic design", "adobe photoshop", "adobe illustrator", "adobe indesign", "typography", "branding", "layout design", "creativity", "ui design", "portfolio"],
    "Digital Media": ["digital marketing", "social media", "content creation", "seo", "google analytics", "copywriting", "campaign management", "video editing", "branding", "communication"],
    "Engineering": ["engineering design", "autocad", "manufacturing", "project management", "problem solving", "quality control", "mechanical engineering", "electrical engineering", "documentation", "safety"],
    "Fitness": ["personal training", "exercise programming", "nutrition", "group fitness", "cpr", "first aid", "client assessment", "communication", "motivation", "customer service"],
    "Healthcare": ["patient care", "medical records", "medical terminology", "clinical", "hipaa", "infection control", "documentation", "communication", "teamwork", "first aid"],
    "HR": ["human resources", "recruitment", "employee relations", "onboarding", "benefits administration", "payroll", "hris", "performance management", "training and development", "compliance"],
    "Operations Manager": ["operations management", "team leadership", "process improvement", "budgeting", "inventory management", "supply chain", "kpi", "customer service", "scheduling", "communication"],
    "Public Relations": ["media relations", "press releases", "social media", "event planning", "content writing", "crisis communication", "branding", "communication", "research", "campaigns"],
    "Sales": ["sales", "customer service", "lead generation", "negotiation", "crm", "merchandising", "product knowledge", "communication", "cash handling", "target achievement"],
})

# More ways real resumes word the same skill (added to the aliases above)
_MORE_ALIASES = {
    "loans": ["loan", "lending"], "banking operations": ["banking", "bank", "banker"], "teller operations": ["teller", "cash handling"],
    "credit analysis": ["credit"], "investments": ["investment", "portfolio"], "deposits": ["deposit"], "mortgage": ["mortgages"],
    "teaching": ["teacher", "instruction", "instructing"], "lesson planning": ["lesson plans", "lesson plan", "lessons"],
    "classroom management": ["classroom"], "curriculum development": ["curriculum"],
    "student assessment": ["assessment", "assessments", "grading"], "parent communication": ["parents", "parent conferences"],
    "differentiated instruction": ["differentiation", "differentiated"], "technology integration": ["smartboard", "google classroom"],
    "art education": ["arts", "language arts", "art"],
    "accounting": ["accountant"], "general ledger": ["ledger"], "reconciliation": ["reconciliations", "reconciled"],
    "accounts payable": ["payable"], "accounts receivable": ["receivable"], "auditing": ["audit"], "taxation": ["tax"],
    "financial reporting": ["financial statements"], "financial statements": ["financial reporting"], "journal entries": ["journal"],
    "patient advocacy": ["advocate", "advocacy", "patient advocate"], "case management": ["case manager", "caseload"],
    "child welfare": ["child", "children", "families", "family"], "counseling": ["counselor", "counselling", "treatment"],
    "community outreach": ["outreach"], "legal research": ["legal"], "healthcare": ["health care", "patients"],
    "agriculture": ["agricultural", "agronomy"], "research": ["researcher"], "laboratory": ["lab"],
    "plant science": ["plant", "botany"], "environmental science": ["environmental", "ecology"], "food safety": ["food science"],
    "grant writing": ["grant", "grants"],
    "merchandising": ["merchandise"], "fashion": ["apparel", "garment", "clothing"], "inventory management": ["inventory", "stock control"],
    "retail sales": ["retail", "store"], "buying": ["purchasing", "sourcing"], "visual merchandising": ["displays"],
    "claims processing": ["claims", "claim"], "automotive knowledge": ["automobile", "automotive", "vehicle", "auto"],
    "aviation maintenance": ["aviation", "maintenance", "repair"], "inspection": ["inspect"], "flight operations": ["flight"],
    "regulations": ["faa", "regulatory"], "call handling": ["customer calls", "call center", "calls"],
    "escalation handling": ["escalations", "escalation"], "metrics": ["kpis", "sla"], "teamwork": ["team player", "collaboration"],
    "client relationship": ["relationship building", "clients"], "revenue growth": ["revenue", "increased sales"],
    "strategic planning": ["strategy"], "marketing": ["market"], "business development": ["development manager"],
    "cooking": ["cuisine", "chef", "culinary"], "menu planning": ["menu", "recipes", "recipe"],
    "kitchen management": ["kitchen"], "culinary arts": ["culinary"], "cost control": ["food cost"],
    "construction management": ["construction"], "site supervision": ["job site", "site management"],
    "contractors": ["contractor"], "subcontractors": ["subcontractor"], "estimation": ["estimating"],
    "consulting": ["consultant"], "implementation": ["implement"], "client management": ["client"],
    "graphic design": ["graphic", "designer"], "adobe indesign": ["indesign"], "branding": ["brand"], "layout design": ["layout"],
    "digital marketing": ["digital media"], "campaign management": ["campaigns", "campaign"], "content creation": ["content"],
    "engineering design": ["design"], "manufacturing": ["assembly", "production"],
    "mechanical engineering": ["mechanical"], "electrical engineering": ["electrical"],
    "personal training": ["personal trainer", "trainer"], "exercise programming": ["exercise", "workout"],
    "group fitness": ["fitness classes", "group classes"], "motivation": ["motivating"],
    "patient care": ["patient"], "medical records": ["ehr", "charting"], "clinical": ["hospital", "physician", "nursing"],
    "human resources": ["hr", "human resource"], "recruitment": ["recruiting", "hiring"],
    "benefits administration": ["benefits"], "performance management": ["performance reviews", "appraisal"],
    "training and development": ["training"], "hris": ["hr information system"],
    "operations management": ["operations"], "process improvement": ["six sigma", "continuous improvement"],
    "kpi": ["kpis"], "press releases": ["press release", "releases"], "event planning": ["events", "event management"],
    "media relations": ["media", "press"], "crisis communication": ["crisis management"], "campaigns": ["campaign"],
    "sales": ["selling"], "product knowledge": ["product"], "target achievement": ["sales targets", "quotas"],
}
for _k, _v in _MORE_ALIASES.items():
    ALIASES[_k] = list(dict.fromkeys(ALIASES.get(_k, []) + _v))


def youtube_link(skill):
    """A search link that never breaks - works for every skill."""
    return ("Watch on YouTube", "https://www.youtube.com/results?search_query=" + quote_plus(f"{skill} tutorial for beginners"))
