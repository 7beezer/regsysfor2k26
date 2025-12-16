"""
Generate formatted registration IDs in XXXX-XXXX-XXXX-XXXX format.
"""
import uuid


def generate_registration_id():
    """
    Generate a registration ID in the format: XXXX-XXXX-XXXX-XXXX
    """
    uuid_str = str(uuid.uuid4()).replace('-', '').upper()
    # Format: XXXX-XXXX-XXXX-XXXX
    return f"{uuid_str[:4]}-{uuid_str[4:8]}-{uuid_str[8:12]}-{uuid_str[12:16]}"


