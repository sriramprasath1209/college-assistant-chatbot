"""Comprehensive automated tests for the CampusQuery rule-based chatbot engine."""

import pytest

from chatbot.knowledge_loader import KnowledgeLoader
from chatbot.processor import TextProcessor
from chatbot.response_handler import FALLBACK_RESPONSE, ResponseHandler
from config import DATA_DIR


@pytest.fixture(scope="module")
def handler() -> ResponseHandler:
    return ResponseHandler(data_dir=DATA_DIR)


def test_knowledge_base_completeness(handler: ResponseHandler) -> None:
    """Verify all 15 domain categories and at least 75 intents load cleanly."""
    kb = handler.kb
    assert len(kb.domain_categories) == 15
    domain_intents = [i for i in kb.intents if not i.is_conversational]
    assert len(domain_intents) >= 75
    assert kb.total_patterns >= 300
    for intent in kb.intents:
        assert intent.keywords
        assert intent.patterns
        assert intent.response


@pytest.mark.parametrize(
    "query,expected_intent",
    [
        # 1. General
        ("Tell me about Aurelia Institute of Technology.", "college_overview"),
        ("Where is your college located?", "college_location"),
        ("When was the college established?", "college_establishment"),
        ("What is the college vision?", "college_vision"),
        ("What is the college mission?", "college_mission"),
        # 2. Admissions
        ("How can I apply for admission?", "admission_process"),
        ("What are the admission requirements?", "admission_eligibility"),
        ("Where can I get the application form?", "application_form"),
        ("What documents are required for admission?", "required_documents"),
        ("How can I check my admission status?", "admission_status"),
        ("What is the last date to apply?", "admission_deadline"),
        # 3. Departments
        ("What departments are available?", "available_departments"),
        ("Do you offer Computer Science Engineering?", "department_cse"),
        ("Is Information Technology available?", "department_it"),
        ("Tell me about ECE department", "department_ece"),
        ("Tell me about Mechanical Engineering", "department_mechanical"),
        ("Tell me about Civil Engineering", "department_civil"),
        ("What is the duration of B.Tech?", "course_duration"),
        ("Do you offer postgraduate programmes?", "postgraduate_courses"),
        # 4. Fees
        ("What is the tuition fee?", "tuition_fees"),
        ("What are the fees?", "tuition_fees"),
        ("Tell me about the fee structure.", "tuition_fees"),
        ("How much do I need to pay?", "tuition_fees"),
        ("How much should I pay for admission?", "admission_fees"),
        ("How can I pay my college fees?", "payment_methods"),
        ("Can I pay fees in installments?", "fee_installments"),
        ("How can I download my fee receipt?", "fee_receipt"),
        ("What is the fee refund policy?", "refund_policy"),
        # 5. Scholarships
        ("Does the college provide scholarships?", "scholarships_overview"),
        ("Is there a scholarship for academic merit?", "merit_scholarships"),
        ("Can I apply for government scholarships?", "government_schemes"),
        ("Who can apply for scholarships?", "scholarship_eligibility"),
        ("How can I apply for a scholarship?", "scholarship_application"),
        # 6. Academics
        ("Where can I find the academic calendar?", "academic_calendar"),
        ("What are the college working hours?", "working_hours"),
        ("What is the attendance requirement?", "attendance_policy"),
        ("How many semesters are there in B.Tech?", "semester_details"),
        ("How can I contact faculty members?", "faculty_contact"),
        # 7. Examinations
        ("When will semester examinations begin?", "exam_schedule"),
        ("How can I download my hall ticket?", "hall_ticket"),
        ("How are internal marks calculated?", "internal_assessment"),
        ("Where can I check my examination results?", "exam_results"),
        ("Can I apply for revaluation?", "exam_revaluation"),
        ("How can I register for arrear exams?", "arrear_exams"),
        # 8. Library
        ("Does the college have a library?", "library_availability"),
        ("What are the library working hours?", "library_hours"),
        ("How can I search for books?", "book_availability"),
        ("How many books can I borrow?", "book_borrowing"),
        ("Does the library provide digital resources?", "digital_library"),
        # 9. Hostel
        ("Does the college provide hostel facilities?", "hostel_availability"),
        ("What types of hostel rooms are available?", "hostel_room_types"),
        ("What is the hostel fee?", "hostel_fees"),
        ("What are the hostel rules?", "hostel_rules"),
        ("How can I apply for a hostel room?", "hostel_application"),
        # 10. Transport
        ("Does the college provide bus facilities?", "bus_facility"),
        ("What are the available bus routes?", "bus_routes"),
        ("What are the transportation charges?", "bus_fees"),
        ("What time do college buses arrive?", "bus_timings"),
        ("How can I register for college transport?", "transport_registration"),
        # 11. Campus Facilities
        ("Does the college have computer laboratories?", "laboratories"),
        ("Is Wi-Fi available on campus?", "campus_wifi"),
        ("Is there a cafeteria?", "cafeteria"),
        ("What sports facilities are available?", "sports_facilities"),
        ("Is medical assistance available?", "medical_support"),
        # 12. Placements
        ("Does the college have a placement cell?", "placement_cell"),
        ("Does the college provide placement training?", "placement_training"),
        ("Which companies visit the campus?", "recruiting_companies"),
        ("Does the college provide internship opportunities?", "internships"),
        ("What is the highest salary package?", "placement_statistics"),
        # 13. Events
        ("Does the college conduct technical events?", "technical_events"),
        ("Are cultural events conducted?", "cultural_events"),
        ("Are there student clubs?", "student_clubs"),
        ("Can students participate in hackathons?", "hackathons"),
        ("Where can I find upcoming events?", "event_calendar"),
        # 14. Student Support
        ("How can I contact student support?", "student_helpdesk"),
        ("How can I report a complaint?", "grievances"),
        ("Is student counselling available?", "counselling"),
        ("How can I get my student ID card?", "student_id_card"),
        ("How can I request a bonafide certificate?", "certificates_bonafide"),
        # 15. Contacts
        ("How can I contact the college?", "college_contact"),
        ("What is the college email address?", "college_email"),
        ("How can I contact the principal?", "principal_office"),
        ("When is the administrative office open?", "office_hours"),
        ("Can you guide me through the college information?", "general_help"),
    ],
)
def test_all_15_categories_match_accurately(
    handler: ResponseHandler, query: str, expected_intent: str
) -> None:
    """Every core question across all 15 categories should resolve to its expected intent."""
    res = handler.handle_message(query)
    assert res["success"] is True
    assert res["intent"] == expected_intent
    assert res["is_fallback"] is False
    assert res["response"]


