#!/usr/bin/env python3
# -- coding: utf-8 --
"""
INTERNSHIP MATCHMAKING AGENT (Elaborated, Single-File Version)
Run: python internship_match.py
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple
from urllib.parse import urlparse
import csv
import sys

# === Student Details (as requested) ===
STUDENT_NAME = "MONESH RAJ J"
STUDENT_REG_NO = "2117240030086"

# === Utility functions ===
def normalize_token(token: str) -> str:
    return " ".join(token.lower().strip().split())

def tokenize_csv_line(line: str) -> List[str]:
    if not line.strip():
        return []
    return [normalize_token(t) for t in line.split(",") if normalize_token(t)]

def safe_url(url: str) -> str:
    u = url.strip()
    return u if (u and urlparse(u).scheme in {"http", "https"}) else ""

# === Data models ===
@dataclass
class StudentProfile:
    name: str
    reg_no: str
    skills: List[str] = field(default_factory=list)
    domain: str = ""
    interests: List[str] = field(default_factory=list)

@dataclass
class Internship:
    title: str
    company: str
    skills_required: List[str]
    domain: str
    location: str
    apply_url: str = ""

# === Sample internship catalog (extend freely) ===
CATALOG: List[Internship] = [
    Internship(
        title="Data Analyst Intern",
        company="ABC Tech",
        skills_required=["python", "sql", "excel"],
        domain="data",
        location="Remote",
        apply_url="https://example.com/abc-data-analyst",
    ),
    Internship(
        title="Web Developer Intern",
        company="Webify Labs",
        skills_required=["html", "css", "javascript"],
        domain="web",
        location="Chennai",
        apply_url="https://example.com/webify-web-dev",
    ),
    Internship(
        title="AI/ML Intern",
        company="AI Labs",
        skills_required=["python", "machine learning", "deep learning"],
        domain="ai",
        location="Bengaluru",
        apply_url="https://example.com/ai-labs-ml",
    ),
    Internship(
        title="Cyber Security Intern",
        company="SecureNet",
        skills_required=["networking", "linux", "cryptography"],
        domain="security",
        location="Remote",
        apply_url="https://example.com/securenet-cyber",
    ),
    Internship(
        title="Backend Developer Intern",
        company="CloudCore",
        skills_required=["python", "django", "rest api", "sql"],
        domain="backend",
        location="Hyderabad",
        apply_url="https://example.com/cloudcore-backend",
    ),
    Internship(
        title="Mobile App Developer Intern",
        company="AppForge",
        skills_required=["flutter", "dart", "git"],
        domain="mobile",
        location="Chennai",
        apply_url="https://example.com/appforge-flutter",
    ),
    Internship(
        title="Data Engineering Intern",
        company="DataWorks",
        skills_required=["python", "sql", "pyspark", "etl"],
        domain="data",
        location="Pune",
        apply_url="https://example.com/dataworks-de",
    ),
]

# === Matching / Scoring ===
@dataclass
class MatchResult:
    internship: Internship
    score: float
    details: Dict[str, float]
    matched_skills: List[str]
    missing_skills: List[str]

def jaccard(a: List[str], b: List[str]) -> float:
    sa, sb = set(map(normalize_token, a)), set(map(normalize_token, b))
    if not sa and not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)

def compute_score(profile: StudentProfile, intern: Internship) -> MatchResult:
    req = [normalize_token(s) for s in intern.skills_required]
    have = [normalize_token(s) for s in profile.skills]

    matched = sorted(list(set(req) & set(have)))
    missing = [s for s in req if s not in matched]

    # Components
    # 1) Skill coverage (0..1): matched / required
    skill_coverage = (len(matched) / len(req)) if req else 0.0

    # 2) Jaccard richness (0..1): considers extra skills as bonus overlap potential
    richness = jaccard(profile.skills, intern.skills_required)

    # 3) Domain bonus (0 or 1)
    domain_bonus = 1.0 if normalize_token(profile.domain) == normalize_token(intern.domain) else 0.0

    # 4) Interest hint bonus (0..1): if any interest keyword appears in title or company
    title_company = f"{intern.title} {intern.company}".lower()
    interest_hits = sum(1 for kw in profile.interests if kw in title_company)
    interest_bonus = min(1.0, interest_hits / max(1, len(profile.interests))) if profile.interests else 0.0

    # Weighted aggregate score (0..100)
    # Emphasis on skill coverage, with meaningful boosts from domain and interests.
    # Adjust weights to taste.
    WEIGHTS = {
        "skill_coverage": 0.60,
        "richness": 0.10,
        "domain": 0.20,
        "interest": 0.10,
    }
    score_0_1 = (
        WEIGHTS["skill_coverage"] * skill_coverage
        + WEIGHTS["richness"] * richness
        + WEIGHTS["domain"] * domain_bonus
        + WEIGHTS["interest"] * interest_bonus
    )
    score = round(score_0_1 * 100.0, 2)

    return MatchResult(
        internship=intern,
        score=score,
        details={
            "skill_coverage": round(skill_coverage, 3),
            "richness": round(richness, 3),
            "domain_bonus": domain_bonus,
            "interest_bonus": round(interest_bonus, 3),
        },
        matched_skills=matched,
        missing_skills=missing,
    )

# === Presentation ===
def print_header():
    print("\n" + "=" * 80)
    print("🤖 INTERNSHIP MATCHMAKING AGENT".center(80))
    print("=" * 80)
    print(f"Name   : {STUDENT_NAME}")
    print(f"Reg No : {STUDENT_REG_NO}")
    print("-" * 80)

def print_profile(profile: StudentProfile):
    print("Your Profile")
    print("-" * 80)
    print(f"Domain    : {profile.domain or '-'}")
    print(f"Skills    : {', '.join(profile.skills) if profile.skills else '-'}")
    print(f"Interests : {', '.join(profile.interests) if profile.interests else '-'}")
    print("-" * 80)

def format_row(cols: List[str], widths: List[int]) -> str:
    padded = []
    for c, w in zip(cols, widths):
        c = c.replace("\n", " ")
        if len(c) > w:
            c = c[: max(0, w - 1)] + "…"
        padded.append(c.ljust(w))
    return " | ".join(padded)

def print_table(results: List[MatchResult], limit: int = 10):
    if not results:
        print("No matching internships found.")
        return

    headers = ["Rank", "Role", "Company", "Location", "Domain", "Score", "Matched", "Missing"]
    # Heuristic column widths
    widths = [4, 22, 16, 10, 9, 6, 18, 18]

    print("\nTop Matches")
    print("-" * 80)
    print(format_row(headers, widths))
    print("-" * 80)
    for i, r in enumerate(results[:limit], start=1):
        cols = [
            str(i),
            r.internship.title,
            r.internship.company,
            r.internship.location,
            r.internship.domain,
            f"{r.score:.0f}",
            ", ".join(r.matched_skills) if r.matched_skills else "-",
            ", ".join(r.missing_skills) if r.missing_skills else "-",
        ]
        print(format_row(cols, widths))
    print("-" * 80)

    # Show how the score was composed for the #1 match
    best = results[0]
    print("\nScore Breakdown (Best Match):")
    print(f"• Skill coverage : {best.details['skill_coverage']:.3f}")
    print(f"• Richness       : {best.details['richness']:.3f}")
    print(f"• Domain bonus   : {best.details['domain_bonus']:.3f}")
    print(f"• Interest bonus : {best.details['interest_bonus']:.3f}")
    if best.internship.apply_url:
        print(f"\nApply Link (Best Match): {best.internship.apply_url}")

def export_csv(results: List[MatchResult], file_path: str = "internship_matches.csv"):
    if not results:
        return None
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "rank", "title", "company", "location", "domain", "score",
            "matched_skills", "missing_skills", "apply_url"
        ])
        for i, r in enumerate(results, start=1):
            writer.writerow([
                i,
                r.internship.title,
                r.internship.company,
                r.internship.location,
                r.internship.domain,
                f"{r.score:.2f}",
                ";".join(r.matched_skills),
                ";".join(r.missing_skills),
                r.internship.apply_url,
            ])
    return file_path

# === CLI ===
def collect_profile() -> StudentProfile:
    print_header()
    print("Enter your details (press ENTER to skip an item).")
    domain = input("Preferred domain (e.g., data / ai / web / backend / mobile / security): ").strip()
    skills = tokenize_csv_line(input("Skills (comma separated): "))
    interests = tokenize_csv_line(input("Interests/Keywords (comma separated, e.g., 'finance, healthcare, startup'): "))

    return StudentProfile(
        name=STUDENT_NAME,
        reg_no=STUDENT_REG_NO,
        skills=skills,
        domain=normalize_token(domain),
        interests=interests,
    )

def add_custom_internships(catalog: List[Internship]) -> None:
    print("\nDo you want to add a custom internship? (y/N)")
    ans = input("> ").strip().lower()
    while ans == "y":
        title = input("Title: ").strip() or "Intern"
        company = input("Company: ").strip() or "Company"
        domain = normalize_token(input("Domain: ").strip() or "")
        location = input("Location: ").strip() or "Remote"
        skills_required = tokenize_csv_line(input("Required skills (comma separated): "))
        apply_url = safe_url(input("Apply URL (optional, http/https): "))
        catalog.append(
            Internship(
                title=title,
                company=company,
                skills_required=skills_required,
                domain=domain,
                location=location,
                apply_url=apply_url,
            )
        )
        print("Add another? (y/N)")
        ans = input("> ").strip().lower()

def main():
    try:
        profile = collect_profile()
        print_profile(profile)

        # Allow user to extend catalog
        add_custom_internships(CATALOG)

        # Scoring
        results = [compute_score(profile, it) for it in CATALOG if it.skills_required]
        # Filter out zero-score results
        results = [r for r in results if r.score > 0]
        # Sort by score desc, then by title
        results.sort(key=lambda r: (-r.score, r.internship.title.lower()))

        print_table(results, limit=10)

        # Export option
        if results:
            print("\nExport results to CSV? (Y/n)")
            ans = input("> ").strip().lower()
            if ans in {"", "y", "yes"}:
                path = export_csv(results)
                if path:
                    print(f"Saved: {path}")

        print("\n✅ Matching complete. Good luck!")
    except KeyboardInterrupt:
        print("\nAborted by user.")
        sys.exit(1)

if __name__ == "__main__":
    main()
