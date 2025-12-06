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
    Strict Gatekeeper.
    """
    user = check_auth()
    if not user:
        # Clear the invalid token from URL (visual cleanup)
        st.query_params.clear()
        
        st.error("🔒 Access Denied. Please login via Vylos Launchpad.")
        
        # Redirect button + Auto-redirect
        st.link_button("Go to Login", "https://vylos.ca")
        st.markdown('<meta http-equiv="refresh" content="2;url=https://vylos.ca">', unsafe_allow_html=True)
        st.stop()
        
    return user