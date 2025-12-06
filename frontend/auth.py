import streamlit as st
import firebase_admin
from firebase_admin import credentials, auth
import os
import json

# --- CRITICAL: EXTERNAL PROJECT CONFIGURATION ---
ISSUER_PROJECT_ID = "vylos-launchpad"

# 1. Define the valid Audiences (Acceptable Project IDs)
# The Finance App must accept tokens issued for the Launchpad itself, 
# as that is often the default audience when the token is generated.
VALID_AUDIENCES = [
    # 1. The ID of the Launchpad (The Issuer/Source)
    ISSUER_PROJECT_ID,
    # 2. Add the Finance App's Project ID here if tokens were issued for it
    # os.getenv('GCP_PROJECT_ID', 'ai-stock-scrapingtoolset')
]

# Initialize Firebase Admin with the Launchpad's Credentials
if not firebase_admin._apps:
    try:
        key_json = os.getenv("FIREBASE_AUTH_KEY")
        
        if key_json:
            cred_dict = json.loads(key_json)
            cred = credentials.Certificate(cred_dict)
            
            # Initialize the App instance. We specify the project ID here.
            firebase_admin.initialize_app(cred, {
                'projectId': ISSUER_PROJECT_ID
            }, name='launchpad_verifier')
            print("Auth: Connected to Launchpad Verifier.")
        else:
            print("Auth Error: No FIREBASE_AUTH_KEY found in environment.")
            
    except Exception as e:
        print(f"Firebase Init Error (Launchpad): {e}")


def get_token_from_url():
    """Retrieves token from URL query parameters."""
    try:
        query_params = st.query_params
        return query_params.get("token", None)
    except:
        return None

def validate_token(token):
    """
    Verifies token against the Vylos Launchpad project, allowing multiple audiences.
    """
    if not token:
        return None
        
    try:
        # Get the specific app instance initialized with Launchpad's credentials
        launchpad_app = firebase_admin.get_app('launchpad_verifier')
        
        # --- THE FIX: We explicitly whitelist the ISSUER_PROJECT_ID as a valid audience. ---
        decoded_token = auth.verify_id_token(
            token, 
            app=launchpad_app,
            audience=VALID_AUDIENCES
        )
        
        print(f"Token Verified. User: {decoded_token.get('email')}")
        return decoded_token
    
    except Exception as e:
        # This will now print the specific error (e.g., 'Audience mismatch') in the console
        print(f"Token Verification Failed: {e}")
        return None

def require_auth():
    """
    Strict Gatekeeper.
    """
    # 1. Get token from URL
    token = get_token_from_url()
    
    # 2. Validate token
    user = validate_token(token)

    if not user:
        # Clear the invalid token from URL
        st.query_params.clear()
        
        st.error("🔒 Access Denied. Please login via Vylos Launchpad.")
        
        st.link_button("Go to Launchpad", "https://vylos.ca")
        st.markdown('<meta http-equiv="refresh" content="2;url=https://vylos.ca">', unsafe_allow_html=True)
        st.stop()
        
    return user
