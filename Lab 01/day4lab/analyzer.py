from day4lab.llm import ask_json, ask_text
from day4lab.prompts import (
    RESUME_PROFILE_PROMPT,
    JD_PROFILE_PROMPT,
    KEYWORD_MATCH_PROMPT,
    BULLET_QUALITY_PROMPT,
    JARGON_AUDIT_PROMPT,
    STRUCTURE_AUDIT_PROMPT,
    DEGREE_ALIGNMENT_PROMPT,
    OVERALL_SUMMARY_PROMPT,
)


def extract_resume_profile(resume_text: str) -> dict:
    return ask_json(RESUME_PROFILE_PROMPT, resume_text, max_tokens=2000)


def extract_jd_profile(jd_text: str) -> dict:
    return ask_json(JD_PROFILE_PROMPT, jd_text, max_tokens=1000)


def analyse_keyword_match(resume_profile: dict, jd_profile: dict) -> dict:
    user_message = f"resume_profile:\n{resume_profile}\n\njd_profile:\n{jd_profile}"
    return ask_json(KEYWORD_MATCH_PROMPT, user_message, max_tokens=2000)


def analyse_bullets(resume_profile: dict) -> dict:
    return ask_json(BULLET_QUALITY_PROMPT, str(resume_profile), max_tokens=2000)


def analyse_jargon(resume_profile: dict, degree_program: str, jd_profile: dict) -> dict:
    user_message = (
        f"resume_profile:\n{resume_profile}\n\n"
        f"degree_program:\n{degree_program}\n\n"
        f"jd_profile:\n{jd_profile}"
    )
    return ask_json(JARGON_AUDIT_PROMPT, user_message, max_tokens=1000)


def analyse_structure(resume_profile: dict) -> dict:
    return ask_json(STRUCTURE_AUDIT_PROMPT, str(resume_profile), max_tokens=1000)


def analyse_degree_alignment(jd_profile: dict, degree_program: str) -> dict:
    user_message = (
        f"jd_profile:\n{jd_profile}\n\n"
        f"degree_program:\n{degree_program}"
    )
    return ask_json(DEGREE_ALIGNMENT_PROMPT, user_message, max_tokens=1000)


def summarise_overall(report: dict) -> str:
    user_message = (
        f"resume_profile:\n{report['resume_profile']}\n\n"
        f"jd_profile:\n{report['jd_profile']}\n\n"
        f"degree_program:\n{report['meta']['degree']}"
    )
    return ask_text(OVERALL_SUMMARY_PROMPT, user_message, max_tokens=400)


def compute_overall_score(report: dict) -> int:
    keyword_score   = float(report['keyword_match']['keyword_match_score'])
    bullet_score    = float(report['bullets']['bullet_quality_avg'])
    structure_score = float(report['structure']['structure_score'])
    jargon_score    = float(report['jargon']['jargon_score'])
    degree_score    = float(report['degree_alignment']['degree_alignment_score'])

    total = (
        keyword_score   * 0.40 +
        bullet_score    * 0.25 +
        structure_score * 0.15 +
        jargon_score    * 0.10 +
        degree_score    * 0.10
    )

    print(f"[score debug]")
    print(f"  keyword_score   : {keyword_score:.2f}  × 0.40 = {keyword_score * 0.40:.2f}")
    print(f"  bullet_score    : {bullet_score:.2f}  × 0.25 = {bullet_score * 0.25:.2f}")
    print(f"  structure_score : {structure_score:.2f}  × 0.15 = {structure_score * 0.15:.2f}")
    print(f"  jargon_score    : {jargon_score:.2f}  × 0.10 = {jargon_score * 0.10:.2f}")
    print(f"  degree_score    : {degree_score:.2f}  × 0.10 = {degree_score * 0.10:.2f}")
    print(f"  total (raw)     : {total:.4f}")
    print(f"  overall_score   : {int(round(total))}")

    return int(round(total))