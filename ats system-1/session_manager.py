import streamlit as st
import json
import os
from datetime import datetime, timedelta
import hashlib
import uuid
from typing import Any, Dict, Optional

class UserSessionManager:
    def __init__(self):
        self.session_dir = os.path.join('data', 'sessions')
        os.makedirs(self.session_dir, exist_ok=True)
        self.session_timeout = timedelta(hours=24)  # 24 hour session timeout
    
    def get_session_key(self, user_id: int, key: str) -> str:
        """Generate user-specific session key"""
        return f"user_{user_id}_{key}"
    
    def set_user_session_data(self, user_id: int, key: str, value: Any) -> bool:
        """Set user-specific session data"""
        try:
            session_key = self.get_session_key(user_id, key)
            st.session_state[session_key] = value
            
            # Also persist to file for cross-session persistence
            self._persist_session_data(user_id, key, value)
            return True
        except Exception as e:
            print(f"Error setting session data: {e}")
            return False
    
    def get_user_session_data(self, user_id: int, key: str, default: Any = None) -> Any:
        """Get user-specific session data"""
        try:
            session_key = self.get_session_key(user_id, key)
            
            # First check in-memory session state
            if session_key in st.session_state:
                return st.session_state[session_key]
            
            # If not in memory, try to load from persistent storage
            persisted_data = self._load_session_data(user_id, key)
            if persisted_data is not None:
                st.session_state[session_key] = persisted_data
                return persisted_data
            
            return default
        except Exception as e:
            print(f"Error getting session data: {e}")
            return default
    
    def clear_user_session_data(self, user_id: int, key: str = None) -> bool:
        """Clear user-specific session data"""
        try:
            if key:
                # Clear specific key
                session_key = self.get_session_key(user_id, key)
                if session_key in st.session_state:
                    del st.session_state[session_key]
                self._remove_session_data(user_id, key)
            else:
                # Clear all user session data
                keys_to_remove = [k for k in st.session_state.keys() if k.startswith(f"user_{user_id}_")]
                for k in keys_to_remove:
                    del st.session_state[k]
                self._remove_all_session_data(user_id)
            
            return True
        except Exception as e:
            print(f"Error clearing session data: {e}")
            return False
    
    def _get_session_file_path(self, user_id: int) -> str:
        """Get session file path for user"""
        return os.path.join(self.session_dir, f"user_{user_id}_session.json")
    
    def _persist_session_data(self, user_id: int, key: str, value: Any) -> bool:
        """Persist session data to file"""
        try:
            session_file = self._get_session_file_path(user_id)
            
            # Load existing session data
            session_data = {}
            if os.path.exists(session_file):
                with open(session_file, 'r') as f:
                    session_data = json.load(f)
            
            # Update with new data
            session_data[key] = {
                'value': value,
                'timestamp': datetime.now().isoformat(),
                'expires': (datetime.now() + self.session_timeout).isoformat()
            }
            
            # Save back to file
            with open(session_file, 'w') as f:
                json.dump(session_data, f, indent=2, default=str)
            
            return True
        except Exception as e:
            print(f"Error persisting session data: {e}")
            return False
    
    def _load_session_data(self, user_id: int, key: str) -> Any:
        """Load session data from file"""
        try:
            session_file = self._get_session_file_path(user_id)
            
            if not os.path.exists(session_file):
                return None
            
            with open(session_file, 'r') as f:
                session_data = json.load(f)
            
            if key not in session_data:
                return None
            
            data_entry = session_data[key]
            
            # Check if data has expired
            expires = datetime.fromisoformat(data_entry['expires'])
            if datetime.now() > expires:
                # Data expired, remove it
                del session_data[key]
                with open(session_file, 'w') as f:
                    json.dump(session_data, f, indent=2, default=str)
                return None
            
            return data_entry['value']
            
        except Exception as e:
            print(f"Error loading session data: {e}")
            return None
    
    def _remove_session_data(self, user_id: int, key: str) -> bool:
        """Remove specific session data from file"""
        try:
            session_file = self._get_session_file_path(user_id)
            
            if not os.path.exists(session_file):
                return True
            
            with open(session_file, 'r') as f:
                session_data = json.load(f)
            
            if key in session_data:
                del session_data[key]
                
                with open(session_file, 'w') as f:
                    json.dump(session_data, f, indent=2, default=str)
            
            return True
        except Exception as e:
            print(f"Error removing session data: {e}")
            return False
    
    def _remove_all_session_data(self, user_id: int) -> bool:
        """Remove all session data for user"""
        try:
            session_file = self._get_session_file_path(user_id)
            if os.path.exists(session_file):
                os.remove(session_file)
            return True
        except Exception as e:
            print(f"Error removing all session data: {e}")
            return False
    
    def cleanup_expired_sessions(self) -> int:
        """Clean up expired session data"""
        cleaned_count = 0
        try:
            for filename in os.listdir(self.session_dir):
                if filename.startswith('user_') and filename.endswith('_session.json'):
                    filepath = os.path.join(self.session_dir, filename)
                    
                    try:
                        with open(filepath, 'r') as f:
                            session_data = json.load(f)
                        
                        # Remove expired entries
                        current_time = datetime.now()
                        keys_to_remove = []
                        
                        for key, data_entry in session_data.items():
                            expires = datetime.fromisoformat(data_entry['expires'])
                            if current_time > expires:
                                keys_to_remove.append(key)
                        
                        # Remove expired keys
                        for key in keys_to_remove:
                            del session_data[key]
                            cleaned_count += 1
                        
                        # Save updated data or remove file if empty
                        if session_data:
                            with open(filepath, 'w') as f:
                                json.dump(session_data, f, indent=2, default=str)
                        else:
                            os.remove(filepath)
                    
                    except Exception as e:
                        print(f"Error cleaning session file {filename}: {e}")
            
            return cleaned_count
        except Exception as e:
            print(f"Error during session cleanup: {e}")
            return 0
    
    def get_session_info(self, user_id: int) -> Dict:
        """Get session information for user"""
        try:
            session_file = self._get_session_file_path(user_id)
            
            if not os.path.exists(session_file):
                return {'exists': False, 'keys': [], 'size': 0}
            
            with open(session_file, 'r') as f:
                session_data = json.load(f)
            
            # Get file size
            file_size = os.path.getsize(session_file)
            
            # Get active (non-expired) keys
            current_time = datetime.now()
            active_keys = []
            
            for key, data_entry in session_data.items():
                expires = datetime.fromisoformat(data_entry['expires'])
                if current_time <= expires:
                    active_keys.append({
                        'key': key,
                        'created': data_entry['timestamp'],
                        'expires': data_entry['expires']
                    })
            
            return {
                'exists': True,
                'keys': active_keys,
                'size': file_size,
                'total_keys': len(session_data),
                'active_keys': len(active_keys)
            }
            
        except Exception as e:
            print(f"Error getting session info: {e}")
            return {'exists': False, 'keys': [], 'size': 0}

