import os
import logging
from supabase import create_client, Client

logger = logging.getLogger(__name__)

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_ANON_KEY")
supabase: Client = create_client(url, key) if url and key else None

if not supabase:
    logger.warning("Supabase client not initialized - missing SUPABASE_URL or SUPABASE_ANON_KEY")

def get_supabase_client() -> Client:
    return supabase

# --- Supabase CRUD operations for Group Portal ---

def create_group(group_name: str, project_title: str, class_id: str = None) -> dict:
    if not supabase:
        logger.error("Supabase client not initialized. Cannot create group.")
        return None
    try:
        group_data = {
            "group_name": group_name,
            "project_title": project_title
        }
        if class_id:
            group_data["class_id"] = class_id

        response = supabase.table('groups').insert(group_data).execute()
        logger.info(f"Group created: {response.data[0]['id'] if response.data else 'unknown'}")
        return response.data[0]
    except Exception as e:
        logger.error(f"Error creating group '{group_name}': {e}", exc_info=True)
        return None

def add_group_member(group_id: str, member_name: str, student_id: str = None) -> dict:
    if not supabase:
        logger.error("Supabase client not initialized. Cannot add group member.")
        return None
    try:
        member_data = {
            "group_id": group_id,
            "member_name": member_name
        }
        if student_id:
            member_data["student_id"] = student_id
        
        response = supabase.table('group_members').insert(member_data).execute()
        logger.info(f"Member '{member_name}' (student ID: {student_id}) added to group {group_id}")
        return response.data[0]
    except Exception as e:
        logger.error(f"Error adding member '{member_name}' to group {group_id}: {e}", exc_info=True)
        return None

def add_group_document(group_id: str, document_title: str, file_path: str) -> dict:
    if not supabase:
        logger.error("Supabase client not initialized. Cannot add group document.")
        return None
    try:
        response = supabase.table('group_documents').insert({
            "group_id": group_id,
            "document_title": document_title,
            "file_path": file_path
        }).execute()
        logger.info(f"Document '{document_title}' added to group {group_id}")
        return response.data[0]
    except Exception as e:
        logger.error(f"Error adding document to group {group_id}: {e}", exc_info=True)
        return None

def get_groups() -> list:
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get groups.")
        return []
    try:
        response = supabase.table('groups').select('*').eq('is_active', True).execute()
        groups = response.data if response.data else []

        # Enrich each group with member data
        for group in groups:
            group_id = group.get('id')
            if group_id:
                # Get members with all their fields (including existing member_name)
                members_response = supabase.table('group_members').select('*').eq('group_id', group_id).execute()
                members = members_response.data if members_response.data else []

                # Enrich members with student information
                enriched_members = []
                for member in members:
                    student_id = member.get('student_id')
                    if student_id:
                        # Try to enrich with student data
                        student_response = supabase.table('students').select('id, first_name, last_name, email, campus_id').eq('id', student_id).execute()
                        if student_response.data:
                            student = student_response.data[0]
                            member['first_name'] = student.get('first_name', '')
                            member['last_name'] = student.get('last_name', '')
                            member['member_name'] = f"{student.get('first_name', '')} {student.get('last_name', '')}".strip()
                            member['email'] = student.get('email', '')
                            member['campus_id'] = student.get('campus_id', '')
                    # If no student data, keep existing member_name field from group_members table
                    enriched_members.append(member)

                group['group_members'] = enriched_members
            else:
                group['group_members'] = []

        logger.info(f"Retrieved {len(groups)} groups with enriched member data")
        return groups
    except Exception as e:
        logger.error(f"Error getting groups: {e}", exc_info=True)
        return []

def get_group_details(group_id: str) -> dict:
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get group details.")
        return None
    try:
        group_response = supabase.table('groups').select('*').eq('id', group_id).execute()
        group_data = group_response.data[0] if group_response.data else None

        if group_data:
            members_response = supabase.table('group_members').select('*').eq('group_id', group_id).execute()
            documents_response = supabase.table('group_documents').select('*').eq('group_id', group_id).execute()
            group_data['members'] = members_response.data
            group_data['documents'] = documents_response.data
            logger.info(f"Retrieved group {group_id} with {len(members_response.data)} members and {len(documents_response.data)} documents")
        return group_data
    except Exception as e:
        logger.error(f"Error getting group details for {group_id}: {e}", exc_info=True)
        return None

