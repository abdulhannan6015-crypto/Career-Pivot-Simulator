import json
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from .db import get_db
from .careers import CAREERS, COMMON_SKILLS

bp = Blueprint("main", __name__)

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "warning")
            return redirect(url_for("main.login"))
        return view(*args, **kwargs)
    return wrapped

def current_user():
    if not session.get("user_id"):
        return None
    return get_db().execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()

@bp.app_context_processor
def inject_user():
    return {"logged_in_user": current_user(), "career_names": sorted(CAREERS)}

@bp.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("main.dashboard"))
    return render_template("index.html")

@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email and a password of at least 8 characters.", "danger")
            return render_template("auth.html", mode="register")
        db = get_db()
        try:
            cur = db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                             (name, email, generate_password_hash(password)))
            db.execute("INSERT INTO profiles(user_id, location) VALUES(?, 'Pakistan')", (cur.lastrowid,))
            db.commit()
        except Exception:
            db.rollback()
            flash("That email is already registered. Please log in instead.", "danger")
            return render_template("auth.html", mode="register")
        session.clear()
        session["user_id"] = cur.lastrowid
        flash("Your account is ready. Complete your career profile to get started.", "success")
        return redirect(url_for("main.profile"))
    return render_template("auth.html", mode="register")

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Incorrect email or password.", "danger")
            return render_template("auth.html", mode="login")
        session.clear()
        session["user_id"] = user["id"]
        return redirect(url_for("main.dashboard"))
    return render_template("auth.html", mode="login")

@bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("main.index"))

@bp.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    profile = db.execute("SELECT * FROM profiles WHERE user_id=?", (session["user_id"],)).fetchone()
    skills = db.execute("SELECT * FROM user_skills WHERE user_id=? ORDER BY skill_name", (session["user_id"],)).fetchall()
    simulations = db.execute("SELECT * FROM simulations WHERE user_id=? ORDER BY created_at DESC LIMIT 5", (session["user_id"],)).fetchall()
    total_required = sum(len(c["skills"]) for c in CAREERS.values())
    skill_component = (sum(r["proficiency"] for r in skills) / (5 * len(skills))) if skills else 0
    education_component = 1 if profile and profile.get("education") else 0
    experience_component = min((profile["experience_years"] or 0) / 5, 1)
    readiness = round((skill_component * .70 + education_component * .15 + experience_component * .15) * 100)
    goals = db.execute("SELECT COUNT(*) n FROM career_goals WHERE user_id=? AND completed=1", (session["user_id"],)).fetchone()["n"]
    badges = db.execute("SELECT badge FROM achievements WHERE user_id=? ORDER BY earned_at DESC", (session["user_id"],)).fetchall()
    return render_template("dashboard.html", profile=profile, skills=skills, simulations=simulations, readiness=readiness, goals_done=goals, badges=badges)

@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()
    if request.method == "POST":
        db.execute("""UPDATE profiles SET current_career=?, education=?, experience_years=?, location=?, phone=?, headline=?, portfolio_url=?, linkedin_url=?, career_goal=?, preferred_work=?, preferred_language=?, updated_at=CURRENT_TIMESTAMP WHERE user_id=?""",
                   (request.form.get("current_career","").strip(), request.form.get("education","").strip(),
                    max(0, min(60, int(request.form.get("experience_years",0) or 0))), request.form.get("location","Pakistan").strip(),
                    request.form.get("phone","").strip(), request.form.get("headline","").strip(), request.form.get("portfolio_url","").strip(),
                    request.form.get("linkedin_url","").strip(), request.form.get("career_goal","").strip(), request.form.get("preferred_work","Any"),
                    request.form.get("preferred_language","English"), session["user_id"]))
        db.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("main.dashboard"))
    profile = db.execute("SELECT * FROM profiles WHERE user_id=?", (session["user_id"],)).fetchone()
    skills = db.execute("SELECT * FROM user_skills WHERE user_id=? ORDER BY skill_name", (session["user_id"],)).fetchall()
    return render_template("profile.html", profile=profile, skills=skills)