class SecureSessionManager(UserSessionManager):
    """Enhanced session manager with security features"""
    
    def __init__(self):
        super().__init__()
        self.max_sessions_per_user = 5
        self.session_timeout = timedelta(hours=8)  # Shorter timeout for security
    
    def create_secure_session(self, user_id: int, user_agent: str = None, ip_address: str = None) -> str:
        """Create a secure session with additional validation"""
        try:
            session_id = str(uuid.uuid4())
            
            # Create session metadata
            session_metadata = {
                'session_id': session_id,
                'user_id': user_id,
                'created_at': datetime.now().isoformat(),
                'expires_at': (datetime.now() + self.session_timeout).isoformat(),
                'user_agent': user_agent,
                'ip_address': ip_address,
                'last_activity': datetime.now().isoformat()
            }
            
            # Store session metadata
            self.set_user_session_data(user_id, 'session_metadata', session_metadata)
            
            return session_id
        except Exception as e:
            print(f"Error creating secure session: {e}")
            return None
    
    def validate_session(self, user_id: int, session_id: str, user_agent: str = None, ip_address: str = None) -> bool:
        """Validate session with security checks"""
        try:
            session_metadata = self.get_user_session_data(user_id, 'session_metadata')
            
            if not session_metadata:
                return False
            
            # Check session ID
            if session_metadata.get('session_id') != session_id:
                return False
            
            # Check expiration
            expires_at = datetime.fromisoformat(session_metadata['expires_at'])
            if datetime.now() > expires_at:
                self.clear_user_session_data(user_id)
                return False
            
            # Optional: Check user agent and IP for additional security
            if user_agent and session_metadata.get('user_agent'):
                if session_metadata['user_agent'] != user_agent:
                    print(f"User agent mismatch for user {user_id}")
                    # Could be more strict here
            
            if ip_address and session_metadata.get('ip_address'):
                if session_metadata['ip_address'] != ip_address:
                    print(f"IP address mismatch for user {user_id}")
                    # Could be more strict here
            
            # Update last activity
            session_metadata['last_activity'] = datetime.now().isoformat()
            self.set_user_session_data(user_id, 'session_metadata', session_metadata)
            
            return True
            
        except Exception as e:
            print(f"Error validating session: {e}")
            return False
    
    def extend_session(self, user_id: int) -> bool:
        """Extend session timeout"""
        try:
            session_metadata = self.get_user_session_data(user_id, 'session_metadata')
            
            if not session_metadata:
                return False
            
            # Extend expiration
            session_metadata['expires_at'] = (datetime.now() + self.session_timeout).isoformat()
            session_metadata['last_activity'] = datetime.now().isoformat()
            
            self.set_user_session_data(user_id, 'session_metadata', session_metadata)
            return True
            
        except Exception as e:
            print(f"Error extending session: {e}")
            return False

# Global session manager instance
session_manager = UserSessionManager()
secure_session_manager = SecureSessionManager()
