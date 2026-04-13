import sqlite3
import hashlib
import os
import streamlit as st
from datetime import datetime
import uuid

class UserAuth:
    def __init__(self):
        self.db_path = os.path.join('data', 'users.db')
        self.init_database()
    
    def init_database(self):
        """Initialize user database"""
        os.makedirs('data', exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                session_id TEXT,
                is_active BOOLEAN DEFAULT TRUE,
                role TEXT DEFAULT 'user'
            )
        ''')
        
        # Create user_resumes table for storing resume data per user
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                resume_text TEXT NOT NULL,
                upload_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                file_size INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        ''')
        
        # Create user_analysis_history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                resume_id INTEGER,
                target_field TEXT NOT NULL,
                ats_score INTEGER NOT NULL,
                analysis_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                FOREIGN KEY (resume_id) REFERENCES user_resumes (id) ON DELETE SET NULL
            )
        ''')
        
        cursor.execute('PRAGMA foreign_keys = ON')
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username, email, password):
        """Register a new user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if username or email already exists
            cursor.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email))
            if cursor.fetchone():
                conn.close()
                return False, "Username or email already exists"
            
            # Insert new user
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))
            
            conn.commit()
            conn.close()
            return True, "User registered successfully"
            
        except Exception as e:
            return False, f"Registration failed: {str(e)}"
    
    def login_user(self, username, password):
        """Authenticate user login"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            password_hash = self.hash_password(password)
            cursor.execute('''
                SELECT id, username, email, role FROM users 
                WHERE username = ? AND password_hash = ? AND is_active = TRUE
            ''', (username, password_hash))
            
            user = cursor.fetchone()
            if user:
                # Generate session ID and update last login
                session_id = str(uuid.uuid4())
                cursor.execute('''
                    UPDATE users SET last_login = ?, session_id = ?
                    WHERE id = ?
                ''', (datetime.now(), session_id, user[0]))
                conn.commit()
                
                user_data = {
                    'id': user[0],
                    'username': user[1],
                    'email': user[2],
                    'role': user[3],
                    'session_id': session_id
                }
                conn.close()
                return True, user_data
            else:
                conn.close()
                return False, "Invalid username or password"
                
        except Exception as e:
            return False, f"Login failed: {str(e)}"
    
    def get_user_by_session(self, session_id):
        """Get user data by session ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, username, email, role FROM users 
                WHERE session_id = ? AND is_active = TRUE
            ''', (session_id,))
            
            user = cursor.fetchone()
            conn.close()
            
            if user:
                return {
                    'id': user[0],
                    'username': user[1],
                    'email': user[2],
                    'role': user[3]
                }
            return None
            
        except Exception as e:
            print(f"Error getting user by session: {e}")
            return None
    
    def logout_user(self, user_id):
        """Logout user by clearing session"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('UPDATE users SET session_id = NULL WHERE id = ?', (user_id,))
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error logging out user: {e}")
            return False
    
    def save_user_resume(self, user_id, filename, resume_text):
        """Save resume data for specific user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Deactivate previous resumes for this user
            cursor.execute('UPDATE user_resumes SET is_active = FALSE WHERE user_id = ?', (user_id,))
            
            # Insert new resume
            file_size = len(resume_text.encode('utf-8'))
            cursor.execute('''
                INSERT INTO user_resumes (user_id, filename, resume_text, file_size)
                VALUES (?, ?, ?, ?)
            ''', (user_id, filename, resume_text, file_size))
            
            resume_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return resume_id
            
        except Exception as e:
            print(f"Error saving user resume: {e}")
            return None
    
    def get_user_active_resume(self, user_id):
        """Get active resume for user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, filename, resume_text, upload_timestamp 
                FROM user_resumes 
                WHERE user_id = ? AND is_active = TRUE
                ORDER BY upload_timestamp DESC
                LIMIT 1
            ''', (user_id,))
            
            resume = cursor.fetchone()
            conn.close()
            
            if resume:
                return {
                    'id': resume[0],
                    'filename': resume[1],
                    'resume_text': resume[2],
                    'upload_timestamp': resume[3]
                }
            return None
            
        except Exception as e:
            print(f"Error getting user resume: {e}")
            return None
    
    def clear_user_resume(self, user_id):
        """Clear active resume for user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('UPDATE user_resumes SET is_active = FALSE WHERE user_id = ?', (user_id,))
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error clearing user resume: {e}")
            return False
    
    def save_user_analysis(self, user_id, resume_id, target_field, ats_score, analysis_data):
        """Save analysis results for user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO user_analysis_history 
                (user_id, resume_id, target_field, ats_score, analysis_data)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, resume_id, target_field, ats_score, str(analysis_data)))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error saving user analysis: {e}")
            return False
    
    def get_user_analysis_history(self, user_id, limit=50):
        """Get analysis history for user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT target_field, ats_score, created_at
                FROM user_analysis_history 
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (user_id, limit))
            
            history = cursor.fetchall()
            conn.close()
            
            return [{'target_field': h[0], 'ats_score': h[1], 'created_at': h[2]} for h in history]
            
        except Exception as e:
            print(f"Error getting user analysis history: {e}")
            return []
    
    def get_all_users(self, include_inactive=False):
        """Get all users (admin function)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = '''
                SELECT id, username, email, created_at, last_login, is_active, role
                FROM users
            '''
            if not include_inactive:
                query += ' WHERE is_active = TRUE'
            query += ' ORDER BY created_at DESC'
            
            cursor.execute(query)
            users = cursor.fetchall()
            conn.close()
            
            return [{
                'id': u[0], 'username': u[1], 'email': u[2], 
                'created_at': u[3], 'last_login': u[4], 
                'is_active': u[5], 'role': u[6]
            } for u in users]
            
        except Exception as e:
            print(f"Error getting all users: {e}")
            return []
    
    def deactivate_user(self, user_id):
        """Deactivate a user account (admin function)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('UPDATE users SET is_active = FALSE, session_id = NULL WHERE id = ?', (user_id,))
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error deactivating user: {e}")
            return False
    
    def reactivate_user(self, user_id):
        """Reactivate a user account (admin function)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('UPDATE users SET is_active = TRUE WHERE id = ?', (user_id,))
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error reactivating user: {e}")
            return False

def init_session_state():
    """Initialize session state for authentication"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_data' not in st.session_state:
        st.session_state.user_data = None
    if 'auth_checked' not in st.session_state:
        st.session_state.auth_checked = False

