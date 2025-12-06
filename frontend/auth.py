import streamlit as st
import firebase_admin
from firebase_admin import credentials, auth
import os
import json

# --- CRITICAL: EXTERNAL PROJECT CONFIGURATION ---
# The project ID of the Firebase App that ISSUES the tokens (the Launchpad).
# This tells the verifier which project's public keys to use.
ISSUER_PROJECT_ID = "vylos-launchpad"

# Initialize Firebase Admin with the Launchpad's Credentials
if not firebase_admin._apps:
    try:
        key_json = os.getenv("FIREBASE_AUTH_KEY")
        
        if key_json:
            cred_dict = json.loads(key_json)
            # Use the Certificate of the Launchpad project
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

def check_auth():
    """
    Verifies token against the Vylos Launchpad project.
    """
    token = get_token_from_url()
    
    if not token:
        return None
        
    try:
        # Get the specific app instance initialized with Launchpad's credentials
        launchpad_app = firebase_admin.get_app('launchpad_verifier')
        
        # Verify the ID token, forcing it to look up keys against the Launchpad project
        decoded_token = auth.verify_id_token(token, app=launchpad_app)
        
        # Optional: Verify the token was issued for the correct audience (your finance project ID)
        # This is a secondary check, verify_id_token handles the primary verification.
        
        print(f"Token Verified. User: {decoded_token.get('email')}")
        return decoded_token
    
    except Exception as e:
        print(f"Token Verification Failed: {e}")
        return None

def require_auth():
    """
    Strict Gatekeeper.
    """
    user = check_auth()
    if not user:
        # Clear the invalid token from URL
        st.query_params.clear()
        
        st.error("🔒 Access Denied. Please login via Vylos Launchpad.")
        
        st.link_button("Go to Launchpad", "https://vylos.ca")
        st.markdown('<meta http-equiv="refresh" content="2;url=https://vylos.ca">', unsafe_allow_html=True)
        st.stop()
        
    return user