def delete_group(group_id: str) -> bool:
    if not supabase:
        logger.error("Supabase client not initialized. Cannot delete group.")
        return False
    try:
        # Delete associated documents first
        supabase.table('group_documents').delete().eq('group_id', group_id).execute()
        # Delete associated members
        supabase.table('group_members').delete().eq('group_id', group_id).execute()
        # Delete the group itself
        response = supabase.table('groups').delete().eq('id', group_id).execute()
        logger.info(f"Group {group_id} deleted successfully")
        return len(response.data) > 0
    except Exception as e:
        logger.error(f"Error deleting group {group_id}: {e}", exc_info=True)
        return False

# --- Project Stages & Tracking Functions ---

def get_project_stages(group_id: str) -> list:
    """Fetch all project stages for a group"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get project stages.")
        return []
    try:
        response = supabase.table('project_stages').select('*').eq('group_id', group_id).order('stage_number', desc=False).execute()
        logger.info(f"Retrieved {len(response.data)} stages for group {group_id}")
        return response.data
    except Exception as e:
        logger.error(f"Error getting project stages for group {group_id}: {e}", exc_info=True)
        return []

def update_stage_status(stage_id: str, status: str, grade: float = None, feedback: str = None) -> bool:
    """Update project stage status, grade, and feedback"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot update stage.")
        return False
    try:
        update_data = {"status": status, "updated_at": "NOW()"}
        if grade is not None:
            update_data["grade"] = grade
        if feedback is not None:
            update_data["feedback"] = feedback

        response = supabase.table('project_stages').update(update_data).eq('id', stage_id).execute()
        logger.info(f"Stage {stage_id} updated with status: {status}")
        return len(response.data) > 0
    except Exception as e:
        error_msg = str(e)
        # Handle missing columns in project_stages table
        if "status" in error_msg and "does not exist" in error_msg:
            logger.warning(f"project_stages table missing 'status' column. This needs to be added in Supabase.")
        elif "project_stages" in error_msg:
            logger.warning(f"project_stages table schema issue: {error_msg[:100]}")
        else:
            logger.error(f"Error updating stage {stage_id}: {e}", exc_info=True)
        return False

def get_project_models(group_id: str) -> list:
    """Fetch all trained models for a group's Model Training stage"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get project models.")
        return []
    try:
        response = supabase.table('project_models').select('*').eq('group_id', group_id).order('created_at', desc=True).execute()
        logger.info(f"Retrieved {len(response.data)} models for group {group_id}")
        return response.data
    except Exception as e:
        logger.error(f"Error getting project models for group {group_id}: {e}", exc_info=True)
        return []

def add_project_model(group_id: str, model_name: str, model_type: str, metrics: dict) -> dict:
    """Add a trained model result to the database"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot add project model.")
        return None
    try:
        model_data = {
            "group_id": group_id,
            "model_name": model_name,
            "model_type": model_type,
            **metrics  # Unpack metrics dict (accuracy, precision, recall, f1_score, etc.)
        }
        response = supabase.table('project_models').insert(model_data).execute()
        logger.info(f"Model '{model_name}' added for group {group_id}")
        return response.data[0] if response.data else None
    except Exception as e:
        error_msg = str(e)
        # Handle missing table gracefully
        if "project_models" in error_msg and "does not exist" in error_msg:
            logger.warning(f"project_models table does not exist. This table needs to be created in Supabase.")
        else:
            logger.error(f"Error adding model '{model_name}' for group {group_id}: {e}", exc_info=True)
        return None