@bp.route("/skills", methods=["GET", "POST"])
@login_required
def skills():
    db = get_db()
    if request.method == "POST":
        name = request.form.get("skill_name","").strip()
        category = request.form.get("category","Technical")
        try:
            level = int(request.form.get("proficiency", 1))
        except ValueError:
            level = 1
        if not name or len(name) > 60 or level not in range(1,6):
            flash("Enter a skill name and select a proficiency level.", "danger")
        else:
            try:
                db.execute("INSERT INTO user_skills(user_id,skill_name,category,proficiency) VALUES(?,?,?,?)",
                           (session["user_id"], name, category if category in ("Technical","Soft") else "Technical", level))
                db.commit()
                flash("Skill added.", "success")
            except Exception:
                db.rollback()
                flash("That skill is already in your profile.", "warning")
        return redirect(url_for("main.skills"))
    rows = db.execute("SELECT * FROM user_skills WHERE user_id=? ORDER BY skill_name", (session["user_id"],)).fetchall()
    return render_template("skills.html", skills=rows, common_skills=COMMON_SKILLS)

@bp.route("/skills/<int:skill_id>/delete", methods=["POST"])
@login_required
def delete_skill(skill_id):
    db = get_db()
    db.execute("DELETE FROM user_skills WHERE id=? AND user_id=?", (skill_id, session["user_id"]))
    db.commit()
    flash("Skill removed.", "success")
    return redirect(url_for("main.skills"))

@bp.route("/careers")
@login_required
def careers():
    q = request.args.get("q","").strip().lower()
    filtered = [(name, data) for name, data in CAREERS.items() if q in name.lower() or q in data["description"].lower()]
    return render_template("careers.html", careers=filtered, query=q)

def build_analysis(user_id, target):
    db = get_db()
    profile = db.execute("SELECT * FROM profiles WHERE user_id=?", (user_id,)).fetchone()
    skills = db.execute("SELECT skill_name, proficiency FROM user_skills WHERE user_id=?", (user_id,)).fetchall()
    owned = {r["skill_name"].casefold(): (r["skill_name"], r["proficiency"]) for r in skills}
    required = CAREERS[target]["skills"]
    matched, gaps = [], []
    for skill, needed in required.items():
        found = owned.get(skill.casefold())
        if found and found[1] >= needed:
            matched.append({"skill": skill, "level": found[1], "required": needed})
        else:
            gaps.append({"skill": skill, "current": found[1] if found else 0, "required": needed,
                         "status": "Improve proficiency" if found else "Not added"})
    score = round((len(matched) / max(1, len(required))) * 100)
    current = profile["current_career"] or "Not specified"
    current_salary = CAREERS.get(current, {}).get("salary")
    target_salary = CAREERS[target]["salary"]
    roadmap = []
    for gap in gaps:
        roadmap.append({"title": f"Develop {gap['skill']}", "detail": f"Reach proficiency level {gap['required']} (1–5).",
                        "priority": "High" if gap["current"] == 0 else "Medium"})
    if not roadmap:
        roadmap.append({"title": "Build a portfolio project", "detail": "Apply your skills in a practical project and document the result.", "priority": "Recommended"})
    # Career-specific learning milestones come from the local career catalogue.
    for index, step in enumerate(CAREERS[target].get("roadmap", []), start=1):
        roadmap.append({"title": f"Career roadmap {index}: {step}", "detail": "Follow this stage as part of your structured learning path.", "priority": "Recommended"})
    roadmap += [
      {"title":"Update your CV and professional profile","detail":f"Highlight transferable skills relevant to {target}.","priority":"Recommended"},
      {"title":"Prepare for interviews","detail":"Practice role-specific questions and explain your transition story.","priority":"Recommended"}
    ]
    return {
      "current_career": current, "target_career": target, "description": CAREERS[target]["description"],
      "career_level": CAREERS[target]["level"], "match_score": score, "matched": matched, "gaps": gaps,
      "current_salary": current_salary, "target_salary": target_salary, "salary_difference": (target_salary-current_salary) if current_salary is not None else None,
      "roadmap": roadmap, "skills_count": len(owned), "required_count": len(required),
      "responsibilities": CAREERS[target].get("responsibilities", []),
      "related_subjects": CAREERS[target].get("subjects", []),
      "recommended_tools": CAREERS[target].get("tools", []),
      "soft_skills": CAREERS[target].get("soft_skills", [])
    }