def check_authentication():
    """Check if user is authenticated"""
    init_session_state()
    
    if not st.session_state.auth_checked:
        # Check if user has valid session
        if 'user_session_id' in st.session_state:
            auth = UserAuth()
            user_data = auth.get_user_by_session(st.session_state.user_session_id)
            if user_data:
                st.session_state.authenticated = True
                st.session_state.user_data = user_data
        st.session_state.auth_checked = True
    
    return st.session_state.authenticated

def login_page():
    """Display login/registration page"""
    st.markdown("""
    <div style="text-align:center; margin-bottom:2rem;">
        <h2 style="color:#00ffff; font-size:1.7rem; margin-bottom:.5rem;">🔐 USER AUTHENTICATION</h2>
        <p style="color:#ffffff; font-size:.95rem; margin:0;">Login or register to access your personal ATS system</p>
    </div>
    """, unsafe_allow_html=True)
    
    auth = UserAuth()
    
    tab1, tab2 = st.tabs(["🔑 Login", "📝 Register"])
    
    with tab1:
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("### 🔑 LOGIN TO YOUR ACCOUNT")
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            login_button = st.form_submit_button("🚀 LOGIN", type="primary")
            
            if login_button:
                if username and password:
                    success, result = auth.login_user(username, password)
                    if success:
                        st.session_state.authenticated = True
                        st.session_state.user_data = result
                        st.session_state.user_session_id = result['session_id']
                        st.success("✅ Login successful!")
                        st.rerun()
                    else:
                        st.error(f"❌ {result}")
                else:
                    st.error("❌ Please fill in all fields")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with tab2:
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("### 📝 CREATE NEW ACCOUNT")
        
        with st.form("register_form"):
            reg_username = st.text_input("Username", placeholder="Choose a username")
            reg_email = st.text_input("Email", placeholder="Enter your email")
            reg_password = st.text_input("Password", type="password", placeholder="Choose a password")
            reg_confirm = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
            register_button = st.form_submit_button("🎯 REGISTER", type="primary")
            
            if register_button:
                if reg_username and reg_email and reg_password and reg_confirm:
                    if reg_password == reg_confirm:
                        if len(reg_password) >= 6:
                            success, result = auth.register_user(reg_username, reg_email, reg_password)
                            if success:
                                st.success("✅ Registration successful! Please login.")
                            else:
                                st.error(f"❌ {result}")
                        else:
                            st.error("❌ Password must be at least 6 characters long")
                    else:
                        st.error("❌ Passwords do not match")
                else:
                    st.error("❌ Please fill in all fields")
        
        st.markdown('</div>', unsafe_allow_html=True)

def logout_user():
    """Logout current user"""
    if st.session_state.get('user_data'):
        auth = UserAuth()
        auth.logout_user(st.session_state.user_data['id'])
    
    # Clear session state
    st.session_state.authenticated = False
    st.session_state.user_data = None
    st.session_state.auth_checked = False
    if 'user_session_id' in st.session_state:
        del st.session_state.user_session_id
    
    # Clear resume data
    if 'uploaded_resume_file' in st.session_state:
        del st.session_state.uploaded_resume_file
    if 'extracted_resume_text' in st.session_state:
        del st.session_state.extracted_resume_text
    if 'resume_filename' in st.session_state:
        del st.session_state.resume_filename
    
    st.rerun()
