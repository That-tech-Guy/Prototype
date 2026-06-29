import streamlit as st
import json
import os
import glob
from dataclasses import dataclass, field, asdict
from datetime import datetime


# Page setup
st.set_page_config(
    page_title="CAPE CS Remediation Prototype"
)

st.markdown("# CAPE Computer Science Remediation - Prototype")


# -----------------------------
# Learner Profile Class
# -----------------------------
@dataclass
class LearnerProfile:
    student_name: str
    diagnostic_scores: dict = field(default_factory=dict)
    self_ratings: dict = field(default_factory=dict)


# -----------------------------
# Prototype Topics
# -----------------------------
#these topics are used for both diagnostic scores and self-rated understanding
topics = [
    "Flip flops",
    "Registers",
    "Binary arithmetic",
    "Counters",
    "C File handling",
    "Trace tables",
    "Algorithms",
    "Truth tables",
    "Logic gates",
    "Algorithms and pseudocode"
]

# -----------------------------
# Load Static Knowledge Graph
# -----------------------------

def load_knowledge_graph():
    file_path = os.path.join("data", "knowledge_graph.json")

    #create the data folder if it doesn't exist
    with open(file_path, "r") as file:
        knowledge_graph = json.load(file)

    return knowledge_graph

# Load the knowledge graph at the start of the app
knowledge_graph = load_knowledge_graph()


# -----------------------------
# Learner Profile Helper Functions
# -----------------------------

def load_learner_profile(file_path):
    with open(file_path, "r") as file:
        learner_data = json.load(file)

    return learner_data

def has_diagnostic_scores(learner_data):
    diagnostic_scores = learner_data.get("diagnostic_scores", {})
    return any(score is not None for score in diagnostic_scores.values())


def has_self_ratings(learner_data):
    self_ratings = learner_data.get("self_ratings", {})
    return any(rating is not None for rating in self_ratings.values())



# -----------------------------
# Session State Setup
# -----------------------------
#these session state variables are used to control the flow of the app and to store the current learner profile data
if "show_score_section" not in st.session_state:
    st.session_state.show_score_section =False

if "show_self_rating_section" not in st.session_state:
    st.session_state.show_self_rating_section =False

if "current_profile_file" not in st.session_state:
    st.session_state.current_profile_file= None

if "self_ratings_loaded" not in st.session_state:
    st.session_state.self_ratings_loaded =False

if "current_profile_data" not in st.session_state:
    st.session_state.current_profile_data = None

if "recommendations_visible" not in st.session_state:
    st.session_state.recommendations_visible = False




# -----------------------------
# Introduction / Instructions
# -----------------------------

st.header("Prototype Overview")

st.write(
    "This prototype collects learner information that will later be used by the "
    "recommendation engine"
)

st.write("**HOW TO USE THE PROTOTYPE:**")
st.write( "1. Enter or load learner diagnostic scores")
st.write( "2. Add self-rated understanding")
st.write( "3. The system checks topic weaknesses")
st.write( "4. The knowledge graph checks prerequisites")
st.write( "5. The engine ranks remediation recommendations")
st.write( "6. The teacher can review the output")


st.write(
    "If a topic has not been tested or rated yet, select Not applicable. "
    "This prevents the system from treating missing data as a score of zero"
)


# -----------------------------
# Developer Testing Options
# -----------------------------
with st.expander("Developer Testing Options", expanded=False):

    st.write(
        "Quickly load an existing learner profile file for testing "
    )

    profile_folder = "learner_profiles"
    os.makedirs(profile_folder, exist_ok=True)

    saved_profiles = glob.glob(os.path.join(profile_folder, "*.json"))
    # Sort the saved profiles by modification time, most recent first
    if len(saved_profiles) == 0:
        st.info("No saved learner profiles found yet")
    else:
        selected_profile = st.selectbox(
            "Choose an existing learner profile",
            saved_profiles
        )

        # Load the selected learner profile when the button is clicked
        if st.button("Load Selected Learner Profile"):

            learner_data = load_learner_profile(selected_profile)

            st.session_state.current_profile_file = selected_profile
            st.session_state.current_profile_data = learner_data
            st.session_state.self_ratings_loaded = has_self_ratings(learner_data)

            st.session_state.show_score_section = False
            st.session_state.show_self_rating_section = False
            st.session_state.recommendations_visible = False

            st.success("Learner profile loaded successfully.")
            st.rerun()