@pytest.mark.parametrize(
    "query,expected_intent",
    [
        ("Hi", "greeting"),
        ("Hello!", "greeting"),
        ("Good morning", "greeting"),
        ("Thank you", "gratitude"),
        ("That was helpful!", "gratitude"),
        ("Bye", "farewell"),
        ("Goodbye!", "farewell"),
        ("Who are you?", "identity"),
        ("What is your name?", "identity"),
        ("What can you do?", "capabilities"),
    ],
)
def test_conversational_intents(handler: ResponseHandler, query: str, expected_intent: str) -> None:
    res = handler.handle_message(query)
    assert res["category"] == "conversations"
    assert res["intent"] == expected_intent
    assert res["is_fallback"] is False


@pytest.mark.parametrize(
    "query,expected_intent",
    [
        ("  WHAT IS THE ADMISSION PROCESS??? ", "admission_process"),
        ("how can i apply for admission!!", "admission_process"),
        ("TELL   ME   ABOUT   THE   FEE   STRUCTURE", "tuition_fees"),
        ("What's the attendance requirement?", "attendance_policy"),
        ("Where's your college located?", "college_location"),
        ("Can I get my money back if I withdraw admission?", "refund_policy"),
        ("Are e-books available in library?", "digital_library"),
        ("Where can I get my admit card for exam?", "hall_ticket"),
    ],
)
def test_normalization_and_phrasings(
    handler: ResponseHandler, query: str, expected_intent: str
) -> None:
    res = handler.handle_message(query)
    assert res["intent"] == expected_intent
    assert res["is_fallback"] is False


@pytest.mark.parametrize(
    "unknown_query",
    [
        "asdfghjkl qwerty",
        "What is the capital of France?",
        "How do I bake a chocolate cake?",
        "Who won the football match yesterday?",
        "1234567890",
    ],
)
def test_unrelated_queries_trigger_fallback(handler: ResponseHandler, unknown_query: str) -> None:
    res = handler.handle_message(unknown_query)
    assert res["intent"] == "unknown"
    assert res["is_fallback"] is True
    assert res["response"] == FALLBACK_RESPONSE


def test_contextual_followup_departments(handler: ResponseHandler) -> None:
    first = handler.handle_message("What departments are available?")
    assert first["intent"] == "available_departments"
    sid = first["session_id"]

    second = handler.handle_message("Tell me about IT.", session_id=sid)
    assert second["intent"] == "department_it"

    third = handler.handle_message("What about ECE?", session_id=sid)
    assert third["intent"] == "department_ece"


def test_contextual_followup_hostel_and_transport(handler: ResponseHandler) -> None:
    h1 = handler.handle_message("Does the college provide hostel facilities?")
    assert h1["intent"] == "hostel_availability"
    h2 = handler.handle_message("How much does it cost?", session_id=h1["session_id"])
    assert h2["intent"] == "hostel_fees"

    t1 = handler.handle_message("Does the college provide bus facilities?")
    assert t1["intent"] == "bus_facility"
    t2 = handler.handle_message("How much does it cost?", session_id=t1["session_id"])
    assert t2["intent"] == "bus_fees"


def test_text_processor_normalization() -> None:
    assert TextProcessor.normalize("  What's the B.Tech Wi-Fi policy?! ") == "what is the b tech wifi policy"
    assert TextProcessor.normalize("I'm asking about e-books.") == "i am asking about ebook"