@bp.route("/simulate", methods=["GET", "POST"])
@login_required
def simulate():
    if request.method == "POST":
        target = request.form.get("target_career","")
        if target not in CAREERS:
            flash("Please select a valid target career.", "danger")
            return redirect(url_for("main.simulate"))
        result = build_analysis(session["user_id"], target)
        db = get_db()
        cur = db.execute("""INSERT INTO simulations(user_id,current_career,target_career,location,match_score,current_salary,target_salary,result_json)
                            VALUES(?,?,?,?,?,?,?,?)""",
                         (session["user_id"], result["current_career"], target,
                          db.execute("SELECT location FROM profiles WHERE user_id=?", (session["user_id"],)).fetchone()["location"],
                          result["match_score"], result["current_salary"], result["target_salary"], json.dumps(result)))
        sim_id = cur.lastrowid
        for i, _ in enumerate(result["roadmap"]):
            db.execute("INSERT INTO roadmap_progress(simulation_id,step_index,completed) VALUES(?,?,0)", (sim_id, i))
        db.execute("INSERT OR IGNORE INTO achievements(user_id,badge) VALUES(?,?)", (session["user_id"], "Career explorer"))
        db.execute("INSERT INTO notifications(user_id,message) VALUES(?,?)", (session["user_id"], f"Your {target} career simulation is ready."))
        db.commit()
        return redirect(url_for("main.simulation_detail", simulation_id=sim_id))
    return render_template("simulate.html", careers=sorted(CAREERS))

@bp.route("/simulation/<int:simulation_id>")
@login_required
def simulation_detail(simulation_id):
    db = get_db()
    sim = db.execute("SELECT * FROM simulations WHERE id=? AND user_id=?", (simulation_id, session["user_id"])).fetchone()
    if not sim:
        flash("Simulation not found.", "danger")
        return redirect(url_for("main.history"))
    result = json.loads(sim["result_json"])
    progress = db.execute("SELECT * FROM roadmap_progress WHERE simulation_id=? ORDER BY step_index", (simulation_id,)).fetchall()
    done = sum(r["completed"] for r in progress)
    return render_template("simulation.html", sim=sim, result=result, progress=progress, done=done)

@bp.route("/simulation/<int:simulation_id>/progress/<int:step_index>", methods=["POST"])
@login_required
def update_progress(simulation_id, step_index):
    db = get_db()
    owned = db.execute("SELECT id FROM simulations WHERE id=? AND user_id=?", (simulation_id, session["user_id"])).fetchone()
    if not owned:
        return jsonify({"error":"Not found"}), 404
    row = db.execute("SELECT completed FROM roadmap_progress WHERE simulation_id=? AND step_index=?", (simulation_id, step_index)).fetchone()
    if not row:
        return jsonify({"error":"Step not found"}), 404
    new_value = 0 if row["completed"] else 1
    db.execute("UPDATE roadmap_progress SET completed=? WHERE simulation_id=? AND step_index=?", (new_value, simulation_id, step_index))
    db.commit()
    total = db.execute("SELECT COUNT(*) n FROM roadmap_progress WHERE simulation_id=?", (simulation_id,)).fetchone()["n"]
    done = db.execute("SELECT COUNT(*) n FROM roadmap_progress WHERE simulation_id=? AND completed=1", (simulation_id,)).fetchone()["n"]
    return jsonify({"completed":new_value, "done":done, "total":total, "percent":round(done/total*100) if total else 0})

@bp.route("/history")
@login_required
def history():
    rows = get_db().execute("SELECT * FROM simulations WHERE user_id=? ORDER BY created_at DESC", (session["user_id"],)).fetchall()
    return render_template("history.html", simulations=rows)

@bp.route("/simulation/<int:simulation_id>/delete", methods=["POST"])
@login_required
def delete_simulation(simulation_id):
    db = get_db()
    db.execute("DELETE FROM simulations WHERE id=? AND user_id=?", (simulation_id, session["user_id"]))
    db.commit()
    flash("Simulation deleted.", "success")
    return redirect(url_for("main.history"))

@bp.app_errorhandler(404)
def not_found(_):
    return render_template("error.html", code=404, message="The page you requested could not be found."), 404