def get_stage_documents(group_id: str, stage_id: str = None) -> list:
    """Fetch documents for a specific stage or all stages if stage_id is None"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get stage documents.")
        return []
    try:
        query = supabase.table('stage_documents').select('*').eq('group_id', group_id)
        if stage_id:
            query = query.eq('stage_id', stage_id)
        response = query.order('created_at', desc=True).execute()
        logger.info(f"Retrieved {len(response.data)} stage documents for group {group_id}")
        return response.data
    except Exception as e:
        logger.error(f"Error getting stage documents for group {group_id}: {e}", exc_info=True)
        return []

def add_stage_document(group_id: str, stage_id: str, document_title: str, document_type: str, file_path: str, file_size: int = None, uploaded_by: str = None) -> dict:
    """Add a document to a specific project stage"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot add stage document.")
        return None
    try:
        doc_data = {
            "group_id": group_id,
            "stage_id": stage_id,
            "document_title": document_title,
            "document_type": document_type,
            "file_path": file_path
        }
        if file_size:
            doc_data["file_size"] = file_size
        if uploaded_by:
            doc_data["uploaded_by"] = uploaded_by

        response = supabase.table('stage_documents').insert(doc_data).execute()
        logger.info(f"Stage document '{document_title}' added for stage {stage_id}")
        return response.data[0] if response.data else None
    except Exception as e:
        logger.error(f"Error adding stage document '{document_title}': {e}", exc_info=True)
        return None

def update_group_project_info(group_id: str, problem_statement: str = None, dataset_source: str = None,
                             dataset_size: int = None, title: str = None, description: str = None,
                             objectives: str = None, methodology: str = None) -> bool:
    """Update group's project information"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot update group project info.")
        return False
    try:
        update_data = {}
        if problem_statement:
            update_data["problem_statement"] = problem_statement
        if dataset_source:
            update_data["dataset_source"] = dataset_source
        if dataset_size:
            update_data["dataset_size"] = dataset_size
        if title is not None:
            update_data["project_title"] = title
        if description is not None:
            update_data["project_description"] = description
        if objectives is not None:
            update_data["project_objectives"] = objectives
        if methodology is not None:
            update_data["project_methodology"] = methodology

        response = supabase.table('groups').update(update_data).eq('id', group_id).execute()
        logger.info(f"Project info updated for group {group_id}: {update_data}")
        return len(response.data) > 0
    except Exception as e:
        logger.error(f"Error updating group project info for {group_id}: {e}", exc_info=True)
        return False

# --- Student Authentication Functions ---

def create_student(email: str, full_name: str, password_hash: str, student_number: str = None) -> dict:
    """Create a new student account"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot create student.")
        return None
    try:
        student_data = {
            "email": email,
            "full_name": full_name,
            "password_hash": password_hash
        }
        if student_number:
            student_data["student_number"] = student_number

        response = supabase.table('students').insert(student_data).execute()
        logger.info(f"Student account created for {email}")
        return response.data[0] if response.data else None
    except Exception as e:
        logger.error(f"Error creating student account for {email}: {e}", exc_info=True)
        return None

def get_student_by_email(email: str) -> dict:
    """Fetch student by email"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get student.")
        return None
    try:
        response = supabase.table('students').select('*').eq('email', email).execute()
        student = response.data[0] if response.data else None
        if student:
            logger.info(f"Retrieved student record for {email}")
        return student
    except Exception as e:
        logger.error(f"Error getting student by email {email}: {e}", exc_info=True)
        return None

def get_student_by_id(student_id: str) -> dict:
    """Fetch student by ID with group info"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get student.")
        return None
    try:
        response = supabase.table('students').select('*').eq('id', student_id).execute()
        student = response.data[0] if response.data else None
        if student:
            logger.info(f"Retrieved student record for ID {student_id}")
        return student
    except Exception as e:
        logger.error(f"Error getting student by ID {student_id}: {e}", exc_info=True)
        return None

