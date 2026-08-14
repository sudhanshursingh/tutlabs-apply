import json
import os

def generate_golden_dataset():
    jobs = []

    titles = [
        "Senior Java Developer", "Java Backend Engineer", "Software Development Engineer in Test (SDET)",
        "Automation Test Engineer", "Full Stack Developer (Java + React)", "Solutions Engineer - Banking",
        "Python Software Engineer", "Backend Microservices Developer", "QA Engineer", "Software Engineer - Payments"
    ]

    # Matching locations aligned with candidate preferences (Mumbai, Pune, Bangalore, Remote)
    matching_locations = ["Mumbai", "Pune", "Bangalore", "Remote"]

    count = 1
    # 1. 50 Legitimate Matching JDs (Within candidate location, exp, and salary parameters)
    for i in range(50):
        title = titles[i % len(titles)]
        company_name = f"EnterpriseTech {i+1} Inc"
        loc = matching_locations[i % len(matching_locations)]
        jobs.append({
            "id": f"golden_job_{count:03d}",
            "source": "direct_ats" if i % 2 == 0 else "permitted_feed",
            "source_job_id": f"ats_{count:04d}",
            "source_url": f"https://careers.techcompany{i+1}.com/jobs/{count}",
            "title": title,
            "company_name": company_name,
            "company_domain": f"techcompany{i+1}.com",
            "location": loc,
            "remote_type": "remote" if loc == "Remote" else ("hybrid" if i % 2 == 0 else "onsite"),
            "experience_min": 2,
            "experience_max": 4,
            "salary_min": 1200000 + (i % 4) * 100000,
            "salary_max": 1600000 + (i % 4) * 100000,
            "description": f"We are seeking a {title} at {company_name} to build scalable microservices handling high throughput financial systems.",
            "required_skills": ["Java", "Spring Boot", "SQL", "REST API"],
            "employment_type": "full_time",
            "expected_category": "LEGITIMATE"
        })
        count += 1

    # 2. 10 Hard Rejection JDs (Location mismatch, 8 YOE requirement, low salary ceiling)
    for i in range(10):
        jobs.append({
            "id": f"golden_job_{count:03d}",
            "source": "direct_ats",
            "source_job_id": f"hard_fail_{count:04d}",
            "source_url": f"https://careers.hardfail{i+1}.com/job/{count}",
            "title": "Lead Principal Architect (10+ YOE)",
            "company_name": f"Hard Fail Corp {i+1}",
            "company_domain": f"hardfail{i+1}.com",
            "location": "Chennai",
            "remote_type": "onsite",
            "experience_min": 10,
            "experience_max": 15,
            "salary_min": 500000,
            "salary_max": 800000,
            "description": "Requires 10+ years experience leading enterprise systems onsite in Chennai.",
            "required_skills": ["Java", "Architecture"],
            "employment_type": "full_time",
            "expected_category": "HARD_REJECT"
        })
        count += 1

    # 3. 20 Duplicate Pairs
    for i in range(20):
        original = jobs[i]
        jobs.append({
            "id": f"golden_job_{count:03d}",
            "source": "naukri",
            "source_job_id": f"nk_{count:04d}",
            "source_url": f"https://naukri.example.com/job/{count}",
            "title": original["title"],
            "company_name": f"EnterpriseTech {i+1} Private Limited",
            "company_domain": original["company_domain"],
            "location": original["location"],
            "remote_type": original["remote_type"],
            "experience_min": original["experience_min"],
            "experience_max": original["experience_max"],
            "salary_min": original["salary_min"],
            "salary_max": original["salary_max"],
            "description": original["description"],
            "required_skills": original["required_skills"],
            "employment_type": "full_time",
            "expected_category": "DUPLICATE",
            "expected_duplicate_of": original["id"]
        })
        count += 1

    # 4. 10 Expired JDs
    for i in range(10):
        jobs.append({
            "id": f"golden_job_{count:03d}",
            "source": "direct_ats",
            "source_job_id": f"ats_exp_{count:04d}",
            "source_url": f"https://careers.legacy.com/closed/{count}",
            "title": "Legacy Java Developer (Closed)",
            "company_name": f"Old Legacy Company {i+1}",
            "location": "Mumbai",
            "remote_type": "onsite",
            "experience_min": 5,
            "experience_max": 8,
            "salary_min": 1000000,
            "salary_max": 1400000,
            "description": "This application listing has expired and is no longer accepting submissions.",
            "required_skills": ["Java 6", "Struts"],
            "employment_type": "full_time",
            "expected_category": "EXPIRED"
        })
        count += 1

    # 5. 10 Scam / Suspicious JDs
    for i in range(10):
        jobs.append({
            "id": f"golden_job_{count:03d}",
            "source": "unknown_feed",
            "source_job_id": f"scam_{count:04d}",
            "source_url": f"http://suspicious-domain-{count}.xyz/job",
            "title": f"Earn ₹{50+i*5},000/day Data Entry - Guaranteed Placement",
            "company_name": f"Fake Employer Org {i+1}",
            "location": "Remote",
            "remote_type": "remote",
            "experience_min": 0,
            "experience_max": 0,
            "salary_min": 5000000,
            "salary_max": 10000000,
            "description": "Pay registration fee of ₹1,000 to unlock immediate job offer with no interview required. Send bank account details.",
            "required_skills": ["Typing"],
            "employment_type": "contract",
            "expected_category": "SCAM"
        })
        count += 1

    target_path = "data/fixtures/jobs/100_golden_jds.json"
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    with open(target_path, "w") as f:
        json.dump(jobs, f, indent=2)

    print(f"Successfully regenerated 100 Golden Dataset JDs in {target_path}!")

if __name__ == "__main__":
    generate_golden_dataset()
