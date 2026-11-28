import os
import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


def login(username, password):
    response = requests.post(
        f"{API_BASE_URL}/auth/login",
        json={"username": username, "password": password},
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def get_headers(token):
    return {"Authorization": f"Bearer {token}"}


def get_staff_profile(token):
    response = requests.get(
        f"{API_BASE_URL}/staff/me",
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def get_dashboard(token):
    response = requests.get(
        f"{API_BASE_URL}/dashboard",
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def create_request(token, data):
    response = requests.post(
        f"{API_BASE_URL}/requests/",
        json=data,
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def get_requests(token):
    response = requests.get(
        f"{API_BASE_URL}/requests/",
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def get_request(token, request_id):
    response = requests.get(
        f"{API_BASE_URL}/requests/{request_id}",
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def add_request_note(token, request_id, note):
    response = requests.post(
        f"{API_BASE_URL}/requests/{request_id}/notes",
        json={"note": note},
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def get_request_notes(token, request_id):
    response = requests.get(
        f"{API_BASE_URL}/requests/{request_id}/notes",
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def submit_decision(token, request_id, expected_version, decision, remarks):
    response = requests.post(
        f"{API_BASE_URL}/requests/{request_id}/decision",
        json={
            "expected_version": expected_version,
            "decision": decision,
            "remarks": remarks
        },
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def execute_request(token, request_id, expected_version):
    response = requests.post(
        f"{API_BASE_URL}/requests/{request_id}/execute",
        json={"expected_version": expected_version},
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def generate_ai_draft(token, request_id):
    response = requests.post(
        f"{API_BASE_URL}/assistant/draft",
        json={"request_id": request_id},
        headers=get_headers(token),
        timeout=30
    )
    response.raise_for_status()
    return response.json()


def get_request_drafts(token, request_id):
    response = requests.get(
        f"{API_BASE_URL}/requests/{request_id}/drafts",
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def submit_draft_approval(
    token,
    run_id,
    expected_version,
    decision,
    remarks,
    edited_summary=None,
    edited_answer=None
):
    payload = {
        "expected_version": expected_version,
        "decision": decision,
        "remarks": remarks,
    }
    if edited_summary is not None:
        payload["edited_summary"] = edited_summary
    if edited_answer is not None:
        payload["edited_answer"] = edited_answer

    response = requests.post(
        f"{API_BASE_URL}/approvals/{run_id}/decision",
        json=payload,
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def get_request_audit_logs(token, request_id):
    response = requests.get(
        f"{API_BASE_URL}/requests/{request_id}/audit",
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def get_knowledge_documents(token):
    response = requests.get(
        f"{API_BASE_URL}/knowledge/documents",
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def search_knowledge(token, query, service_type=None, limit=4):
    params = {"q": query, "limit": limit}
    if service_type:
        params["service_type"] = service_type
    response = requests.get(
        f"{API_BASE_URL}/knowledge/search",
        params=params,
        headers=get_headers(token),
        timeout=15
    )
    response.raise_for_status()
    return response.json()