def assign_student_to_group(group_id: str, student_id: str) -> bool:
    """Assign a student to a group. A student can only be in one group."""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot assign student to group.")
        return False
    try:
        # Get current student info to check if already in a group, and fetch name for group_members table
        response = supabase.table('students').select('group_id, first_name, last_name, campus_id').eq('id', student_id).execute()

        if response.data and len(response.data) > 0:
            # Query returns a list, so get the first (and should be only) result
            student_data = response.data[0]
            logger.info(f"Found student {student_id}: {student_data.get('first_name')} {student_data.get('last_name')}, current group_id={student_data.get('group_id')}")

            if student_data.get('group_id') is not None:
                logger.warning(f"Student {student_id} is already in a group {student_data.get('group_id')}. Cannot assign to multiple groups.")
                return False

            # Assign student to group in the students table
            update_result = supabase.table('students').update({'group_id': group_id}).eq('id', student_id).execute()
            logger.info(f"Student {student_id} group_id update result: {update_result}")
            logger.info(f"Student {student_id} group_id updated to {group_id}")

            # Add to group_members table for consistency and display purposes
            member_name = f"{student_data.get('first_name', '')} {student_data.get('last_name', '')}".strip()
            if not member_name: # Fallback if first/last name not available
                member_name = student_data.get('campus_id', student_id)

            logger.info(f"Adding {member_name} to group_members for group {group_id}")
            # The add_group_member function already exists and will handle inserting into group_members
            add_group_member(group_id, member_name, student_id=student_id)

            logger.info(f"Student {student_id} assigned to group {group_id}")
            return True
        else:
            logger.warning(f"Student {student_id} not found. Cannot assign to group {group_id}.")
            return False
    except Exception as e:
        logger.error(f"Error assigning student {student_id} to group {group_id}: {e}", exc_info=True)
        return False

def get_student_group(student_id: str) -> dict:
    """Get full group details for a student"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get student group.")
        return None
    try:
        # Get student's group
        student = get_student_by_id(student_id)
        if not student or not student.get('group_id'):
            logger.info(f"Student {student_id} is not assigned to any group")
            return None

        group_id = student['group_id']
        # Get full group details with members, stages, and submissions
        group_response = supabase.table('groups').select('*').eq('id', group_id).execute()
        group = group_response.data[0] if group_response.data else None

        if group:
            # Get members
            members_response = supabase.table('group_assignments').select('students(id, email, full_name, student_number)').eq('group_id', group_id).execute()
            group['members'] = [m['students'] for m in members_response.data if m['students']]

            # Get stages
            stages_response = supabase.table('project_stages').select('*').eq('group_id', group_id).order('stage_number', desc=False).execute()
            group['stages'] = stages_response.data

            # Get submissions
            submissions_response = supabase.table('submissions').select('*').eq('group_id', group_id).execute()
            group['submissions'] = submissions_response.data

            logger.info(f"Retrieved group {group_id} for student {student_id}")
        return group
    except Exception as e:
        logger.error(f"Error getting student group for {student_id}: {e}", exc_info=True)
        return None

# --- Submission Functions ---

def submit_stage_work(group_id: str, stage_id: str, student_id: str, content: str = None, file_path: str = None, file_name: str = None) -> dict:
    """Submit work for a project stage"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot submit stage work.")
        return None
    try:
        submission_data = {
            "group_id": group_id,
            "stage_id": stage_id,
            "submitted_by": student_id
        }
        if content:
            submission_data["submission_content"] = content
        if file_path:
            submission_data["file_path"] = file_path
        if file_name:
            submission_data["file_name"] = file_name

        # Try to update if submission exists, otherwise insert
        existing = supabase.table('submissions').select('id').eq('group_id', group_id).eq('stage_id', stage_id).execute()

        if existing.data:
            # Update existing submission
            submission_id = existing.data[0]['id']
            supabase.table('submissions').update(submission_data).eq('id', submission_id).execute()

            # Add to history
            history_data = {
                "submission_id": submission_id,
                "submission_content": content,
                "file_path": file_path,
                "submitted_by": student_id
            }
            supabase.table('submission_history').insert(history_data).execute()
            response = supabase.table('submissions').select('*').eq('id', submission_id).execute()
        else:
            # Create new submission
            response = supabase.table('submissions').insert(submission_data).execute()

        logger.info(f"Stage work submitted for group {group_id}, stage {stage_id}")
        return response.data[0] if response.data else None
    except Exception as e:
        logger.error(f"Error submitting stage work: {e}", exc_info=True)
        return None

