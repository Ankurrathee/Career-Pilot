import sqlite3
import os
import json
import shutil
from datetime import datetime, timedelta
import pandas as pd

class DatabaseManager:
    def __init__(self):
        self.db_path = os.path.join('data', 'users.db')
        self.backup_dir = os.path.join('data', 'backups')
        os.makedirs(self.backup_dir, exist_ok=True)
    
    def create_backup(self):
        """Create a backup of the database"""
        try:
            if not os.path.exists(self.db_path):
                return False, "Database file not found"
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"users_backup_{timestamp}.db"
            backup_path = os.path.join(self.backup_dir, backup_filename)
            
            shutil.copy2(self.db_path, backup_path)
            
            # Also create a JSON export for additional safety
            json_backup = self.export_to_json()
            if json_backup:
                json_filename = f"users_export_{timestamp}.json"
                json_path = os.path.join(self.backup_dir, json_filename)
                with open(json_path, 'w') as f:
                    json.dump(json_backup, f, indent=2, default=str)
            
            return True, f"Backup created: {backup_filename}"
            
        except Exception as e:
            return False, f"Backup failed: {str(e)}"
    
    def restore_backup(self, backup_filename):
        """Restore database from backup"""
        try:
            backup_path = os.path.join(self.backup_dir, backup_filename)
            if not os.path.exists(backup_path):
                return False, "Backup file not found"
            
            # Create current backup before restore
            current_backup_result = self.create_backup()
            if not current_backup_result[0]:
                return False, "Failed to create current backup before restore"
            
            shutil.copy2(backup_path, self.db_path)
            return True, f"Database restored from {backup_filename}"
            
        except Exception as e:
            return False, f"Restore failed: {str(e)}"
    
    def export_to_json(self):
        """Export all database data to JSON format"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Export users (without passwords for security)
            users_df = pd.read_sql_query("""
                SELECT id, username, email, created_at, last_login 
                FROM users
            """, conn)
            
            # Export user resumes
            resumes_df = pd.read_sql_query("""
                SELECT ur.id, ur.user_id, u.username, ur.filename, 
                       ur.upload_timestamp, ur.is_active,
                       LENGTH(ur.resume_text) as text_length
                FROM user_resumes ur
                JOIN users u ON ur.user_id = u.id
            """, conn)
            
            # Export analysis history
            analysis_df = pd.read_sql_query("""
                SELECT uah.id, uah.user_id, u.username, uah.target_field,
                       uah.ats_score, uah.created_at
                FROM user_analysis_history uah
                JOIN users u ON uah.user_id = u.id
            """, conn)
            
            conn.close()
            
            export_data = {
                'export_timestamp': datetime.now().isoformat(),
                'users': users_df.to_dict('records'),
                'resumes': resumes_df.to_dict('records'),
                'analysis_history': analysis_df.to_dict('records')
            }
            
            return export_data
            
        except Exception as e:
            print(f"Export failed: {e}")
            return None
    
    def get_database_stats(self):
        """Get comprehensive database statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # User statistics
            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM users WHERE last_login IS NOT NULL")
            active_users = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM users WHERE created_at >= date('now', '-7 days')")
            new_users_week = cursor.fetchone()[0]
            
            # Resume statistics
            cursor.execute("SELECT COUNT(*) FROM user_resumes")
            total_resumes = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM user_resumes WHERE is_active = TRUE")
            active_resumes = cursor.fetchone()[0]
            
            cursor.execute("SELECT AVG(LENGTH(resume_text)) FROM user_resumes")
            avg_resume_length = cursor.fetchone()[0] or 0
            
            # Analysis statistics
            cursor.execute("SELECT COUNT(*) FROM user_analysis_history")
            total_analyses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM user_analysis_history WHERE created_at >= date('now', '-7 days')")
            analyses_week = cursor.fetchone()[0]
            
            cursor.execute("SELECT AVG(ats_score) FROM user_analysis_history")
            avg_ats_score = cursor.fetchone()[0] or 0
            
            # Top target fields
            cursor.execute("""
                SELECT target_field, COUNT(*) as count 
                FROM user_analysis_history 
                GROUP BY target_field 
                ORDER BY count DESC 
                LIMIT 5
            """)
            top_fields = cursor.fetchall()
            
            # Database size
            cursor.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
            db_size = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'users': {
                    'total': total_users,
                    'active': active_users,
                    'new_this_week': new_users_week
                },
                'resumes': {
                    'total': total_resumes,
                    'active': active_resumes,
                    'avg_length': int(avg_resume_length)
                },
                'analyses': {
                    'total': total_analyses,
                    'this_week': analyses_week,
                    'avg_ats_score': round(avg_ats_score, 1)
                },
                'top_fields': [{'field': field, 'count': count} for field, count in top_fields],
                'database_size': db_size
            }
            
        except Exception as e:
            print(f"Error getting database stats: {e}")
            return None
    
    def cleanup_old_data(self, days_old=90):
        """Clean up old inactive data"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cutoff_date = datetime.now() - timedelta(days=days_old)
            
            # Delete old inactive resumes
            cursor.execute("""
                DELETE FROM user_resumes 
                WHERE is_active = FALSE AND upload_timestamp < ?
            """, (cutoff_date,))
            old_resumes_deleted = cursor.rowcount
            
            # Delete old analysis history (keep recent ones)
            cursor.execute("""
                DELETE FROM user_analysis_history 
                WHERE created_at < ?
            """, (cutoff_date,))
            old_analyses_deleted = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            return True, f"Cleaned up {old_resumes_deleted} old resumes and {old_analyses_deleted} old analyses"
            
        except Exception as e:
            return False, f"Cleanup failed: {str(e)}"
    
    def get_user_activity_report(self, days=30):
        """Generate user activity report"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # User activity in last N days
            activity_df = pd.read_sql_query(f"""
                SELECT 
                    u.username,
                    u.email,
                    u.created_at,
                    u.last_login,
                    COUNT(DISTINCT ur.id) as total_resumes,
                    COUNT(DISTINCT CASE WHEN ur.is_active = 1 THEN ur.id END) as active_resumes,
                    COUNT(DISTINCT uah.id) as total_analyses,
                    COUNT(DISTINCT CASE WHEN uah.created_at >= date('now', '-{days} days') THEN uah.id END) as recent_analyses,
                    AVG(uah.ats_score) as avg_ats_score
                FROM users u
                LEFT JOIN user_resumes ur ON u.id = ur.user_id
                LEFT JOIN user_analysis_history uah ON u.id = uah.user_id
                GROUP BY u.id, u.username, u.email, u.created_at, u.last_login
                ORDER BY recent_analyses DESC, u.last_login DESC
            """, conn)
            
            conn.close()
            
            return activity_df
            
        except Exception as e:
            print(f"Error generating activity report: {e}")
            return None
    
    def optimize_database(self):
        """Optimize database performance"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Run VACUUM to reclaim space and defragment
            cursor.execute("VACUUM")
            
            # Analyze tables for query optimization
            cursor.execute("ANALYZE")
            
            # Update statistics
            cursor.execute("PRAGMA optimize")
            
            conn.close()
            
            return True, "Database optimized successfully"
            
        except Exception as e:
            return False, f"Optimization failed: {str(e)}"
    
    def verify_database_integrity(self):
        """Check database integrity"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check database integrity
            cursor.execute("PRAGMA integrity_check")
            integrity_result = cursor.fetchone()[0]
            
            # Check foreign key constraints
            cursor.execute("PRAGMA foreign_key_check")
            fk_violations = cursor.fetchall()
            
            conn.close()
            
            if integrity_result == "ok" and not fk_violations:
                return True, "Database integrity verified - all checks passed"
            else:
                issues = []
                if integrity_result != "ok":
                    issues.append(f"Integrity check: {integrity_result}")
                if fk_violations:
                    issues.append(f"Foreign key violations: {len(fk_violations)}")
                return False, f"Database issues found: {'; '.join(issues)}"
                
        except Exception as e:
            return False, f"Integrity check failed: {str(e)}"
    
    def get_backup_list(self):
        """Get list of available backups"""
        try:
            backups = []
            if os.path.exists(self.backup_dir):
                for filename in os.listdir(self.backup_dir):
                    if filename.endswith('.db'):
                        filepath = os.path.join(self.backup_dir, filename)
                        stat = os.stat(filepath)
                        backups.append({
                            'filename': filename,
                            'size': stat.st_size,
                            'created': datetime.fromtimestamp(stat.st_mtime),
                            'type': 'database'
                        })
                    elif filename.endswith('.json'):
                        filepath = os.path.join(self.backup_dir, filename)
                        stat = os.stat(filepath)
                        backups.append({
                            'filename': filename,
                            'size': stat.st_size,
                            'created': datetime.fromtimestamp(stat.st_mtime),
                            'type': 'json_export'
                        })
            
            # Sort by creation date, newest first
            backups.sort(key=lambda x: x['created'], reverse=True)
            return backups
            
        except Exception as e:
            print(f"Error getting backup list: {e}")
            return []
    
    def delete_backup(self, filename):
        """Delete a specific backup file"""
        try:
            backup_path = os.path.join(self.backup_dir, filename)
            if os.path.exists(backup_path):
                os.remove(backup_path)
                return True, f"Backup {filename} deleted successfully"
            else:
                return False, "Backup file not found"
                
        except Exception as e:
            return False, f"Failed to delete backup: {str(e)}"

def init_database_with_migrations():
    """Initialize database with proper migrations"""
    from user_auth import UserAuth
    
    # Initialize the basic database structure
    auth = UserAuth()
    
    # Run any additional migrations here
    conn = sqlite3.connect(auth.db_path)
    cursor = conn.cursor()
    
    # Add indexes for better performance
    try:
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_session ON users(session_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_resumes_user ON user_resumes(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_resumes_active ON user_resumes(user_id, is_active)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_analysis_user ON user_analysis_history(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_analysis_date ON user_analysis_history(created_at)")
        
        conn.commit()
    except Exception as e:
        print(f"Migration warning: {e}")
    
    conn.close()
    return True