# ---------------- Advanced career-planning modules ----------------
TRANSFER_MAP = {
 "Communication": ["Project Manager", "Human Resources Specialist", "Digital Marketing Specialist"],
  "Problem Solving": ["Software Developer", "Software Engineer", "Data Analyst", "Cybersecurity Analyst", "Cybersecurity Engineer", "Database Engineer", "Network Engineer", "AI / Machine Learning Engineer", "Cloud / DevOps Engineer", "Project Manager"],
 "Excel": ["Data Analyst", "Human Resources Specialist"],
  "Python": ["Software Developer", "Software Engineer", "Data Analyst", "Cybersecurity Analyst", "Cybersecurity Engineer", "Database Engineer", "AI / Machine Learning Engineer"],
 "Visual Design": ["UI/UX Designer", "Graphic Designer"],
 "Leadership": ["Project Manager", "Human Resources Specialist"],
 "Content Writing": ["Digital Marketing Specialist"],
 "Organization": ["Project Manager", "Human Resources Specialist"],
  "SQL": ["Data Analyst", "Software Developer", "Software Engineer", "Database Engineer", "AI / Machine Learning Engineer"],
 "Teamwork": ["Project Manager", "Human Resources Specialist", "UI/UX Designer"],
 "Java": ["Software Engineer"],
 "Data Structures": ["Software Engineer", "AI / Machine Learning Engineer"],
 "Algorithms": ["Software Engineer", "AI / Machine Learning Engineer"],
 "OOP": ["Software Engineer"],
 "Cryptography": ["Cybersecurity Engineer"],
 "Operating Systems": ["Software Engineer", "Cybersecurity Engineer", "Network Engineer", "Cloud / DevOps Engineer"],
 "Database Design": ["Database Engineer"],
 "Database Administration": ["Database Engineer"],
 "Data Modeling": ["Database Engineer", "AI / Machine Learning Engineer"],
 "TCP/IP": ["Network Engineer", "Cybersecurity Engineer", "Cloud / DevOps Engineer"],
 "Network Security": ["Network Engineer", "Cybersecurity Engineer"],
 "Troubleshooting": ["Network Engineer", "Cloud / DevOps Engineer"],
 "Statistics": ["AI / Machine Learning Engineer"],
 "Linear Algebra": ["AI / Machine Learning Engineer"],
 "Machine Learning": ["AI / Machine Learning Engineer"],
 "Data Analysis": ["AI / Machine Learning Engineer", "Data Analyst"],
 "Cloud Computing": ["Cloud / DevOps Engineer"],
 "Docker": ["Cloud / DevOps Engineer"],
 "CI/CD": ["Cloud / DevOps Engineer"],
 "Scripting": ["Cloud / DevOps Engineer", "Cybersecurity Engineer"],
 "Monitoring": ["Cloud / DevOps Engineer", "Cybersecurity Engineer"],
}
LEARNING = {
 "Python": [("Python for Everybody", "https://www.freecodecamp.org/learn/scientific-computing-with-python/", "Free", "Beginner")],
 "SQL": [("SQL Tutorial", "https://www.sqltutorial.org/", "Free", "Beginner")],
 "Excel": [("Excel training", "https://support.microsoft.com/excel", "Free", "Beginner")],
 "Data Visualization": [("Power BI learning", "https://learn.microsoft.com/training/powerplatform/power-bi/", "Free", "Beginner")],
 "Figma": [("Figma Learn", "https://help.figma.com/hc/en-us/categories/360002051613-Learn-design", "Free", "Beginner")],
 "SEO": [("Google SEO Starter Guide", "https://developers.google.com/search/docs/fundamentals/seo-starter-guide", "Free", "Beginner")],
 "Networking": [("Cisco Networking Basics", "https://skillsforall.com/", "Free", "Beginner")],
 "Java": [("dev.java learning resources", "https://dev.java/learn/", "Free", "Beginner")],
 "Data Structures": [("VisuAlgo", "https://visualgo.net/en", "Free", "Beginner to intermediate")],
 "Algorithms": [("Princeton Algorithms", "https://algs4.cs.princeton.edu/home/", "Free", "Intermediate")],
 "OOP": [("Microsoft Learn: Object-oriented programming", "https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/tutorials/oop", "Free", "Beginner")],
 "Cryptography": [("Crypto 101", "https://www.crypto101.io/", "Free", "Beginner")],
 "Operating Systems": [("OSTEP", "https://pages.cs.wisc.edu/~remzi/OSTEP/", "Free", "Beginner to intermediate")],
 "Database Design": [("PostgreSQL Documentation", "https://www.postgresql.org/docs/", "Free", "Beginner")],
 "Database Administration": [("PostgreSQL Documentation", "https://www.postgresql.org/docs/", "Free", "Intermediate")],
 "Data Modeling": [("Database design tutorial", "https://www.sqltutorial.org/", "Free", "Beginner")],
 "TCP/IP": [("Cloudflare Learning: What is TCP/IP?", "https://www.cloudflare.com/learning/network-layer/what-is-tcp-ip/", "Free", "Beginner")],
 "Network Security": [("Cisco Skills for All", "https://skillsforall.com/", "Free", "Beginner")],
 "Troubleshooting": [("Cisco Networking Basics", "https://skillsforall.com/", "Free", "Beginner")],
 "Statistics": [("Khan Academy Statistics", "https://www.khanacademy.org/math/statistics-probability", "Free", "Beginner")],
 "Linear Algebra": [("3Blue1Brown Essence of Linear Algebra", "https://www.3blue1brown.com/topics/linear-algebra", "Free", "Beginner")],
 "Machine Learning": [("Google Machine Learning Crash Course", "https://developers.google.com/machine-learning/crash-course", "Free", "Beginner")],
 "Data Analysis": [("Kaggle Learn", "https://www.kaggle.com/learn", "Free", "Beginner")],
 "Cloud Computing": [("Microsoft Learn: Azure fundamentals", "https://learn.microsoft.com/training/azure/", "Free", "Beginner")],
 "Docker": [("Docker Get Started", "https://docs.docker.com/get-started/", "Free", "Beginner")],
 "CI/CD": [("GitHub Actions documentation", "https://docs.github.com/actions", "Free", "Beginner")],
 "Scripting": [("Bash Guide", "https://mywiki.wooledge.org/BashGuide", "Free", "Beginner")],
 "Monitoring": [("Prometheus documentation", "https://prometheus.io/docs/introduction/overview/", "Free", "Beginner")],

 "Linux": [("Linux Journey", "https://linuxjourney.com/", "Free", "Beginner")],
 "Communication": [("Communication skills resources", "https://www.coursera.org/browse/business/leadership-and-management", "Free and paid", "All levels")]
}
JOB_SAMPLES = [
 {"title":"Junior Data Analyst", "company":"Sample employer listing", "location":"Karachi / Remote", "type":"Full-time", "skills":"SQL, Excel, data visualization", "career":"Data Analyst"},
 {"title":"Associate UX Designer", "company":"Sample employer listing", "location":"Remote / Hybrid", "type":"Full-time", "skills":"Figma, user research, visual design", "career":"UI/UX Designer"},
 {"title":"Marketing Coordinator", "company":"Sample employer listing", "location":"Lahore / Remote", "type":"Entry-level", "skills":"SEO, content writing, analytics", "career":"Digital Marketing Specialist"},
 {"title":"IT Support & Security Trainee", "company":"Sample employer listing", "location":"Islamabad / On-site", "type":"Trainee", "skills":"Networking, Linux, security fundamentals", "career":"Cybersecurity Analyst"},
 {"title":"Junior Software Engineer", "company":"Sample employer listing", "location":"Karachi / Hybrid", "type":"Entry-level", "skills":"Java, Python, OOP, data structures, Git", "career":"Software Engineer"},
 {"title":"Security Operations Engineer Trainee", "company":"Sample employer listing", "location":"Remote / Hybrid", "type":"Trainee", "skills":"Linux, networking, cryptography, security fundamentals", "career":"Cybersecurity Engineer"},
 {"title":"Junior Database Engineer", "company":"Sample employer listing", "location":"Karachi / Remote", "type":"Entry-level", "skills":"SQL, database design, PostgreSQL, data modeling", "career":"Database Engineer"},
 {"title":"Network Engineer Intern", "company":"Sample employer listing", "location":"Islamabad / Hybrid", "type":"Internship", "skills":"TCP/IP, routing, switching, Wireshark", "career":"Network Engineer"},
 {"title":"Machine Learning Intern", "company":"Sample employer listing", "location":"Remote", "type":"Internship", "skills":"Python, statistics, machine learning, data analysis", "career":"AI / Machine Learning Engineer"},
 {"title":"Cloud / DevOps Trainee", "company":"Sample employer listing", "location":"Remote / Hybrid", "type":"Trainee", "skills":"Linux, Docker, CI/CD, cloud computing, Git", "career":"Cloud / DevOps Engineer"}
]