# -----------------------------
# Start Diagnostic Score Section
# -----------------------------

if st.button("Begin Diagnostic Score Entry"):
    st.session_state.show_score_section = True
    st.session_state.show_self_rating_section = False


# -----------------------------
# Diagnostic Quiz Performance
# -----------------------------
# here, the user can enter diagnostic quiz scores for each topic. If a topic has not been tested yet, 
# the user can select "Not applicable". The scores are saved to a learner profile file
if st.session_state.show_score_section:

    with st.expander("Diagnostic Quiz Performance", expanded=True):

        st.write(
            "Enter the student's diagnostic quiz score for each topic. "
            "If the topic has not been tested yet, select Not applicable."
        )

        student_name = st.text_input(
            "Student name",
            placeholder="Enter student name"
        )

        diagnostic_scores = {}

        # Loop through each topic and collect the diagnostic score or mark it as not applicable
        for topic in topics:
            st.subheader(topic)

            not_applicable = st.checkbox(
                f"Not applicable for {topic}",
                key=f"{topic}_score_na"
            )

            if not_applicable:
                diagnostic_scores[topic] = None
                st.info(f"{topic} has been marked as Not applicable.")
            else:
                score = st.number_input(
                    f"Diagnostic quiz score for {topic} (%)",
                    min_value=0,
                    max_value=100,
                    step=1,
                    key=f"{topic}_score"
                )

                diagnostic_scores[topic] = score


        #save Learner Profile Section
        learner_profile = LearnerProfile(
            student_name=student_name,
            diagnostic_scores=diagnostic_scores
        )

        st.subheader("Save Learner Profile")

        st.write("Save the diagnostic quiz scores to create a learner profile file.")

        #button to save the learner profile to a JSON file
        if st.button("Save Learner Profile"):

            if student_name.strip() == "":
                st.error("Please enter a student name before saving.")
            else:
                folder_name = "learner_profiles"
                os.makedirs(folder_name, exist_ok=True)
                # create a safe file name by replacing spaces with underscores and converting to lowercase
                safe_student_name = student_name.lower().replace(" ", "_")
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

                file_name = f"{safe_student_name}_learner_profile_{timestamp}.json"
                file_path = os.path.join(folder_name, file_name)
                # convert the dataclass to a dictionary for JSON serialization
                learner_data = asdict(learner_profile)

                with open(file_path, "w") as file:
                    json.dump(learner_data, file, indent=4)
                # Update session state with the new learner profile
                st.session_state.current_profile_file = file_path
                st.session_state.current_profile_data = learner_data
                st.session_state.self_ratings_loaded = False
                st.session_state.recommendations_visible = False
                st.session_state.show_score_section = False

                st.success("Learner profile saved successfully.")
                st.rerun()


# -----------------------------
# Loaded Profile Status
# -----------------------------

if st.session_state.current_profile_data is not None:
    # Display the loaded learner profile information
    learner_data = st.session_state.current_profile_data
    loaded_student_name = learner_data.get("student_name", "Unknown student")

    st.success("Learner profile currently loaded.")

    st.write(f"**Student:** {loaded_student_name}")

    st.write("Current learner profile file:")

    st.code(st.session_state.current_profile_file)
    # state whether diagnostic scores and self-rated understanding are loaded
    if has_diagnostic_scores(learner_data):
        st.success("Diagnostic scores are currently loaded.")

    if has_self_ratings(learner_data):
        st.success("Self-rated understanding is currently loaded.")
    else:
        st.warning("Self-rated understanding has not been added yet.")

    if not has_self_ratings(learner_data):
        if st.button("Add Self-Rated Understanding"):
            st.session_state.show_self_rating_section = True

    if has_diagnostic_scores(learner_data) and has_self_ratings(learner_data):
        if st.button("Show My Recommendations"):
            st.session_state.recommendations_visible = True


