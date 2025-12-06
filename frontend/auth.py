import streamlit as st
import firebase_admin
from firebase_admin import credentials, auth
import os
import json
import base64
import binascii

# --- CONFIGURATION ---
ISSUER_PROJECT_ID = "vylos-launchpad"
FINANCE_PROJECT_ID = 'ai-stock-scrapingtoolset'

VALID_AUDIENCES = [
    ISSUER_PROJECT_ID,
    FINANCE_PROJECT_ID
]

# --- INITIALIZATION ---
if not firebase_admin._apps:
    try:
        # 1. Get the raw environment variable
        key_data = os.getenv("FIREBASE_AUTH_KEY")
        
        if key_data:
            # 2. Intelligent Decoding (Handles Base64 or Raw JSON)
            try:
                # Try to decode as Base64 first
                decoded = base64.b64decode(key_data).decode('utf-8')
                # If successfully decoded and looks like JSON, use it
                if "private_key" in decoded:
                    key_data = decoded
                    print("Auth: Detected and decoded Base64 key.")
            except (binascii.Error, UnicodeDecodeError):
                # Not Base64, assume it's raw string (or broken)
                pass

            # 3. Initialize Credential
            cred_dict = json.loads(key_data)
            cred = credentials.Certificate(cred_dict)
            
            # Initialize App
            firebase_admin.initialize_app(cred, {
                'projectId': ISSUER_PROJECT_ID
            })
            print("Auth: Successfully initialized Firebase.")
        else:
            print("Auth Critical: No FIREBASE_AUTH_KEY found.")
            
    except Exception as e:
        print(f"Firebase Init Error: {e}")


def get_token_from_url():
    try:
        query_params = st.query_params
        return query_params.get("token", None)
    except:
        return None

def validate_token(token):
    if not token: return None
    try:
        launchpad_app = firebase_admin.get_app()
        decoded_token = auth.verify_id_token(token, app=launchpad_app, audience=VALID_AUDIENCES)
        print(f"Auth Success: {decoded_token.get('email')}")
        return decoded_token
    except Exception as e:
        print(f"Auth Failed: {e}")
        return None

def require_auth():
    token = get_token_from_url()
    user = validate_token(token)

    if not user:
        st.query_params.clear()
        st.error("🔒 Access Denied. Please login via Vylos Launchpad.")
        st.link_button("Go to Launchpad", "https://vylos.ca")
        st.markdown('<meta http-equiv="refresh" content="2;url=https://vylos.ca">', unsafe_allow_html=True)
        st.stop()
        
    return user
