"""
recommendations.py
Recommendation Engine module.
Given a list of missing skills, suggests learning resources, certifications,
and portfolio project ideas to help close the gap.
"""

from typing import Dict, List

# skill -> {courses: [...], certifications: [...], projects: [...]}
RECOMMENDATION_DB: Dict[str, Dict[str, List[str]]] = {
    "python": {
        "courses": ["Python for Everybody (Coursera)", "Automate the Boring Stuff with Python"],
        "certifications": ["PCEP - Certified Entry-Level Python Programmer"],
        "projects": ["Build a CLI expense tracker", "Automate a data-cleaning workflow"],
    },
    "sql": {
        "courses": ["SQL for Data Science (Coursera)", "Mode Analytics SQL Tutorial"],
        "certifications": ["Microsoft DA-100 / PL-300"],
        "projects": ["Design and query a normalized e-commerce database"],
    },
    "machine learning": {
        "courses": ["Machine Learning Specialization (Andrew Ng, Coursera)"],
        "certifications": ["Google Machine Learning Crash Course Certificate"],
        "projects": ["Build a churn-prediction classifier", "Kaggle Titanic competition"],
    },
    "deep learning": {
        "courses": ["Deep Learning Specialization (Coursera)"],
        "certifications": ["TensorFlow Developer Certificate"],
        "projects": ["Image classifier with a CNN", "Text generator with an RNN/Transformer"],
    },
    "nlp": {
        "courses": ["NLP Specialization (Coursera)", "Hugging Face NLP Course"],
        "certifications": ["Hugging Face Course Completion Certificate"],
        "projects": ["Build a sentiment analyzer", "Fine-tune a transformer for text classification"],
    },
    "natural language processing": {
        "courses": ["NLP Specialization (Coursera)", "Hugging Face NLP Course"],
        "certifications": ["Hugging Face Course Completion Certificate"],
        "projects": ["Build a sentiment analyzer", "Fine-tune a transformer for text classification"],
    },
    "sentence transformers": {
        "courses": ["Hugging Face NLP Course - Sentence Embeddings"],
        "certifications": [],
        "projects": ["Build a semantic search engine", "This resume-matching project itself"],
    },
    "scikit-learn": {
        "courses": ["Applied Machine Learning in Python (Coursera)"],
        "certifications": [],
        "projects": ["Build an end-to-end classification pipeline with GridSearchCV"],
    },
    "tensorflow": {
        "courses": ["TensorFlow Developer Professional Certificate"],
        "certifications": ["TensorFlow Developer Certificate"],
        "projects": ["Deploy a TensorFlow model with a Flask/Streamlit front end"],
    },
    "pytorch": {
        "courses": ["PyTorch for Deep Learning (Udacity)"],
        "certifications": [],
        "projects": ["Build and train a custom CNN in PyTorch"],
    },
    "streamlit": {
        "courses": ["Streamlit official 30 Days of Streamlit"],
        "certifications": [],
        "projects": ["Turn any ML notebook into a Streamlit app"],
    },
    "flask": {
        "courses": ["Flask by Corey Schafer (YouTube series)"],
        "certifications": [],
        "projects": ["Wrap a trained model in a REST API with Flask"],
    },
    "docker": {
        "courses": ["Docker for Beginners (Docker Curriculum)"],
        "certifications": ["Docker Certified Associate"],
        "projects": ["Containerize this resume analyzer app"],
    },
    "aws": {
        "courses": ["AWS Cloud Practitioner Essentials"],
        "certifications": ["AWS Certified Cloud Practitioner"],
        "projects": ["Deploy a model endpoint on AWS SageMaker"],
    },
    "power bi": {
        "courses": ["Microsoft Power BI Data Analyst"],
        "certifications": ["PL-300: Power BI Data Analyst Associate"],
        "projects": ["Build an interactive sales dashboard"],
    },
    "tableau": {
        "courses": ["Tableau 2023 A-Z (Udemy)"],
        "certifications": ["Tableau Desktop Specialist"],
        "projects": ["Build a public COVID/economic-trends dashboard"],
    },
    "data structures": {
        "courses": ["Data Structures & Algorithms Specialization (Coursera)"],
        "certifications": [],
        "projects": ["Implement common DS/algorithms from scratch in Python"],
    },
    "git": {
        "courses": ["Git & GitHub Crash Course"],
        "certifications": [],
        "projects": ["Contribute to an open-source repository"],
    },
}

_GENERIC_RECOMMENDATION = {
    "courses": ["Search this skill on Coursera / Udemy for a top-rated intro course"],
    "certifications": ["Check if an official vendor certification exists for this skill"],
    "projects": ["Build a small portfolio project that specifically applies this skill"],
}


def get_recommendations(missing_skills: List[str]) -> Dict[str, Dict[str, List[str]]]:
    """
    Given a list of missing skills, return a dict:
    { skill: {"courses": [...], "certifications": [...], "projects": [...]} }
    Skills not found in the database get a generic recommendation.
    """
    results = {}
    for skill in missing_skills:
        key = skill.lower().strip()
        results[skill] = RECOMMENDATION_DB.get(key, _GENERIC_RECOMMENDATION)
    return results