# -----------------------------
# Self-Rated Understanding Section
# -----------------------------
# self-rated understanding section allows the user to rate their confidence or understanding of each topi
# If a topic is not applicable, the user can select "Not applicable". The ratings are saved to the learner profile file
if st.session_state.show_self_rating_section:

    with st.expander("Self-Rated Understanding", expanded=True):

        st.write(
            "For each topic, rate the student's confidence or understanding from 1 to 5. "
            "If the topic is not applicable at this moment, select Not applicable."
        )

        st.write(
            "1 = Very weak understanding, 5 = Very confident understanding."
        )

        self_ratings = {}

        for topic in topics:
            st.subheader(topic)

            not_applicable = st.checkbox(
                f"Not applicable for {topic}",
                key=f"{topic}_rating_na"
            )

            if not_applicable:
                self_ratings[topic] = None
                st.info(f"{topic} has been marked as Not applicable.")
            else:
                rating = st.slider(
                    f"Self-rated understanding for {topic}",
                    min_value=1,
                    max_value=5,
                    value=3,
                    step=1,
                    key=f"{topic}_rating"
                )

                self_ratings[topic] = rating

# button to save the self-rated understanding to the learner profile file
        if st.button("Save Self-Rated Understanding"):

            if st.session_state.current_profile_file is None:
                st.error("No learner profile file is currently loaded.")
            else:
                with open(st.session_state.current_profile_file, "r") as file:
                    learner_data = json.load(file)

                learner_data["self_ratings"] = self_ratings

                with open(st.session_state.current_profile_file, "w") as file:
                    json.dump(learner_data, file, indent=4)

                st.session_state.current_profile_data = learner_data
                st.session_state.self_ratings_loaded = True
                st.session_state.recommendations_visible = False
                st.session_state.show_self_rating_section = False

                st.success("Self-rated understanding saved successfully.")
                st.rerun()


# -----------------------------
# Teacher Feedback Helper Functions
# -----------------------------
# the teacher feedback is stored in a separate JSON file
# The feedback is used to adjust the ranking of recommendations based on the teacher's input
TEACHER_FEEDBACK_FILE = os.path.join("data", "teacher_feedback.json")


def load_teacher_feedback():
    os.makedirs("data", exist_ok=True)

    if not os.path.exists(TEACHER_FEEDBACK_FILE):
        with open(TEACHER_FEEDBACK_FILE, "w") as file:
            json.dump([], file, indent=4)

    with open(TEACHER_FEEDBACK_FILE, "r") as file:
        feedback_records = json.load(file)

    return feedback_records


def save_teacher_feedback(feedback_record):
    feedback_records = load_teacher_feedback()
    feedback_records.append(feedback_record)

    with open(TEACHER_FEEDBACK_FILE, "w") as file:
        json.dump(feedback_records, file, indent=4)


# simple scoring system to adjust the ranking of recommendations based on teacher feedback
def calculate_teacher_feedback_adjustment(linked_topic, recommended_topic):
    feedback_records = load_teacher_feedback()
    adjustment = 0

    for record in feedback_records:

        same_linked_topic = record.get("linked_topic") == linked_topic
        same_recommended_topic = record.get("recommended_topic") == recommended_topic
        teacher_alternative = record.get("teacher_recommended_topic")

        if same_linked_topic and same_recommended_topic:

            decision = record.get("teacher_decision")

            if decision == "Agree with recommendation":
                adjustment += 3

            elif decision == "Useful but priority is too high":
                adjustment -= 5

            elif decision == "Useful but priority is too low":
                adjustment += 5

            elif decision == "Disagree with recommendation":
                adjustment -= 10

            elif decision == "Alternative topic needed":
                adjustment -= 8

        if same_linked_topic and teacher_alternative == recommended_topic:
            adjustment += 8

    # Keep the adjustment controlled so teacher feedback helps ranking
    # without completely replacing diagnostic evidence.
    adjustment = max(min(adjustment, 20), -20)

    return adjustment


# --------------------------
# Ranked Recommendation Engine
# ---------------------

def calculate_confidence_weakness(rating):
    if rating is None:
        return None

    return ((5 - rating)/4) *100

# weakness score is calculated based on diagnostic score and self-rated understanding
#if both are available, a weighted average is used. If only one is available, that is used to calculate the weakness score
# If neither is available, None is returned
def calculate_weakness_score(score, rating):
    if score is None and rating is None:
        return None

    if score is not None and rating is None:
        return round(100 - score, 2)

    if score is None and rating is not None:
        confidence_weakness = calculate_confidence_weakness(rating)
        return round(confidence_weakness, 2)

    score_weakness = 100 - score
    confidence_weakness = calculate_confidence_weakness(rating)

    weakness_score = (score_weakness * 0.7) + (confidence_weakness * 0.3)

    # Hidden weakness / possible overconfidence
    if score < 50 and rating >= 4:
        weakness_score += 15

    return round(weakness_score, 2)