@bp.route("/assessment", methods=["GET", "POST"])
@login_required
def assessment():
    questions = ["I enjoy solving logical problems", "I like creating visual or written content", "I enjoy helping and advising people", "I like organizing tasks and coordinating teams", "I enjoy investigating data and finding patterns", "I am curious about technology and how systems work"]
    if request.method == "POST":
        answers = [max(1, min(5, int(request.form.get(f"q{i}", 3)))) for i in range(len(questions))]
        interests = []
        if answers[0] >= 4 or answers[4] >= 4: interests += ["Data Analyst", "Software Developer"]
        if answers[1] >= 4: interests += ["UI/UX Designer", "Graphic Designer", "Digital Marketing Specialist"]
        if answers[2] >= 4: interests += ["Human Resources Specialist", "Project Manager"]
        if answers[3] >= 4: interests += ["Project Manager", "Human Resources Specialist"]
        if answers[5] >= 4:
            interests += ["Cybersecurity Analyst", "Cybersecurity Engineer", "Software Developer",
                          "Software Engineer", "Database Engineer", "Network Engineer",
                          "AI / Machine Learning Engineer", "Cloud / DevOps Engineer"]
        if answers[0] >= 4: interests += ["Software Engineer", "AI / Machine Learning Engineer"]
        if answers[4] >= 4: interests += ["Database Engineer", "AI / Machine Learning Engineer"]
        if answers[5] >= 5: interests += ["Cloud / DevOps Engineer", "Network Engineer", "Cybersecurity Engineer"]
        ranked = sorted({c: interests.count(c) for c in interests}.items(), key=lambda x: x[1], reverse=True)
        db = get_db(); db.execute("INSERT INTO career_assessments(user_id,answers_json,interests_json) VALUES(?,?,?)", (session["user_id"], json.dumps(answers), json.dumps([x[0] for x in ranked])))
        db.commit(); flash("Your interest assessment has been saved.", "success")
        return render_template("feature_page.html", title="Your interest results", eyebrow="PERSONALITY & INTERESTS", intro="A preference-based guide, not a clinical personality test.", results=[{"title":c,"detail":CAREERS[c]["description"]} for c,_ in ranked[:4]], back=url_for("main.dashboard"))
    return render_template("assessment.html", questions=questions)

