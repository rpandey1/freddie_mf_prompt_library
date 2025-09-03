import os
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///freddie_prompts.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    APP_NAME = "Freddie Mac MF — Prompt Templates"
    THEME = os.getenv("BOOTSWATCH_THEME", "lux")
    AI_PROVIDER = os.getenv("AI_PROVIDER", "local")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    BEDROCK_REGION = os.getenv("BEDROCK_REGION", "us-east-1")
    BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-3-haiku-20240307-v1:0")