def classify_learning_status(score, rating):
    if score is None and rating is None:
        return "Not enough data"

    if score is None:
        return "No diagnostic score available"

    if rating is None:
        return "No self-rating available"

    if score < 50 and rating <= 2:
        return "Clear weakness"

    if score < 50 and rating >= 4:
        return "Hidden weakness / possible overconfidence"

    if score >= 65 and rating <= 2:
        return "Low confidence despite reasonable performance"

    if score >= 70 and rating >= 4:
        return "Likely strength"

    return "Needs monitoring"


# here, the recommendations are generated based on the learner's diagnostic scores, self-rated understanding, 
# and the knowledge graph. The recommendations are ranked based on weakness scores and any teacher feedback adjustments
def get_recommendations(learner_data, knowledge_graph):
    diagnostic_scores = learner_data.get("diagnostic_scores", {})
    self_ratings = learner_data.get("self_ratings", {})
    topic_data = knowledge_graph.get("topics", {})

    recommendations = []

    for topic in diagnostic_scores:

        score = diagnostic_scores.get(topic)
        rating = self_ratings.get(topic)

        weakness_score = calculate_weakness_score(score, rating)

        if weakness_score is None:
            continue

        status = classify_learning_status(score, rating)

        topic_info = topic_data.get(topic, {})
        prerequisites = topic_info.get("prerequisites", [])
        remediation_activity = topic_info.get(
            "remediation_activity",
            "Revise this topic using notes, examples and practice questions."
        )

        weak_prerequisites = []

        for prerequisite in prerequisites:
            prerequisite_score = diagnostic_scores.get(prerequisite)
            prerequisite_rating = self_ratings.get(prerequisite)

            prerequisite_weakness = calculate_weakness_score(
                prerequisite_score,
                prerequisite_rating
            )

            if prerequisite_weakness is not None and prerequisite_weakness >= 45:
                weak_prerequisites.append({
                    "topic": prerequisite,
                    "weakness_score": prerequisite_weakness,
                    "score": prerequisite_score,
                    "rating": prerequisite_rating
                })

        # weakness score threshold for prerequisites is set at 45
        # If any weak prerequisites are found, the system recommends revising the prerequisite first before focusing fully on the current topic
        if len(weak_prerequisites) > 0:
            weak_prerequisites = sorted(
                weak_prerequisites,
                key=lambda item: item["weakness_score"],
                reverse=True
            )

            first_prerequisite = weak_prerequisites[0]["topic"]

            reason = (
                f"{topic} has a weakness score of {weakness_score}. "
                f"However, {first_prerequisite} is also a weak prerequisite. "
                f"The system recommends revising the prerequisite first before focusing fully on {topic}."
            )

            recommended_topic = first_prerequisite
            recommendation_type = "Prerequisite-first remediation"

        else:
            reason = (
                f"{topic} has a weakness score of {weakness_score}. "
                f"This is based on the diagnostic score and self-rated understanding."
            )

            recommended_topic = topic
            recommendation_type = "Direct topic remediation"

        recommended_topic_info = topic_data.get(recommended_topic, {})
        recommended_activity = recommended_topic_info.get(
            "remediation_activity",
            remediation_activity
        )

        teacher_feedback_adjustment = calculate_teacher_feedback_adjustment(
            topic,
            recommended_topic
        )
        # score is calculated based on weakness score and any teacher feedback adjustments
        final_rank_score = weakness_score + teacher_feedback_adjustment

        recommendations.append({
            "recommended_topic": recommended_topic,
            "linked_topic": topic,
            "weakness_score": weakness_score,
            "teacher_feedback_adjustment": teacher_feedback_adjustment,
            "final_rank_score": final_rank_score,
            "status": status,
            "recommendation_type": recommendation_type,
            "reason": reason,
            "activity": recommended_activity
        })

    recommendations = sorted(
        recommendations,
        key=lambda item: item["final_rank_score"],
        reverse=True
    )

    # Remove duplicate recommended topics while keeping highest ranked version
    unique_recommendations = []
    seen_topics = set()

    for recommendation in recommendations:
        if recommendation["recommended_topic"] not in seen_topics:
            unique_recommendations.append(recommendation)
            seen_topics.add(recommendation["recommended_topic"])

    return unique_recommendations