def get_group_submissions(group_id: str) -> list:
    """Get all submissions for a group"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get submissions.")
        return []
    try:
        response = supabase.table('submissions').select('*').eq('group_id', group_id).execute()
        logger.info(f"Retrieved {len(response.data)} submissions for group {group_id}")
        return response.data
    except Exception as e:
        logger.error(f"Error getting submissions for group {group_id}: {e}", exc_info=True)
        return []

def get_submission_by_stage(group_id: str, stage_id: str) -> dict:
    """Get submission for a specific stage"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get submission.")
        return None
    try:
        response = supabase.table('submissions').select('*').eq('group_id', group_id).eq('stage_id', stage_id).execute()
        submission = response.data[0] if response.data else None
        if submission:
            logger.info(f"Retrieved submission for group {group_id}, stage {stage_id}")
        return submission
    except Exception as e:
        logger.error(f"Error getting submission: {e}", exc_info=True)
        return None

def update_student_last_login(student_id: str) -> bool:
    """Update last login timestamp for student"""
    if not supabase:
        logger.error("Supabase client not initialized.")
        return False
    try:
        supabase.table('students').update({"last_login": "NOW()"}).eq('id', student_id).execute()
        logger.info(f"Updated last login for student {student_id}")
        return True
    except Exception as e:
        logger.error(f"Error updating last login for student {student_id}: {e}", exc_info=True)
        return False

# --- Group Authentication Functions ---

def update_group_credentials(group_id: str, username: str, password_hash: str) -> bool:
    """Update group credentials (username and password hash)"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot update group credentials.")
        return False
    try:
        response = supabase.table('groups').update({
            "username": username,
            "password_hash": password_hash
        }).eq('id', group_id).execute()
        logger.info(f"Group credentials updated for {username}")
        return len(response.data) > 0
    except Exception as e:
        logger.error(f"Error updating group credentials: {e}", exc_info=True)
        return False

def get_group_by_username(username: str) -> dict:
    """Fetch group by username (only active groups)"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get group.")
        return None
    try:
        response = supabase.table('groups').select('*').eq('username', username).eq('is_active', True).execute()
        group = response.data[0] if response.data else None
        if group:
            logger.info(f"Retrieved group for username: {username}")
        return group
    except Exception as e:
        logger.error(f"Error getting group by username {username}: {e}", exc_info=True)
        return None

def update_group_last_login(group_id: str) -> bool:
    """Update last login timestamp for group"""
    if not supabase:
        logger.error("Supabase client not initialized.")
        return False
    try:
        supabase.table('groups').update({"last_login": "NOW()"}).eq('id', group_id).execute()
        logger.info(f"Updated last login for group {group_id}")
        return True
    except Exception as e:
        logger.error(f"Error updating last login for group {group_id}: {e}", exc_info=True)
        return False