@bp.route("/compare", methods=["GET", "POST"])
@login_required
def compare():
    selected = request.form.getlist("careers") if request.method == "POST" else request.args.getlist("career")
    if request.method == "POST" and not 2 <= len(selected) <= 3:
        flash("Choose two or three careers to compare.", "warning")
    valid = [c for c in selected if c in CAREERS][:3]
    comparison = []
    if len(valid) >= 2:
        for c in valid:
            required=CAREERS[c]["skills"]; owned={r["skill_name"].casefold():r["proficiency"] for r in get_db().execute("SELECT skill_name,proficiency FROM user_skills WHERE user_id=?",(session["user_id"],)).fetchall()}
            matched=sum(1 for s,l in required.items() if owned.get(s.casefold(),0)>=l)
            comparison.append({"name":c,"salary":CAREERS[c]["salary"],"score":round(matched/len(required)*100),"gaps":[s for s,l in required.items() if owned.get(s.casefold(),0)<l],"level":CAREERS[c]["level"]})
    return render_template("compare.html", careers=sorted(CAREERS), comparison=comparison)

@bp.route("/transferable")
@login_required
def transferable():
    skills=get_db().execute("SELECT skill_name,proficiency FROM user_skills WHERE user_id=?",(session["user_id"],)).fetchall(); found={}
    for row in skills:
        for career in TRANSFER_MAP.get(row["skill_name"],[]): found.setdefault(career,[]).append(row["skill_name"])
    suggestions=sorted([{"title":c,"detail":"Transferable skills: "+", ".join(v)} for c,v in found.items()],key=lambda x:-len(x["detail"]))
    return render_template("feature_page.html",title="Transferable skills",eyebrow="REUSE YOUR EXPERIENCE",intro="Explore careers where your existing strengths may already be valuable.",results=suggestions,back=url_for("main.dashboard"))

@bp.route("/resources")
@login_required
def resources():
    gaps=[]
    for skill, items in LEARNING.items():
        gaps.append({"title":skill,"detail":"Curated learning resource suggestions", "links":items})
    return render_template("resources.html", resources=gaps)

