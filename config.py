"""Configuration settings for the CampusQuery College Assistant Chatbot."""

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SCREENSHOTS_DIR = BASE_DIR / "screenshots"


class Config:
    """Application configuration."""

    APP_NAME = "CampusQuery"
    INSTITUTION_NAME = "Aurelia Institute of Technology"
    TAGLINE = "Your Smart Campus Companion"
    MOTTO = "Knowledge · Innovation · Excellence"
    LOCATION = "Aurelia Knowledge Park, Chennai, Tamil Nadu, India"
    DISCLAIMER = (
        "Sample Model Notice: Aurelia Institute of Technology is a fictional sample model "
        "created for an AI internship project. Details shown are illustrative placeholders "
        "rather than verified real-world institutional policies."
    )

    SECRET_KEY = "campusquery-dev-secret-key-change-in-production"
    JSON_SORT_KEYS = False

    # Rule-based matching configuration
    MATCH_THRESHOLD = 0.36
    CONVERSATION_THRESHOLD = 0.55
    AMBIGUITY_DELTA = 0.06
    AMBIGUITY_CEILING = 0.82
    MAX_HISTORY_TURNS = 25
    MAX_MESSAGE_LENGTH = 500
    CONTEXT_BOOST = 0.14
