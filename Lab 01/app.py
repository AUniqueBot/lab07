import streamlit as st
import tempfile
import os
import json
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from pprint import pprint

from day4lab.parse import read_resume_pdf
from day4lab.analyzer import (
    extract_resume_profile,
    extract_jd_profile,
    analyse_keyword_match,
    analyse_bullets,
    analyse_jargon,
    analyse_structure,
    analyse_degree_alignment,
    summarise_overall,
    compute_overall_score,
)
from day4lab.report import render_markdown

# ----------------------------------------------------
# alias constant 
job_desc = 'job_desc'
resume_text = 'resume_text'
degree = 'degree'
final_report = 'report'
# ----------------------------------------------------

if 'store' not in st.session_state:
    st.session_state['store'] = {
        job_desc: None,
        resume_text: None,
        degree: None
    }
store = st.session_state['store']


load_dotenv()

# don't have stuff rely on previous labs.
st.title("Resume Analyzer")

with st.container():
    st.header('Provide your data here.')
    resume_file = st.file_uploader(label='Resume (*.pdf)', accept_multiple_files=False, type=['.pdf'])
    # loading
    if resume_file:
        pprint(resume_file)

        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
            tmp.write(resume_file.read())
            tmp_path = tmp.name

        try:
            text = read_resume_pdf(tmp_path)
            pprint(text)
            store[resume_text] = text
        finally:
            os.unlink(tmp_path)

    store[job_desc] = st.text_area('Job Description')
    store[degree] = st.selectbox('Course', ['RTIS', 'IMGD', 'UXGD', 'BFA'])  


st.divider()

with st.container():
    st.header("Raw Text Dump")
    if resume_text in store and job_desc in store: 
        # dropdown would be good.
        with st.expander('Resume Text'):
            st.text(store[resume_text])
        with st.expander('Job Description Text'):
            st.text(store[job_desc])

    #have the ai do stuff to it.



def analyse_resume(resume_text: str, jd_text: str, degree: str) -> int:

    print("[1/6] Extracting résumé profile (LLM)...")
    resume_profile = extract_resume_profile(resume_text)
    print("[2/6] Extracting JD profile (LLM)...")
    jd_profile = extract_jd_profile(jd_text)

    print("[3/6] Keyword match (LLM)...")
    keyword_match = analyse_keyword_match(resume_profile, jd_profile)

    print("[4/6] Bullet audit (LLM)...")
    bullets = analyse_bullets(resume_profile)



    print("[5/6] Jargon, structure, degree alignment (LLM x3)...")
    jargon    = analyse_jargon(resume_profile, degree, jd_profile)
    structure = analyse_structure(resume_text)
    degree_alignment = analyse_degree_alignment(jd_profile, degree)


    report = {
        "meta": {
            # "resume_path": resume_path,
            # "job_path": job_path,
            # "model": model,
            "degree": degree,
            "generated_at": datetime.now().isoformat(timespec="seconds"),
        },
        "resume_profile":  resume_profile,
        "jd_profile":      jd_profile,
        "keyword_match":   keyword_match,
        "bullets":         bullets,
        "jargon":          jargon,
        "structure":       structure,
        "degree_alignment": degree_alignment,
    }
    report["overall_score"]       = compute_overall_score(report)
    report["passes_ats_threshold"] = report["overall_score"] >= 60

    try:
        print("[6/6] Final summary (LLM)...")
        report["summary"] = summarise_overall(report)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)


    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    Path("outputs").mkdir(exist_ok=True)
    json_path = f"outputs/match_report_{ts}.json"
    md_path   = f"outputs/match_report_{ts}.md"

    Path(json_path).write_text(json.dumps(report, indent=2), encoding="utf-8")
    render_markdown(report, out_path=md_path)

    verdict = "PASS" if report["passes_ats_threshold"] else "FAIL"
    print()
    print(
        f"Score: {report['overall_score']}/100  "
        f"({verdict} 60% ATS threshold)"
    )
    print(f"JSON:  {json_path}")
    print(f"MD:    {md_path}")
    print()
    print(report["summary"])
    pprint(report)
    store[final_report] = report

    return report['overall_score']




 
if st.button("Analyse Resume") and resume_text in store and job_desc in store and degree in store:
    score = analyse_resume(
        resume_text=store[resume_text], 
        jd_text=store[job_desc],
        degree=store[degree]
        )
    
    st.success(f"Resume Rating: {score}")