# -----------------------------
# Recommendation Output Section
# -----------------------------
if st.session_state.recommendations_visible:

    st.header("Ranked Remediation Recommendations")

    learner_data = st.session_state.current_profile_data

    recommendations = get_recommendations(
        learner_data,
        knowledge_graph
    )

    if len(recommendations) == 0:
        st.warning("No recommendations could be generated from the current learner profile.")

    else:
        st.write(
            "The recommendations below are ranked using diagnostic quiz scores, "
            "self-rated understanding, prerequisite relationships from the knowledge graph, "
            "and any previous teacher feedback."
        )




        # ----
        # Display Recommendations
        # ----
        #here, the top 5 recommendations are displayed in a container with a border
        for index, recommendation in enumerate(recommendations[:5], start=1):

            with st.container(border=True):

                st.subheader(f"{index}. {recommendation['recommended_topic']}")

                st.write(f"**Recommendation type:** {recommendation['recommendation_type']}")
                st.write(f"**Linked topic weakness:** {recommendation['linked_topic']}")
                st.write(f"**Learning status:** {recommendation['status']}")

                st.write(f"**Original weakness score:** {recommendation['weakness_score']}")
                st.write(f"**Teacher feedback adjustment:** {recommendation['teacher_feedback_adjustment']}")
                st.write(f"**Final rank score:** {recommendation['final_rank_score']}")

                st.write(f"**Reason:** {recommendation['reason']}")
                st.write(f"**Suggested activity:** {recommendation['activity']}")



        # -----------------------------
        # Teacher Review Section
        # -----------------------------
        st.header("Teacher Review")

        st.write(
            "Review each recommendation and provide feedback here "
        )
        #here the teacher can review each recommendation and provide feedback
        # The feedback is saved to a separate JSON file and is used to adjust the ranking of recommendations in future runs
        for index, recommendation in enumerate(recommendations[:5], start=1):

            with st.expander(
                f"Review recommendation {index}: {recommendation['recommended_topic']}",
                expanded=False
            ):

                st.write(f"**Recommended topic:** {recommendation['recommended_topic']}")
                st.write(f"**Linked topic weakness:** {recommendation['linked_topic']}")
                st.write(f"**Recommendation type:** {recommendation['recommendation_type']}")
                st.write(f"**Reason:** {recommendation['reason']}")

                teacher_decision = st.selectbox(
                    "Teacher decision",
                    [
                        "Agree with recommendation",
                        "Useful but priority is too high",
                        "Useful but priority is too low",
                        "Disagree with recommendation",
                        "Alternative topic needed"
                    ],
                    key=f"teacher_decision_{index}_{recommendation['recommended_topic']}"
                )
                # if the teacher selects "Alternative topic needed", a selectbox is displayed to allow the teacher to select a better recommended topic from the list of topics
                teacher_recommended_topic = None

                if teacher_decision == "Alternative topic needed":
                    teacher_recommended_topic = st.selectbox(
                        "Select the better recommended topic",
                        topics,
                        key=f"teacher_alternative_{index}_{recommendation['recommended_topic']}"
                    )

                teacher_comment = st.text_area(
                    "Teacher comment",
                    placeholder="Explain why this recommendation is suitable or unsuitable.",
                    key=f"teacher_comment_{index}_{recommendation['recommended_topic']}"
                )

                if st.button(
                    f"Save teacher review for recommendation {index}",
                    key=f"save_teacher_review_{index}_{recommendation['recommended_topic']}"
                ):

                    student_name = learner_data.get("student_name", "Unknown student")
                    # Save the teacher feedback to a separate JSON file
                    feedback_record = {
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "student_name": student_name,
                        "profile_file": st.session_state.current_profile_file,

                        "linked_topic": recommendation["linked_topic"],
                        "recommended_topic": recommendation["recommended_topic"],
                        "weakness_score": recommendation["weakness_score"],
                        "teacher_feedback_adjustment": recommendation["teacher_feedback_adjustment"],
                        "final_rank_score": recommendation["final_rank_score"],

                        "teacher_decision": teacher_decision,
                        "teacher_recommended_topic": teacher_recommended_topic,
                        "teacher_comment": teacher_comment
                    }

                    save_teacher_feedback(feedback_record)

                    st.success("Teacher review saved successfully.")
                    st.info(
                        "Run the recommendations again to see how the saved teacher feedback "
                        "affects future ranking."
                    )