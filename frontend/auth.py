import streamlit as st
import firebase_admin
from firebase_admin import credentials, auth
import os
import json

# Initialize Firebase
if not firebase_admin._apps:
    try:
        key_json = os.getenv("FIREBASE_AUTH_KEY")
        if key_json:
            cred = credentials.Certificate(json.loads(key_json))
            firebase_admin.initialize_app(cred)
        else:
            # Fallback for local testing if needed, though strictly we want the key
            print("Auth Warning: No FIREBASE_AUTH_KEY found.")
    except Exception as e:
        print(f"Firebase Init Error: {e}")

def get_token_from_url():
    """Robustly retrieves token from URL query parameters."""
    try:
        # Streamlit 1.30+
        return st.query_params.get("token", None)
    except:
        try:
            # Older Streamlit versions
            params = st.experimental_get_query_params()
            return params.get("token", [None])[0]
        except:
            return None

def validate_token(token):
    """Verifies the ID token with Firebase."""
    if not token: return None
    try:
        return auth.verify_id_token(token)
    except Exception as e:
        print(f"Token Verification Failed: {e}")
        return None