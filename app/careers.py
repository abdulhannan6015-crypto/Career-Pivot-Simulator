# Illustrative starter dataset. Salary figures are estimates, not guarantees.
CAREERS = {
 "Software Developer": {
  "description": "Builds, tests and maintains software applications and services.",
  "skills": {"Python": 3, "Problem Solving": 3, "Git": 2, "SQL": 2, "Communication": 2},
  "salary": 180000, "level": "Entry to mid-level"
 },
 "Data Analyst": {
  "description": "Turns data into useful insights through analysis, reporting and visualization.",
  "skills": {"SQL": 3, "Excel": 3, "Python": 2, "Data Visualization": 3, "Communication": 2},
  "salary": 150000, "level": "Entry to mid-level"
 },
 "UI/UX Designer": {
  "description": "Researches user needs and designs intuitive digital product experiences.",
  "skills": {"Figma": 3, "User Research": 3, "Visual Design": 3, "Communication": 2, "Problem Solving": 2},
  "salary": 135000, "level": "Entry to mid-level"
 },
 "Digital Marketing Specialist": {
  "description": "Plans and evaluates digital campaigns across search, social and content channels.",
  "skills": {"SEO": 3, "Content Writing": 3, "Analytics": 2, "Social Media": 3, "Communication": 3},
  "salary": 120000, "level": "Entry to mid-level"
 },
 "Project Manager": {
  "description": "Coordinates people, schedules, budgets and delivery risks to complete projects.",
  "skills": {"Project Planning": 3, "Communication": 4, "Leadership": 3, "Risk Management": 2, "Problem Solving": 3},
  "salary": 200000, "level": "Mid-level"
 },
 "Cybersecurity Analyst": {
  "description": "Monitors systems, investigates threats and helps protect digital assets.",
  "skills": {"Networking": 3, "Linux": 3, "Security Fundamentals": 3, "Problem Solving": 3, "Python": 2},
  "salary": 190000, "level": "Entry to mid-level"
 },
 "Graphic Designer": {
  "description": "Creates visual assets and communication materials for brands and products.",
  "skills": {"Visual Design": 4, "Adobe Photoshop": 3, "Typography": 3, "Figma": 2, "Communication": 2},
  "salary": 100000, "level": "Entry to mid-level"
 },
 "Human Resources Specialist": {
  "description": "Supports hiring, employee relations, onboarding and people operations.",
  "skills": {"Communication": 4, "Recruitment": 3, "Conflict Resolution": 3, "Organization": 3, "Excel": 2},
  "salary": 110000, "level": "Entry to mid-level"
 },
 "Software Engineer": {
  "description": "Designs, develops, tests and maintains reliable software applications, services and systems.",
  "skills": {"Python": 3, "Java": 3, "Data Structures": 3, "Algorithms": 3, "Git": 2, "OOP": 3, "SQL": 2, "Problem Solving": 3},
  "salary": 200000, "level": "Entry to mid-level",
  "responsibilities": ["Design and implement application features", "Write clean, testable and maintainable code", "Debug software and review code", "Collaborate with product, QA and engineering teams"],
  "subjects": ["Programming Fundamentals", "Object-Oriented Programming", "Data Structures and Algorithms", "Software Engineering", "Database Systems", "Operating Systems"],
  "tools": ["Git and GitHub", "VS Code or IntelliJ IDEA", "Postman", "PyTest or JUnit", "Docker"],
  "soft_skills": ["Problem solving", "Communication", "Teamwork", "Time management"],
  "roadmap": ["Strengthen one programming language and OOP", "Practice data structures and algorithms", "Learn Git, testing and debugging", "Build and deploy two portfolio applications"]
 },
 "Cybersecurity Engineer": {
  "description": "Protects applications, networks and infrastructure by identifying vulnerabilities and designing security controls.",
  "skills": {"Networking": 3, "Linux": 3, "Security Fundamentals": 4, "Python": 2, "Cryptography": 2, "Operating Systems": 3, "Problem Solving": 3},
  "salary": 220000, "level": "Entry to mid-level",
  "responsibilities": ["Assess systems for vulnerabilities", "Configure security controls and monitoring", "Investigate incidents and document findings", "Support secure system design and risk reduction"],
  "subjects": ["Computer Networks", "Operating Systems", "Information Security", "Cryptography", "Computer Architecture", "Ethical Hacking"],
  "tools": ["Linux", "Wireshark", "Nmap", "Burp Suite", "SIEM platforms", "Python"],
  "soft_skills": ["Analytical thinking", "Attention to detail", "Clear reporting", "Ethical judgment"],
  "roadmap": ["Learn networking and Linux fundamentals", "Study security principles and common vulnerabilities", "Practice in legal labs and CTF environments", "Build incident-analysis and hardening projects"]
 },
 "Database Engineer": {
  "description": "Designs, builds, optimizes and maintains databases that store and serve application data reliably.",
  "skills": {"SQL": 4, "Database Design": 3, "Database Administration": 3, "Python": 2, "Linux": 2, "Data Modeling": 3, "Problem Solving": 3},
  "salary": 190000, "level": "Entry to mid-level",
  "responsibilities": ["Design schemas and data models", "Write and optimize SQL queries", "Manage backups, access and database performance", "Support data integrity, availability and recovery"],
  "subjects": ["Database Systems", "Data Structures", "Operating Systems", "Computer Networks", "Distributed Systems", "Information Security"],
  "tools": ["PostgreSQL", "MySQL", "SQLite", "SQL Server", "pgAdmin", "DBeaver"],
  "soft_skills": ["Analytical thinking", "Precision", "Documentation", "Collaboration"],
  "roadmap": ["Master SQL and relational database concepts", "Practice normalization and schema design", "Learn indexing, transactions and query optimization", "Build a database-backed application and backup plan"]
 },
 "Network Engineer": {
  "description": "Plans, configures and troubleshoots computer networks that connect users, devices and services.",
  "skills": {"Networking": 4, "TCP/IP": 3, "Linux": 2, "Network Security": 3, "Troubleshooting": 3, "Operating Systems": 2},
  "salary": 175000, "level": "Entry to mid-level",
  "responsibilities": ["Configure routers, switches and network services", "Monitor network performance and availability", "Troubleshoot connectivity and routing issues", "Apply network security and access controls"],
  "subjects": ["Computer Networks", "Data Communication", "Operating Systems", "Network Security", "Computer Architecture"],
  "tools": ["Cisco Packet Tracer", "Wireshark", "Linux", "GNS3", "PuTTY"],
  "soft_skills": ["Troubleshooting", "Communication", "Calm under pressure", "Documentation"],
  "roadmap": ["Learn OSI, TCP/IP, subnetting and routing", "Practice switching and routing in simulators", "Learn DNS, DHCP, VLANs and firewalls", "Document and troubleshoot a small network lab"]
 },
 "AI / Machine Learning Engineer": {
  "description": "Develops data-driven models and integrates machine learning systems into software products.",
  "skills": {"Python": 4, "Statistics": 3, "Linear Algebra": 3, "Machine Learning": 3, "Data Analysis": 3, "SQL": 2, "Algorithms": 2},
  "salary": 250000, "level": "Entry to mid-level",
  "responsibilities": ["Prepare and analyze datasets", "Train, evaluate and improve machine learning models", "Build reproducible model pipelines", "Deploy and monitor model-powered features"],
  "subjects": ["Programming Fundamentals", "Data Structures and Algorithms", "Linear Algebra", "Probability and Statistics", "Artificial Intelligence", "Machine Learning", "Database Systems"],
  "tools": ["Python", "Jupyter", "NumPy", "Pandas", "scikit-learn", "PyTorch or TensorFlow", "Git"],
  "soft_skills": ["Experiment design", "Critical thinking", "Communication", "Persistence"],
  "roadmap": ["Build Python, statistics and linear algebra foundations", "Learn data preparation and visualization", "Study supervised and unsupervised learning", "Complete end-to-end model projects and deploy one"]
 },
 "Cloud / DevOps Engineer": {
  "description": "Automates software delivery and operates scalable cloud infrastructure, deployment pipelines and production systems.",
  "skills": {"Linux": 3, "Networking": 3, "Cloud Computing": 3, "Docker": 3, "CI/CD": 3, "Git": 3, "Scripting": 2, "Monitoring": 2},
  "salary": 230000, "level": "Entry to mid-level",
  "responsibilities": ["Build and maintain CI/CD pipelines", "Provision and manage cloud infrastructure", "Containerize and deploy applications", "Monitor reliability, security and performance"],
  "subjects": ["Operating Systems", "Computer Networks", "Distributed Systems", "Software Engineering", "Information Security", "Cloud Computing"],
  "tools": ["Linux", "Docker", "Kubernetes", "GitHub Actions", "Terraform", "AWS, Azure or Google Cloud"],
  "soft_skills": ["Automation mindset", "Problem solving", "Collaboration", "Incident communication"],
  "roadmap": ["Learn Linux, networking and scripting", "Use Git and build a CI/CD pipeline", "Containerize an application with Docker", "Deploy to a cloud platform and add monitoring"]
 },
}
COMMON_SKILLS = sorted({s for career in CAREERS.values() for s in career["skills"]} |
 {"JavaScript", "HTML/CSS", "Public Speaking", "Teamwork", "Adaptability", "Critical Thinking",
  "Java", "Data Structures", "Algorithms", "OOP", "Cryptography", "Operating Systems",
  "Database Design", "Database Administration", "Data Modeling", "TCP/IP", "Network Security",
  "Troubleshooting", "Statistics", "Linear Algebra", "Machine Learning", "Data Analysis",
  "Cloud Computing", "Docker", "CI/CD", "Scripting", "Monitoring"})
