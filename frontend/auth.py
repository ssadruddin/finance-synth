import streamlit as st
import firebase_admin
from firebase_admin import credentials, auth
import os
import json

# Initialize Firebase Admin with the Launchpad's Credentials
if not firebase_admin._apps:
    try:
        # 1. Get the JSON key from Environment Variable
        key_json = os.getenv("FIREBASE_AUTH_KEY")
        
        if key_json:
            # Parse the string back into a dictionary
            cred_dict = json.loads(key_json)
            cred = credentials.Certificate(cred_dict)
            
            # Initialize with the Launchpad's credentials
            firebase_admin.initialize_app(cred)
            print("Auth: Connected to Vylos Launchpad.")
        else:
            print("Auth Error: No FIREBASE_AUTH_KEY found.")
            
    except Exception as e:
        print(f"Firebase Init Error: {e}")

def check_auth():
    """
    1. Checks for 'token' in URL query params.
    2. Verifies token against the Vylos Launchpad project.
    """
    # Streamlit query params
    try:
        query_params = st.query_params
        token = query_params.get("token", None)
    except:
        token = None
    
    if not token:
        return False
        
    try:
        # Verify the ID token. 
        # Since we initialized with the Launchpad Cert, this checks against vylos-launchpad.
        decoded_token = auth.verify_id_token(token)
        return decoded_token
    except Exception as e:
        print(f"Token Verification Failed: {e}")
        return False

def require_auth():
    """
    Strict Gatekeeper with Session Persistence.
    """
    # 1. First, check if we are ALREADY logged in from a previous run
    if "user" in st.session_state and st.session_state.user:
        return st.session_state.user

    # 2. If not, try to verify the token from the URL (The Handshake)
    user = check_auth()
    
    if user:
        # SUCCESS: Save to session state so we don't need the token anymore
        st.session_state.user = user
        
        # SECURITY: Clear the token from URL immediately so it doesn't leak
        st.query_params.clear()
        
        # Rerun to refresh the page without the token in the URL bar
        st.rerun()
        return user

    # 3. FAILURE: No session, no valid token
    else:
        # Clear invalid tokens if present
        st.query_params.clear()
        
        st.error("🔒 Access Denied. Please login via Vylos Launchpad.")
        st.link_button("Go to Login", "https://vylos.ca")
        st.stop()
        
    return user