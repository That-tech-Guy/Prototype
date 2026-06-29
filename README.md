# CAPE Computer Science Unit 1 Remediation Recommender

This is a Streamlit feature prototype for a CM3070 final project.

## Purpose

The prototype demonstrates a diagnostic recommendation feature for CAPE Computer Science Unit 1 students.  
A student profile is created using:

- diagnostic quiz scores,
- self-rated understanding,
- a syllabus-based topic map,
- prerequisite relationships between topics.

The system then recommends what the student should revise next and explains why.

## How to run

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
streamlit run app.py
```

## Main feature demonstrated

The prototype recommends remediation actions by combining:

1. quiz performance,
2. confidence/self-rating,
3. prerequisite topic relationships.

For example, if a student scores poorly in file handling, the system checks whether prerequisite topics such as arrays, loops and functions are also weak. If they are, the system recommends revising the prerequisite first.

## Prototype limitations

This is a preliminary prototype. It uses synthetic test profiles rather than real CAPE student data.  
Future improvements could include:

- more CAPE Unit 1 topics,
- real diagnostic quizzes,
- student login/profile storage,
- teacher review of recommendations,
- evaluation using follow-up quiz improvement.
