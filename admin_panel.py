import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from user_auth import UserAuth
from database_manager import DatabaseManager
from session_manager import session_manager

class AdminPanel:
    def __init__(self):
        self.auth = UserAuth()
        self.db_manager = DatabaseManager()
    
    def is_admin(self, user_data):
        """Check if user has admin privileges"""
        return user_data and user_data.get('role') == 'admin'
    
    def render_admin_dashboard(self):
        """Render the main admin dashboard"""
        st.markdown("""
        <div style="text-align:center; margin-bottom:2rem;">
            <h2 style="color:#ff4500; font-size:1.7rem; margin-bottom:.5rem;">🛡️ ADMIN DASHBOARD</h2>
            <p style="color:#ffffff; font-size:.95rem; margin:0;">System administration and user management</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Get database statistics
        db_stats = self.db_manager.get_database_stats()
        
        if db_stats:
            # Overview metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                self.create_admin_metric_card("Total Users", db_stats['users']['total'], color="cyan")
            with col2:
                self.create_admin_metric_card("Active Users", db_stats['users']['active'], color="green")
            with col3:
                self.create_admin_metric_card("Total Analyses", db_stats['analyses']['total'], color="pink")
            with col4:
                self.create_admin_metric_card("DB Size", f"{db_stats['database_size'] // 1024} KB", color="orange")
        
        # Admin tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "👥 User Management", 
            "📊 System Analytics", 
            "💾 Database Management", 
            "🔧 System Maintenance",
            "📈 Activity Monitor"
        ])
        
        with tab1:
            self.render_user_management()
        
        with tab2:
            self.render_system_analytics()
        
        with tab3:
            self.render_database_management()
        
        with tab4:
            self.render_system_maintenance()
        
        with tab5:
            self.render_activity_monitor()
    
    def create_admin_metric_card(self, title, value, color="cyan"):
        """Create admin-specific metric cards"""
        colors = {"cyan":"#00ffff","pink":"#ff00ff","green":"#00ff00","orange":"#ff4500"}
        st.markdown(f"""
        <div class="neon-card" style="border-color:{colors[color]}; text-align:center; min-height:120px; display:flex; flex-direction:column; justify-content:center;">
            <h4 style="color:{colors[color]}; margin-bottom:.6rem; font-size:.85rem; line-height:1.2;">{title}</h4>
            <div style="font-size:1.5rem; font-weight:700; color:#fff; font-family:'JetBrains Mono',monospace; line-height:1.1;">{value}</div>
        </div>
        """, unsafe_allow_html=True)
    
    def render_user_management(self):
        """Render user management interface"""
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("#### 👥 USER MANAGEMENT")
        
        # Get all users
        users = self.auth.get_all_users(include_inactive=True)
        
        if users:
            # Convert to DataFrame for display
            users_df = pd.DataFrame(users)
            users_df['created_at'] = pd.to_datetime(users_df['created_at']).dt.strftime('%Y-%m-%d %H:%M')
            users_df['last_login'] = pd.to_datetime(users_df['last_login']).dt.strftime('%Y-%m-%d %H:%M')
            
            # Display users table
            st.dataframe(
                users_df[['id', 'username', 'email', 'role', 'is_active', 'created_at', 'last_login']], 
                use_container_width=True
            )
            
            # User actions
            col_u1, col_u2, col_u3 = st.columns(3)
            
            with col_u1:
                st.markdown("**User Actions:**")
                user_id_to_modify = st.selectbox(
                    "Select User ID", 
                    options=[u['id'] for u in users],
                    format_func=lambda x: f"ID {x}: {next(u['username'] for u in users if u['id'] == x)}"
                )
            
            with col_u2:
                if st.button("🚫 Deactivate User", type="secondary"):
                    if self.auth.deactivate_user(user_id_to_modify):
                        st.success(f"User {user_id_to_modify} deactivated")
                        st.rerun()
                    else:
                        st.error("Failed to deactivate user")
                
                if st.button("✅ Reactivate User", type="secondary"):
                    if self.auth.reactivate_user(user_id_to_modify):
                        st.success(f"User {user_id_to_modify} reactivated")
                        st.rerun()
                    else:
                        st.error("Failed to reactivate user")
            
            with col_u3:
                st.markdown("**User Statistics:**")
                active_users = sum(1 for u in users if u['is_active'])
                inactive_users = len(users) - active_users
                st.write(f"Active: {active_users}")
                st.write(f"Inactive: {inactive_users}")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def render_system_analytics(self):
        """Render system analytics"""
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("#### 📊 SYSTEM ANALYTICS")
        
        db_stats = self.db_manager.get_database_stats()
        
        if db_stats:
            # User growth chart
            col_a1, col_a2 = st.columns(2)
            
            with col_a1:
                # Top target fields
                if db_stats['top_fields']:
                    fields_df = pd.DataFrame(db_stats['top_fields'])
                    fig1 = px.bar(
                        fields_df, 
                        x='field', 
                        y='count', 
                        title="Most Popular Target Fields",
                        color_discrete_sequence=['#00ffff']
                    )
                    fig1.update_layout(
                        plot_bgcolor='rgba(0,0,0,0)', 
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color='white', 
                        title_font_color='#00ffff',
                        height=300
                    )
                    st.plotly_chart(fig1, use_container_width=True)
            
            with col_a2:
                # System metrics
                st.markdown("**System Metrics:**")
                st.write(f"Average ATS Score: {db_stats['analyses']['avg_ats_score']:.1f}%")
                st.write(f"Average Resume Length: {db_stats['resumes']['avg_length']} chars")
                st.write(f"New Users This Week: {db_stats['users']['new_this_week']}")
                st.write(f"Analyses This Week: {db_stats['analyses']['this_week']}")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def render_database_management(self):
        """Render database management interface"""
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("#### 💾 DATABASE MANAGEMENT")
        
        col_db1, col_db2, col_db3 = st.columns(3)
        
        with col_db1:
            st.markdown("**Backup Operations:**")
            if st.button("📦 Create Backup"):
                success, message = self.db_manager.create_backup()
                if success:
                    st.success(message)
                else:
                    st.error(message)
            
            if st.button("🔍 Verify Integrity"):
                success, message = self.db_manager.verify_database_integrity()
                if success:
                    st.success(message)
                else:
                    st.error(message)
        
        with col_db2:
            st.markdown("**Optimization:**")
            if st.button("⚡ Optimize Database"):
                success, message = self.db_manager.optimize_database()
                if success:
                    st.success(message)
                else:
                    st.error(message)
            
            if st.button("🧹 Cleanup Old Data"):
                success, message = self.db_manager.cleanup_old_data(days_old=90)
                if success:
                    st.success(message)
                else:
                    st.error(message)
        
        with col_db3:
            st.markdown("**Backup Management:**")
            backups = self.db_manager.get_backup_list()
            if backups:
                backup_to_restore = st.selectbox(
                    "Select Backup", 
                    options=[b['filename'] for b in backups[:10]],
                    format_func=lambda x: f"{x} ({next(b['created'].strftime('%Y-%m-%d %H:%M') for b in backups if b['filename'] == x)})"
                )
                
                if st.button("🔄 Restore Backup", type="secondary"):
                    success, message = self.db_manager.restore_backup(backup_to_restore)
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
        
        # Display backup list
        if backups:
            st.markdown("**Available Backups:**")
            backup_df = pd.DataFrame(backups[:10])  # Show last 10 backups
            backup_df['created'] = backup_df['created'].dt.strftime('%Y-%m-%d %H:%M:%S')
            backup_df['size'] = backup_df['size'].apply(lambda x: f"{x//1024} KB")
            st.dataframe(backup_df[['filename', 'type', 'size', 'created']], use_container_width=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def render_system_maintenance(self):
        """Render system maintenance interface"""
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("#### 🔧 SYSTEM MAINTENANCE")
        
        col_m1, col_m2 = st.columns(2)
        
        with col_m1:
            st.markdown("**Session Management:**")
            if st.button("🧹 Cleanup Expired Sessions"):
                cleaned_count = session_manager.cleanup_expired_sessions()
                st.success(f"Cleaned up {cleaned_count} expired session entries")
            
            st.markdown("**System Status:**")
            # Check system health
            import os
            data_dir_exists = os.path.exists('data')
            models_dir_exists = os.path.exists('models')
            
            st.write(f"📁 Data Directory: {'✅' if data_dir_exists else '❌'}")
            st.write(f"🤖 Models Directory: {'✅' if models_dir_exists else '❌'}")
        
        with col_m2:
            st.markdown("**Export Data:**")
            if st.button("📤 Export System Data"):
                export_data = self.db_manager.export_to_json()
                if export_data:
                    st.download_button(
                        "💾 Download Export",
                        data=str(export_data),
                        file_name=f"system_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                    st.success("Export ready for download")
                else:
                    st.error("Export failed")
            
            st.markdown("**Activity Report:**")
            if st.button("📊 Generate Activity Report"):
                activity_report = self.db_manager.get_user_activity_report(days=30)
                if activity_report is not None and len(activity_report) > 0:
                    st.dataframe(activity_report.head(20), use_container_width=True)
                    
                    # Download button for full report
                    csv = activity_report.to_csv(index=False)
                    st.download_button(
                        "📥 Download Full Report",
                        data=csv,
                        file_name=f"activity_report_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("No activity data available")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def render_activity_monitor(self):
        """Render real-time activity monitor"""
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("#### 📈 ACTIVITY MONITOR")
        
        # Get recent activity
        activity_report = self.db_manager.get_user_activity_report(days=7)
        
        if activity_report is not None and len(activity_report) > 0:
            # Recent activity metrics
            col_act1, col_act2, col_act3 = st.columns(3)
            
            with col_act1:
                recent_analyses = activity_report['recent_analyses'].sum()
                st.metric("Analyses (7 days)", recent_analyses)
            
            with col_act2:
                active_users_week = len(activity_report[activity_report['recent_analyses'] > 0])
                st.metric("Active Users (7 days)", active_users_week)
            
            with col_act3:
                avg_score = activity_report['avg_ats_score'].mean()
                st.metric("Avg ATS Score", f"{avg_score:.1f}%" if not pd.isna(avg_score) else "N/A")
            
            # Activity timeline
            if len(activity_report) > 0:
                # Most active users
                top_users = activity_report.nlargest(10, 'recent_analyses')[['username', 'recent_analyses', 'avg_ats_score']]
                
                if len(top_users) > 0:
                    st.markdown("**Most Active Users (Last 7 Days):**")
                    fig = px.bar(
                        top_users, 
                        x='username', 
                        y='recent_analyses',
                        title="User Activity",
                        color='avg_ats_score',
                        color_continuous_scale=['#ff0000', '#ffff00', '#00ff00']
                    )
                    fig.update_layout(
                        plot_bgcolor='rgba(0,0,0,0)', 
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color='white', 
                        title_font_color='#00ffff',
                        height=400
                    )
                    st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No recent activity data available")
        
        st.markdown('</div>', unsafe_allow_html=True)

def render_user_profile_management():
    """Render user profile management for regular users"""
    st.markdown("""
    <div style="text-align:center; margin-bottom:2rem;">
        <h2 style="color:#ff00ff; font-size:1.7rem; margin-bottom:.5rem;">👤 USER PROFILE</h2>
        <p style="color:#ffffff; font-size:.95rem; margin:0;">Manage your account settings and view your statistics</p>
    </div>
    """, unsafe_allow_html=True)
    
    user_data = st.session_state.user_data
    user_id = user_data['id']
    
    # User info card
    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
    st.markdown("#### 📋 ACCOUNT INFORMATION")
    
    col_p1, col_p2 = st.columns(2)
    
    with col_p1:
        st.write(f"**Username:** {user_data['username']}")
        st.write(f"**Email:** {user_data['email']}")
        st.write(f"**Role:** {user_data.get('role', 'user').title()}")
    
    with col_p2:
        # Get user statistics
        from ats_scorer import ATSScorer
        scorer = ATSScorer(user_id=user_id)
        user_stats = scorer.get_user_analysis_stats(user_id)
        
        if user_stats:
            st.write(f"**Total Analyses:** {user_stats['total_analyses']}")
            st.write(f"**Average Score:** {user_stats['avg_ats_score']:.1f}%")
            st.write(f"**Personal Best:** {user_stats['max_ats_score']:.0f}%")
            st.write(f"**Trend:** {user_stats['recent_trend'].title()}")
        else:
            st.write("**No analysis history yet**")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Session information
    session_info = session_manager.get_session_info(user_id)
    
    st.markdown('<div class="neon-card">', unsafe_allow_html=True)
    st.markdown("#### 🔒 SESSION & DATA MANAGEMENT")
    
    col_s1, col_s2, col_s3 = st.columns(3)
    
    with col_s1:
        st.metric("Active Session Keys", session_info.get('active_keys', 0))
        st.metric("Session Data Size", f"{session_info.get('size', 0)} bytes")
    
    with col_s2:
        if st.button("🧹 Clear Session Data"):
            session_manager.clear_user_session_data(user_id)
            st.success("Session data cleared!")
            st.rerun()
        
        if st.button("🔄 Refresh Statistics"):
            st.rerun()
    
    with col_s3:
        # Export user data
        if st.button("📤 Export My Data"):
            auth = UserAuth()
            user_history = auth.get_user_analysis_history(user_id)
            
            if user_history:
                df = pd.DataFrame(user_history)
                csv = df.to_csv(index=False)
                st.download_button(
                    "💾 Download My Analysis History",
                    data=csv,
                    file_name=f"my_analysis_history_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
            else:
                st.info("No analysis history to export")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # User analysis history
    if user_stats and user_stats['total_analyses'] > 0:
        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("#### 📊 YOUR ANALYSIS HISTORY")
        
        auth = UserAuth()
        user_history = auth.get_user_analysis_history(user_id, limit=20)
        
        if user_history:
            df = pd.DataFrame(user_history)
            df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y-%m-%d %H:%M')
            
            # Display recent history
            st.dataframe(
                df[['created_at', 'target_field', 'ats_score']].head(10),
                use_container_width=True
            )
            
            # Score trend chart
            if len(df) > 1:
                fig = px.line(
                    df.head(20), 
                    x='created_at', 
                    y='ats_score',
                    title="Your ATS Score Trend (Last 20 Analyses)",
                    color_discrete_sequence=['#00ffff']
                )
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)', 
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_color='white', 
                    title_font_color='#00ffff',
                    height=300
                )
                st.plotly_chart(fig, use_container_width=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
