from django.db import models

class ProfessionChoices(models.TextChoices):
    # IT Segment
    SOFTWARE_ENGINEER = "software_engineer", "Software Engineer"
    FULL_STACK_DEVELOPER = "full_stack_developer", "Full Stack Developer"
    DATA_SCIENTIST = "data_scientist", "Data Scientist"
    DEVOPS_ENGINEER = "devops_engineer", "DevOps Engineer"

    # Medical Segment
    DOCTOR = "doctor", "Doctor"
    NURSE = "nurse", "Nurse"
    PHARMACIST = "pharmacist", "Pharmacist"
    SURGEON = "surgeon", "Surgeon"

    # Education Segment
    TEACHER = "teacher", "Teacher"
    PROFESSOR = "professor", "Professor"
    LECTURER = "lecturer", "Lecturer"
    RESEARCHER = "researcher", "Researcher"

    # Business Segment
    ENTREPRENEUR = "entrepreneur", "Entrepreneur"
    ACCOUNTANT = "accountant", "Accountant"
    MARKETING_MANAGER = "marketing_manager", "Marketing Manager"
    SALES_EXECUTIVE = "sales_executive", "Sales Executive"

    # Engineering Segment
    CIVIL_ENGINEER = "civil_engineer", "Civil Engineer"
    MECHANICAL_ENGINEER = "mechanical_engineer", "Mechanical Engineer"
    ELECTRICAL_ENGINEER = "electrical_engineer", "Electrical Engineer"

    # Government & Service
    GOVERNMENT_OFFICER = "government_officer", "Government Officer"
    POLICE = "police", "Police Officer"
    MILITARY = "military", "Military Personnel"

    # Creative Segment
    DESIGNER = "designer", "Designer"
    WRITER = "writer", "Writer"
    CONTENT_CREATOR = "content_creator", "Content Creator"
    PHOTOGRAPHER = "photographer", "Photographer"

    # Others
    STUDENT = "student", "Student"
    FREELANCER = "freelancer", "Freelancer"
    UNEMPLOYED = "unemployed", "Unemployed"
    
    


    
class TanenntGuaranteesPersonType(models.TextChoices):
  NATURAL = "natural" ,"Natural",
  ORGANIATION ='organization' , "Organizarion",
  LEGAL_ENTITY = 'legal entity', "Legal Entity"