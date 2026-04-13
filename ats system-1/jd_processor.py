import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import os
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import re
from text_extractor import TextExtractor
from ats_scorer import ATSScorer
from session_manager import session_manager
import json

class JDProcessor:
    def __init__(self, user_id=None):
        self.user_id = user_id
        self.extractor = TextExtractor()
        
    def process_jd_file(self, uploaded_file, company_name, job_title):
        """Process uploaded job description file"""
        try:
            # Extract text from JD file
            jd_text = self.extractor.extract_text(uploaded_file)
            
            if not jd_text:
                return None, "Failed to extract text from job description file"
            
            # Clean the extracted text
            jd_text = self.extractor.clean_extracted_text(jd_text)
            
            # Extract key information from JD
            jd_analysis = self.analyze_jd_content(jd_text, company_name, job_title)
            
            # Save JD data for user session
            if self.user_id:
                jd_data = {
                    'company_name': company_name,
                    'job_title': job_title,
                    'jd_text': jd_text,
                    'jd_analysis': jd_analysis,
                    'filename': uploaded_file.name,
                    'timestamp': datetime.now().isoformat()
                }
                session_manager.set_user_session_data(self.user_id, 'active_jd', jd_data)
            
            return jd_analysis, "Job description processed successfully"
            
        except Exception as e:
            return None, f"Error processing job description: {str(e)}"
    
    def analyze_jd_content(self, jd_text, company_name, job_title):
        """Analyze job description content to extract key requirements"""
        jd_text_lower = jd_text.lower()
        
        # Extract required skills
        skills = self.extract_skills_from_jd(jd_text)
        
        # Extract experience requirements
        experience_req = self.extract_experience_requirements(jd_text)
        
        # Extract education requirements
        education_req = self.extract_education_requirements(jd_text)
        
        # Extract key responsibilities
        responsibilities = self.extract_responsibilities(jd_text)
        
        # Determine job field based on content
        job_field = self.determine_job_field(jd_text, job_title)
        
        return {
            'company_name': company_name,
            'job_title': job_title,
            'job_field': job_field,
            'required_skills': skills,
            'experience_requirements': experience_req,
            'education_requirements': education_req,
            'key_responsibilities': responsibilities,
            'word_count': len(jd_text.split()),
            'analysis_timestamp': datetime.now().isoformat()
        }
    
    def extract_skills_from_jd(self, jd_text):
        """Extract required skills from job description"""
        jd_text_lower = jd_text.lower()
        
        # Common skill categories and keywords
        skill_patterns = {
            'programming_languages': ['python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift'],
            'frameworks': ['react', 'angular', 'vue', 'django', 'flask', 'spring', 'express', 'laravel'],
            'databases': ['sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'sqlite'],
            'cloud_platforms': ['aws', 'azure', 'gcp', 'google cloud', 'amazon web services'],
            'tools': ['git', 'docker', 'kubernetes', 'jenkins', 'jira', 'confluence'],
            'data_skills': ['excel', 'tableau', 'power bi', 'pandas', 'numpy', 'matplotlib', 'seaborn'],
            'soft_skills': ['communication', 'leadership', 'teamwork', 'problem solving', 'analytical']
        }
        
        found_skills = {}
        for category, skills in skill_patterns.items():
            found_skills[category] = []
            for skill in skills:
                if skill in jd_text_lower:
                    found_skills[category].append(skill)
        
        return found_skills
    
    def extract_experience_requirements(self, jd_text):
        """Extract experience requirements from JD"""
        experience_patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
            r'(\d+)\+?\s*years?\s*(?:of\s*)?(?:relevant\s*)?(?:work\s*)?experience',
            r'minimum\s*(?:of\s*)?(\d+)\s*years?',
            r'at\s*least\s*(\d+)\s*years?'
        ]
        
        for pattern in experience_patterns:
            match = re.search(pattern, jd_text.lower())
            if match:
                return f"{match.group(1)} years"
        
        return "Not specified"
    
    def extract_education_requirements(self, jd_text):
        """Extract education requirements from JD"""
        jd_text_lower = jd_text.lower()
        
        education_levels = []
        if 'bachelor' in jd_text_lower or "bachelor's" in jd_text_lower:
            education_levels.append("Bachelor's degree")
        if 'master' in jd_text_lower or "master's" in jd_text_lower:
            education_levels.append("Master's degree")
        if 'phd' in jd_text_lower or 'doctorate' in jd_text_lower:
            education_levels.append("PhD/Doctorate")
        
        return education_levels if education_levels else ["Not specified"]
    
    def extract_responsibilities(self, jd_text):
        """Extract key responsibilities from JD"""
        lines = jd_text.split('\n')
        responsibilities = []
        
        # Look for bullet points or numbered lists
        for line in lines:
            line = line.strip()
            if (line.startswith('•') or line.startswith('-') or line.startswith('*') or 
                re.match(r'^\d+\.', line)) and len(line.split()) > 3:
                responsibilities.append(line)
        
        return responsibilities[:10]  # Limit to top 10 responsibilities
    
    def determine_job_field(self, jd_text, job_title):
        """Determine job field based on JD content and title"""
        jd_text_lower = jd_text.lower()
        job_title_lower = job_title.lower()
        
        # Field keywords
        field_keywords = {
            'Software Engineering': ['software', 'developer', 'programming', 'coding', 'engineer', 'backend', 'frontend', 'fullstack'],
            'Data Analyst': ['data', 'analyst', 'analytics', 'statistics', 'reporting', 'dashboard', 'visualization'],
            'Consultant': ['consultant', 'consulting', 'strategy', 'advisory', 'client', 'business analyst'],
            'Product Manager': ['product', 'manager', 'roadmap', 'stakeholder', 'requirements'],
            'Marketing': ['marketing', 'campaign', 'brand', 'social media', 'content', 'seo'],
            'Sales': ['sales', 'revenue', 'client acquisition', 'business development', 'account management']
        }
        
        field_scores = {}
        for field, keywords in field_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in job_title_lower:
                    score += 3  # Higher weight for title matches
                if keyword in jd_text_lower:
                    score += 1
            field_scores[field] = score
        
        # Return field with highest score
        if field_scores:
            return max(field_scores, key=field_scores.get)
        else:
            return 'General'
    
    def compare_resume_with_jd(self, resume_text, jd_analysis):
        """Compare resume against job description and generate enhanced ATS score"""
        try:
            # Create custom scorer for JD-based analysis
            scorer = ATSScorer(user_id=self.user_id)
            
            # Get base ATS score using detected job field
            base_score = scorer.calculate_ats_score(resume_text, jd_analysis['job_field'], self.user_id)
            
            # Enhanced scoring based on JD requirements
            jd_specific_score = self.calculate_jd_specific_score(resume_text, jd_analysis)
            
            # Combine scores (70% base ATS + 30% JD-specific)
            final_score = (base_score * 0.7) + (jd_specific_score * 0.3)
            
            # Get detailed breakdown
            detailed_breakdown = scorer.get_detailed_breakdown(resume_text, jd_analysis['job_field'], self.user_id)
            
            # Add JD-specific analysis
            jd_match_analysis = self.analyze_jd_resume_match(resume_text, jd_analysis)
            
            return {
                'final_ats_score': min(100, final_score),
                'base_ats_score': base_score,
                'jd_specific_score': jd_specific_score,
                'detailed_breakdown': detailed_breakdown,
                'jd_match_analysis': jd_match_analysis,
                'recommendations': self.generate_jd_based_recommendations(jd_match_analysis)
            }
            
        except Exception as e:
            st.error(f"Error comparing resume with JD: {str(e)}")
            return None
    
    def calculate_jd_specific_score(self, resume_text, jd_analysis):
        """Calculate JD-specific matching score"""
        resume_lower = resume_text.lower()
        score = 0
        max_score = 100
        
        # Skills matching (40 points)
        skills_score = 0
        total_skills = 0
        for category, skills in jd_analysis['required_skills'].items():
            for skill in skills:
                total_skills += 1
                if skill.lower() in resume_lower:
                    skills_score += 1
        
        if total_skills > 0:
            skills_percentage = (skills_score / total_skills) * 40
            score += skills_percentage
        
        # Experience matching (30 points)
        exp_req = jd_analysis['experience_requirements']
        if exp_req != "Not specified":
            # Simple heuristic: if resume has experience section, give partial credit
            if any(word in resume_lower for word in ['experience', 'work', 'employment', 'career']):
                score += 20  # Partial credit, detailed analysis would need more sophisticated parsing
        
        # Education matching (20 points)
        edu_reqs = jd_analysis['education_requirements']
        if edu_reqs != ["Not specified"]:
            for edu_req in edu_reqs:
                if any(word in resume_lower for word in edu_req.lower().split()):
                    score += 10
                    break
        
        # Responsibilities alignment (10 points)
        responsibilities = jd_analysis['key_responsibilities']
        if responsibilities:
            matched_responsibilities = 0
            for resp in responsibilities:
                # Simple keyword matching for responsibilities
                resp_words = [word for word in resp.lower().split() if len(word) > 3]
                if any(word in resume_lower for word in resp_words[:3]):  # Check first 3 meaningful words
                    matched_responsibilities += 1
            
            if len(responsibilities) > 0:
                resp_score = (matched_responsibilities / len(responsibilities)) * 10
                score += resp_score
        
        return min(100, score)
    
    def analyze_jd_resume_match(self, resume_text, jd_analysis):
        """Analyze specific matches between resume and JD"""
        resume_lower = resume_text.lower()
        
        # Skills analysis
        skills_analysis = {}
        for category, skills in jd_analysis['required_skills'].items():
            matched = []
            missing = []
            for skill in skills:
                if skill.lower() in resume_lower:
                    matched.append(skill)
                else:
                    missing.append(skill)
            
            skills_analysis[category] = {
                'matched': matched,
                'missing': missing,
                'match_rate': len(matched) / len(skills) if skills else 0
            }
        
        # Overall match statistics
        total_required_skills = sum(len(skills) for skills in jd_analysis['required_skills'].values())
        total_matched_skills = sum(len(analysis['matched']) for analysis in skills_analysis.values())
        
        return {
            'skills_analysis': skills_analysis,
            'overall_skill_match_rate': total_matched_skills / total_required_skills if total_required_skills > 0 else 0,
            'experience_match': self.check_experience_match(resume_text, jd_analysis['experience_requirements']),
            'education_match': self.check_education_match(resume_text, jd_analysis['education_requirements'])
        }
    
    def check_experience_match(self, resume_text, exp_requirement):
        """Check if resume meets experience requirements"""
        if exp_requirement == "Not specified":
            return {"status": "not_specified", "details": "No specific experience requirement mentioned"}
        
        # Simple check for experience section presence
        resume_lower = resume_text.lower()
        has_experience = any(word in resume_lower for word in ['experience', 'work', 'employment', 'career'])
        
        return {
            "status": "partial_match" if has_experience else "needs_review",
            "details": f"Resume {'contains' if has_experience else 'may lack'} experience section. Required: {exp_requirement}"
        }
    
    def check_education_match(self, resume_text, edu_requirements):
        """Check if resume meets education requirements"""
        if edu_requirements == ["Not specified"]:
            return {"status": "not_specified", "details": "No specific education requirement mentioned"}
        
        resume_lower = resume_text.lower()
        matched_requirements = []
        
        for req in edu_requirements:
            if any(word in resume_lower for word in req.lower().split()):
                matched_requirements.append(req)
        
        return {
            "status": "match" if matched_requirements else "needs_review",
            "matched": matched_requirements,
            "required": edu_requirements,
            "details": f"Education requirements: {', '.join(edu_requirements)}"
        }
    
    def generate_jd_based_recommendations(self, match_analysis):
        """Generate recommendations based on JD-resume comparison"""
        recommendations = []
        
        # Skills recommendations
        for category, analysis in match_analysis['skills_analysis'].items():
            if analysis['missing'] and analysis['match_rate'] < 0.7:
                missing_skills = ', '.join(analysis['missing'][:5])  # Top 5 missing skills
                recommendations.append({
                    'category': 'Skills Gap',
                    'priority': 'High',
                    'recommendation': f"Consider adding {category} skills: {missing_skills}",
                    'impact': 'Directly matches job requirements'
                })
        
        # Experience recommendations
        exp_match = match_analysis['experience_match']
        if exp_match['status'] == 'needs_review':
            recommendations.append({
                'category': 'Experience',
                'priority': 'High',
                'recommendation': 'Strengthen experience section with relevant work history',
                'impact': 'Critical for meeting job requirements'
            })
        
        # Education recommendations
        edu_match = match_analysis['education_match']
        if edu_match['status'] == 'needs_review':
            recommendations.append({
                'category': 'Education',
                'priority': 'Medium',
                'recommendation': f"Highlight education credentials: {', '.join(edu_match['required'])}",
                'impact': 'Meets formal qualification requirements'
            })
        
        # Overall skill match recommendation
        if match_analysis['overall_skill_match_rate'] < 0.5:
            recommendations.append({
                'category': 'Overall Match',
                'priority': 'High',
                'recommendation': 'Significantly improve skill alignment with job requirements',
                'impact': 'Essential for passing ATS screening'
            })
        
        return recommendations
