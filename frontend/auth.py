import streamlit as st
import firebase_admin
from firebase_admin import credentials, auth
import os
import json

# --- CONFIGURATION ---
# The Project ID of the Launchpad (Where the users live)
ISSUER_PROJECT_ID = "vylos-launchpad"

# --- 1. INITIALIZATION ---
if not firebase_admin._apps:
    try:
        print("Auth: Initializing Firebase...")
        key_json = os.getenv("FIREBASE_AUTH_KEY")
        
        if key_json:
            # Load the Service Account Key from GitHub Secrets
            cred_dict = json.loads(key_json)
            cred = credentials.Certificate(cred_dict)
            
            # Initialize checking against the Launchpad Project
            firebase_admin.initialize_app(cred, {
                'projectId': ISSUER_PROJECT_ID
            })
            print(f"Auth: Successfully initialized for project: {ISSUER_PROJECT_ID}")
        else:
            print("Auth CRITICAL ERROR: No FIREBASE_AUTH_KEY found in environment variables.")
            
    except Exception as e:
        print(f"Auth CRITICAL ERROR during Init: {e}")

# --- 2. HELPERS ---
def get_token_from_url():
    """Retrieves token from URL query parameters."""
    try:
        # Try modern Streamlit API
        query_params = st.query_params
        token = query_params.get("token", None)
        if token: return token
    except:
        pass
    return None

def validate_token(token):
    """
    Verifies token. Contains DEEP LOGGING to diagnose failures.
    """
    if not token:
        print("Auth: No token found in URL.")
        return None
        
    try:
        print(f"Auth: Attempting to verify token (First 10 chars: {token[:10]}...)")
        
        # Verify the token
        # We do NOT set check_revoked=True for now to reduce latency/complexity during debug
        decoded_token = auth.verify_id_token(token)
        
        email = decoded_token.get('email', 'Unknown')
        print(f"Auth SUCCESS: Token valid for user {email}")
        return decoded_token
    
    except auth.ExpiredIdTokenError:
        print("Auth FAILED: Token has expired.")
    except auth.RevokedIdTokenError:
        print("Auth FAILED: Token has been revoked.")
    except auth.InvalidIdTokenError as e:
        print(f"Auth FAILED: Invalid ID Token. Details: {e}")
    except ValueError as e:
        print(f"Auth FAILED: Value Error (Format issue?). Details: {e}")
    except Exception as e:
        print(f"Auth FAILED: Unexpected error: {e}")
        
    return None

def require_auth():
    """
    Strict Gatekeeper.
    """
    token = get_token_from_url()
    user = validate_token(token)

    if not user:
        # Clear URL to prevent loop confusion
        st.query_params.clear()
        
        # Access Denied UI
        st.error("🔒 Access Denied")
        st.warning("Authentication failed. Please check the logs if you are the developer.")
        
        # Redirect Button
        st.link_button("Return to Vylos Launchpad", "https://vylos.ca")
        
        # Stop App Execution
        st.stop()
        
    return user
