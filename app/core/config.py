"""
Application Configuration
We created config.py to centralise application configuration, especially JWT settings. Instead of hardcoding sensitive values or repeating environment-variable loading across different files, we keep configuration in one place.

Responsibilities:
1. Load environment variables: load_dotenv() loads settings from the .env file.
2. Store JWT secret: JWT_SECRET_KEY provides the secret used to sign and verify JWT tokens.
3. Define the algorithm: JWT_ALGORITHM specifies the signing algorithm, currently HS256.
4. Set token expiration: ACCESS_TOKEN_EXPIRE_MINUTES defines how long an access token remains valid.
5. Validate configuration: Raises an error if the JWT secret is missing or token expiration is invalid.
Loads and validates application settings from environment variables.
"""

import os

from dotenv import load_dotenv

# Load environment variables from the .env file.
load_dotenv()

# JWT configuration.
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not JWT_SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is not configured.")

JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

if ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
    raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES must be greater than 0.")
