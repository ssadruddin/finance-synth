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
            # 2. Intelligent Decoding
            try:
                decoded = base64.b64decode(key_data).decode('utf-8')
                if "private_key" in decoded:
                    key_data = decoded
                    print("Auth: Detected and decoded Base64 key.", flush=True)
            except (binascii.Error, UnicodeDecodeError):
                pass

            # 3. Initialize Credential
            cred_dict = json.loads(key_data)
            
            # --- DEBUG: Verify Key Origin ---
            key_project = cred_dict.get("project_id", "UNKNOWN")
            print(f"Auth DEBUG: Loaded Key for Project: {key_project}", flush=True)
            
            if key_project != ISSUER_PROJECT_ID:
                print(f"Auth WARNING: Key project ({key_project}) does not match Issuer ({ISSUER_PROJECT_ID})! Verification may fail.", flush=True)

            cred = credentials.Certificate(cred_dict)
            
            # Initialize App
            firebase_admin.initialize_app(cred, {
                'projectId': ISSUER_PROJECT_ID
            })
            print("Auth: Successfully initialized Firebase.", flush=True)
        else:
            print("Auth Critical: No FIREBASE_AUTH_KEY found.", flush=True)
            
    except Exception as e:
        print(f"Firebase Init Error: {e}", flush=True)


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
        # Verify with explicit audience check
        decoded_token = auth.verify_id_token(token, app=launchpad_app, check_revoked=False)
        
        # Manual Audience Check (Double Safety)
        token_aud = decoded_token.get('aud')
        if token_aud not in VALID_AUDIENCES:
            raise ValueError(f"Audience mismatch: Token for {token_aud}, expected {VALID_AUDIENCES}")

        print(f"Auth Success: {decoded_token.get('email')}", flush=True)
        return decoded_token
    except Exception as e:
        print(f"Auth Failed: {e}", flush=True)
        return None

def require_auth():
    token = get_token_from_url()
    user = validate_token(token)

    if not user:
        st.query_params.clear()
        st.error("🔒 Access Denied. Please login via Vylos Launchpad.")
        st.link_button("Go to Launchpad", "https://vylos.ca")
        
        # Stop execution cleanly
        st.stop()
        
    return user