def get_group_with_submissions(group_id: str) -> dict:
    """Get group details with all submissions and feedback"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get group.")
        return None
    try:
        # Get group
        group_response = supabase.table('groups').select('*').eq('id', group_id).execute()
        group = group_response.data[0] if group_response.data else None

        if group:
            # Get members with all their fields (including existing member_name)
            members_response = supabase.table('group_members').select('*').eq('group_id', group_id).execute()
            members = members_response.data if members_response.data else []

            # Enrich members with student information
            enriched_members = []
            for member in members:
                student_id = member.get('student_id')
                if student_id:
                    # Try to enrich with student data
                    student_response = supabase.table('students').select('id, first_name, last_name, email, campus_id').eq('id', student_id).execute()
                    if student_response.data:
                        student = student_response.data[0]
                        member['first_name'] = student.get('first_name', '')
                        member['last_name'] = student.get('last_name', '')
                        member['member_name'] = f"{student.get('first_name', '')} {student.get('last_name', '')}".strip()
                        member['email'] = student.get('email', '')
                        member['campus_id'] = student.get('campus_id', '')
                # If no student data, keep existing member_name field from group_members table
                enriched_members.append(member)

            group['members'] = enriched_members

            # Get submissions
            submissions_response = supabase.table('group_submissions').select('*').eq('group_id', group_id).order('stage_number', desc=False).execute()
            group['submissions'] = submissions_response.data

            # Get feedback
            feedback_response = supabase.table('group_feedback').select('*').eq('group_id', group_id).execute()
            group['feedback'] = {fb['stage_number']: fb for fb in feedback_response.data}

            logger.info(f"Retrieved group {group_id} with {len(group['members'])} members, submissions and feedback")
        return group
    except Exception as e:
        logger.error(f"Error getting group with submissions: {e}", exc_info=True)
        return None

def submit_group_stage_work(group_id: str, stage_number: int, content: str = None, file_path: str = None, file_name: str = None) -> dict:
    """Submit work for a group stage"""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot submit stage work.")
        return None
    try:
        submission_data = {
            "group_id": group_id,
            "stage_number": stage_number
        }
        if content:
            submission_data["submission_content"] = content
        if file_path:
            submission_data["file_path"] = file_path
        if file_name:
            submission_data["file_name"] = file_name

        # Check if submission exists
        existing = supabase.table('group_submissions').select('id').eq('group_id', group_id).eq('stage_number', stage_number).execute()

        if existing.data:
            # Update existing
            response = supabase.table('group_submissions').update(submission_data).eq('id', existing.data[0]['id']).execute()
        else:
            # Create new
            response = supabase.table('group_submissions').insert(submission_data).execute()

        logger.info(f"Stage {stage_number} submission created/updated for group {group_id}")
        return response.data[0] if response.data else None
    except Exception as e:
        logger.error(f"Error submitting stage work: {e}", exc_info=True)
        return None

def get_group_feedback(group_id: str, stage_number: int) -> dict:
    """Get feedback for a specific stage"""
    if not supabase:
        logger.error("Supabase client not initialized.")
        return None
    try:
        response = supabase.table('group_feedback').select('*').eq('group_id', group_id).eq('stage_number', stage_number).execute()
        feedback = response.data[0] if response.data else None
        logger.info(f"Retrieved feedback for group {group_id}, stage {stage_number}")
        return feedback
    except Exception as e:
        logger.error(f"Error getting feedback: {e}", exc_info=True)
        return None

# --- Class and Student Management Functions ---

def get_class_by_code_section(course_code: str, section: str) -> dict:
    """Get a class by course code and section."""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get class.")
        return None
    try:
        response = supabase.table('classes').select('*').eq('course_code', course_code).eq('section', section).execute()
        logger.debug(f"DEBUG: Query returned {len(response.data)} results")
        result = response.data[0] if response.data else None
        logger.debug(f"DEBUG: Returning first result: {result}")
        return result
    except Exception as e:
        logger.error(f"Error getting class by code/section {course_code}/{section}: {e}", exc_info=True)
        return None

def get_students_by_class(class_id: str) -> list:
    """Get all students in a class."""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get students.")
        return []
    try:
        response = supabase.table('students').select('*').eq('class_id', class_id).execute()
        logger.info(f"Retrieved {len(response.data)} students for class {class_id}")
        return response.data
    except Exception as e:
        logger.error(f"Error getting students for class {class_id}: {e}", exc_info=True)
        return []

def get_ungrouped_students(class_id: str) -> list:
    """Get students without a group in a class."""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get ungrouped students.")
        return []
    try:
        response = supabase.table('students').select('*').eq('class_id', class_id).is_('group_id', 'null').execute()
        logger.info(f"Retrieved {len(response.data)} ungrouped students for class {class_id}")
        return response.data
    except Exception as e:
        logger.error(f"Error getting ungrouped students for class {class_id}: {e}", exc_info=True)
        return []

def get_grouped_students(class_id: str) -> list:
    """Get students in groups with their group information."""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get grouped students.")
        return []
    try:
        # Get all students in the class
        logger.info(f"[GROUPED] Fetching all students for class {class_id}")
        response = supabase.table('students').select('*').eq('class_id', class_id).execute()
        logger.info(f"[GROUPED] Got {len(response.data)} total students")

        # Filter for students with a group_id (not None)
        students = [s for s in response.data if s.get('group_id') is not None]
        logger.debug(f"Filtered to {len(students)} students with group_id")

        if not students:
            logger.info(f"[GROUPED] No grouped students found for class {class_id}")
            return []

        # Get unique group IDs from the filtered students
        unique_group_ids = list(set([s['group_id'] for s in students if s.get('group_id')]))
        logger.debug(f"Found {len(unique_group_ids)} unique groups")

        # Fetch all group information at once (more efficient than per-student queries)
        groups_map = {}
        try:
            # Query groups by their IDs using in() filter
            # Note: Supabase doesn't have a direct "in" operator, so we fetch one at a time
            # but we cache the results to avoid duplicate queries
            for group_id in unique_group_ids:
                group_response = supabase.table('groups').select('id, group_name, username').eq('id', group_id).execute()
                if group_response and group_response.data:
                    groups_map[group_id] = group_response.data[0]
            logger.debug(f"Successfully fetched {len(groups_map)} group records")
        except Exception as e:
            logger.error(f"Error fetching group information: {e}")

        # Enrich students with their group information
        for student in students:
            group_id = student.get('group_id')
            if group_id in groups_map:
                group = groups_map[group_id]
                student['group_name'] = group.get('group_name', 'Unknown Group')
                student['group_username'] = group.get('username')
            else:
                student['group_name'] = 'Unknown Group'
                student['group_username'] = None

        logger.info(f"[GROUPED] Retrieved {len(students)} grouped students for class {class_id}")
        return students
    except Exception as e:
        logger.error(f"[GROUPED] Error getting grouped students for class {class_id}: {e}", exc_info=True)
        return []

def get_student_by_campus_id(campus_id: str) -> dict:
    """Get a student by campus ID."""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get student.")
        return None
    try:
        response = supabase.table('students').select('*').eq('campus_id', campus_id).execute()
        student = response.data[0] if response.data else None
        if student:
            logger.info(f"Retrieved student with campus ID: {campus_id}")
        return student
    except Exception as e:
        logger.error(f"Error getting student by campus ID {campus_id}: {e}", exc_info=True)
        return None

def get_group_members(group_id: str) -> list:
    """Get all members of a group."""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get group members.")
        return []
    try:
        response = supabase.table('group_members').select('*').eq('group_id', group_id).execute()
        logger.info(f"Retrieved {len(response.data)} members for group {group_id}")
        return response.data
    except Exception as e:
        logger.error(f"Error getting group members for {group_id}: {e}", exc_info=True)
        return []

def unassign_student_from_group(student_id: str) -> bool:
    """Unassign a student from their group."""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot unassign student.")
        return False
    try:
        response = supabase.table('students').update({'group_id': None}).eq('id', student_id).execute()
        logger.info(f"Student {student_id} unassigned from group")
        return True
    except Exception as e:
        logger.error(f"Error unassigning student {student_id}: {e}", exc_info=True)
        return False

def upload_submission_file(file_path: str, file_name: str) -> str:
    """Upload a submission file to storage."""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot upload file.")
        return None
    try:
        with open(file_path, 'rb') as f:
            response = supabase.storage.from_('submissions').upload(file_name, f)
        logger.info(f"File uploaded: {file_name}")
        return file_name
    except Exception as e:
        logger.error(f"Error uploading file {file_name}: {e}", exc_info=True)
        return None

def get_submission_file_url(file_name: str) -> str:
    """Get the URL for a submission file."""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot get file URL.")
        return None
    try:
        url = supabase.storage.from_('submissions').get_public_url(file_name)
        logger.info(f"Retrieved URL for file: {file_name}")
        return url
    except Exception as e:
        logger.error(f"Error getting URL for file {file_name}: {e}", exc_info=True)
        return None

def delete_submission_file(file_name: str) -> bool:
    """Delete a submission file from storage."""
    if not supabase:
        logger.error("Supabase client not initialized. Cannot delete file.")
        return False
    try:
        supabase.storage.from_('submissions').remove([file_name])
        logger.info(f"File deleted: {file_name}")
        return True
    except Exception as e:
        logger.error(f"Error deleting file {file_name}: {e}", exc_info=True)
        return False