@bp.route("/goals", methods=["GET","POST"])
@login_required
def goals():
    db=get_db()
    if request.method=="POST":
        title=request.form.get("title","").strip(); due=request.form.get("due_date","")
        if title:
            db.execute("INSERT INTO career_goals(user_id,title,due_date) VALUES(?,?,?)",(session["user_id"],title,due))
            db.execute("INSERT INTO notifications(user_id,message) VALUES(?,?)",(session["user_id"],f"New career goal added: {title}")); db.commit(); flash("Career goal added.","success")
        return redirect(url_for("main.goals"))
    rows=db.execute("SELECT * FROM career_goals WHERE user_id=? ORDER BY completed,due_date",(session["user_id"],)).fetchall()
    return render_template("goals.html",goals=rows)

@bp.route("/goals/<int:goal_id>/toggle",methods=["POST"])
@login_required
def toggle_goal(goal_id):
    db=get_db(); row=db.execute("SELECT completed FROM career_goals WHERE id=? AND user_id=?",(goal_id,session["user_id"])).fetchone()
    if row:
        value=0 if row["completed"] else 1
        db.execute("UPDATE career_goals SET completed=? WHERE id=?",(value,goal_id))
        if value:
            db.execute("INSERT OR IGNORE INTO achievements(user_id,badge) VALUES(?,?)",(session["user_id"],"Goal achiever"))
            db.execute("INSERT INTO notifications(user_id,message) VALUES(?,?)",(session["user_id"],"You completed a career goal. Keep the momentum going!"))
        db.commit()
    return redirect(url_for("main.goals"))

@bp.route("/bookmarks",methods=["GET","POST"])
@login_required
def bookmarks():
    db=get_db()
    if request.method=="POST":
        career=request.form.get("career","")
        if career in CAREERS: db.execute("INSERT OR IGNORE INTO bookmarked_careers(user_id,career_name) VALUES(?,?)",(session["user_id"],career)); db.commit()
        return redirect(url_for("main.bookmarks"))
    rows=db.execute("SELECT career_name FROM bookmarked_careers WHERE user_id=?",(session["user_id"],)).fetchall()
    return render_template("feature_page.html",title="Saved careers",eyebrow="YOUR SHORTLIST",intro="Career paths you have bookmarked.",results=[{"title":r["career_name"],"detail":CAREERS[r["career_name"]]["description"]} for r in rows],back=url_for("main.careers"))

@bp.route("/advisor",methods=["GET","POST"])
@login_required
def advisor():
    answer=None
    if request.method=="POST":
        q=request.form.get("question","").lower(); profile=get_db().execute("SELECT * FROM profiles WHERE user_id=?",(session["user_id"],)).fetchone()
        if "skill" in q or "learn" in q: answer="Start with the highest-priority skill gaps in your latest simulation, then use the Learning Resources page to find a learning path."
        elif "salary" in q: answer="Compare salary estimates in your career simulation. The included salary figures are illustrative starter estimates, not live market data."
        elif "resume" in q or "cv" in q: answer="Use Resume Analyzer to extract your experience and skills, then compare them with the requirements of your target role."
        elif "career" in q or "suitable" in q: answer=f"Your current career is {profile['current_career'] or 'not set'}. Complete the interest assessment and compare careers against your saved skills for more relevant guidance."
        else: answer="I can help with career fit, skills to learn, salary comparisons and transition planning. Try asking one of those questions. This built-in advisor uses local guidance rules; it is not a live generative-AI service."
    return render_template("advisor.html",answer=answer)

@bp.route("/jobs")
@login_required
def jobs():
    q=request.args.get("q","").lower(); rows=[j for j in JOB_SAMPLES if q in (j["title"]+j["career"]+j["skills"]+j["location"]).lower()]
    return render_template("jobs.html",jobs=rows)

@bp.route("/interview",methods=["GET","POST"])
@login_required
def interview():
    questions=["Tell me about yourself and why you are moving into this career.","Describe a problem you solved using relevant skills.","How would you approach learning a tool you have never used before?","Tell us about a time you worked with others to deliver a result."]
    feedback=None
    if request.method=="POST":
        answers=[request.form.get(f"a{i}","").strip() for i in range(4)]; score=sum(min(len(a.split())/35,1) for a in answers)*25
        feedback={"score":round(score),"tips":["Use specific examples and measurable outcomes.","Structure answers with Situation, Task, Action and Result (STAR).","Connect your previous experience to the target role."]}
    return render_template("interview.html",questions=questions,feedback=feedback)

