_PROFILE_FIELDS = [
    "name",
    "father_name",
    "email",
    "gender",
    "blood_group",
    "resident_address",
    "area",
    "sub_district",
    "district",
    "mobile_number",
    "date_of_birth",
    "education",
    "profile_image",
]


def calculate_profile_completion(member) -> str:
    completed = sum(1 for field in _PROFILE_FIELDS if getattr(member, field, None))
    percentage = (completed / len(_PROFILE_FIELDS)) * 100
    return f"{percentage:.2f}%"