@bp.route("/resume",methods=["GET","POST"])
@login_required
def resume():
    analysis=None
    if request.method=="POST":
        file=request.files.get("resume_file")
        if not file or not file.filename: flash("Choose a .txt or .pdf resume.","warning")
        else:
            filename=file.filename[:120]; raw=file.read(4*1024*1024)
            try:
                if filename.lower().endswith(".txt"): content=raw.decode("utf-8",errors="ignore")
                elif filename.lower().endswith(".pdf"):
                    from pypdf import PdfReader
                    import io
                    content="\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(raw)).pages)
                else: raise ValueError("Only PDF and TXT files are supported.")
                words=set(w.strip(".,:;()[]{}") for w in content.lower().split()); skill_list=sorted(s for s in COMMON_SKILLS if s.lower() in words or s.lower() in content.lower())
                analysis={"word_count":len(content.split()),"skills":skill_list,"suggestions":["Add measurable achievements to experience bullets.","Tailor your summary to the target role.","Include evidence for each key skill."]}
                db=get_db(); db.execute("INSERT INTO resumes(user_id,filename,extracted_text,analysis_json) VALUES(?,?,?,?)",(session["user_id"],filename,content[:50000],json.dumps(analysis))); db.commit()
            except Exception as exc: flash(f"Could not analyse this file: {exc}","danger")
    return render_template("resume.html",analysis=analysis)

@bp.route("/report/<int:simulation_id>.pdf")
@login_required
def report_pdf(simulation_id):
    from flask import make_response
    from io import BytesIO
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    sim=get_db().execute("SELECT * FROM simulations WHERE id=? AND user_id=?",(simulation_id,session["user_id"])).fetchone()
    if not sim: flash("Report not found.","danger"); return redirect(url_for("main.history"))
    result=json.loads(sim["result_json"]); buff=BytesIO(); c=canvas.Canvas(buff,pagesize=letter); y=750
    c.setTitle("Career Transition Report")
    lines=["CAREER PIVOT SIMULATOR","Career Transition Report",f"Current career: {result['current_career']}",f"Target career: {result['target_career']}",f"Skill match: {result['match_score']}%",f"Estimated target monthly salary: PKR {result['target_salary']:,}","","SKILLS TO DEVELOP"]+[f"- {g['skill']}: current {g['current']}/5, target {g['required']}/5" for g in result['gaps']]+["","ROADMAP"]+[f"- {r['title']}: {r['detail']}" for r in result['roadmap']]+["","Salary figures are illustrative estimates, not guarantees."]
    for line in lines:
        if y<55: c.showPage(); y=750
        c.drawString(55,y,line[:110]); y-=19
    c.save(); response=make_response(buff.getvalue()); response.headers['Content-Type']='application/pdf'; response.headers['Content-Disposition']=f'attachment; filename=career-transition-{simulation_id}.pdf'; return response

@bp.route("/settings",methods=["GET","POST"])
@login_required
def settings():
    if request.method=="POST":
        old=request.form.get("old_password",""); new=request.form.get("new_password","")
        user=current_user()
        if not check_password_hash(user["password_hash"],old): flash("Current password is incorrect.","danger")
        elif len(new)<8: flash("New password must be at least 8 characters.","warning")
        else: get_db().execute("UPDATE users SET password_hash=? WHERE id=?",(generate_password_hash(new),user["id"])); get_db().commit(); flash("Password updated.","success")
        return redirect(url_for("main.settings"))
    return render_template("settings.html")

@bp.route("/notifications")
@login_required
def notifications():
    rows=get_db().execute("SELECT * FROM notifications WHERE user_id=? ORDER BY created_at DESC",(session["user_id"],)).fetchall()
    return render_template("feature_page.html",title="Notifications & reminders",eyebrow="STAY ON TRACK",intro="Your in-app reminders and career planning updates.",results=[{"title":r["message"],"detail":r["created_at"]} for r in rows],back=url_for("main.dashboard"))

@bp.route("/admin")
@login_required
def admin():
    if current_user()["role"]!="admin":
        flash("Admin access is restricted. Assign the admin role in your local database to use this area.","warning"); return redirect(url_for("main.dashboard"))
    db=get_db(); stats={"users":db.execute("SELECT COUNT(*) n FROM users").fetchone()["n"],"simulations":db.execute("SELECT COUNT(*) n FROM simulations").fetchone()["n"],"careers":len(CAREERS)}
    users=db.execute("SELECT id,name,email,role,created_at FROM users ORDER BY created_at DESC LIMIT 30").fetchall()
    return render_template("admin.html",stats=stats,users=users)
