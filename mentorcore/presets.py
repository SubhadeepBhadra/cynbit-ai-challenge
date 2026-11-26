"""
Curated Real-World Pull Request Presets for Cynbit MentorCore.
Includes typical intern submission scenarios and production benchmarks.
"""

from typing import Dict, Any

PRESETS: Dict[str, Dict[str, Any]] = {
    "bitelevate_intern_payment_pr": {
        "title": "PR #142: Add Stripe webhook handler & user account query",
        "author": "Aarav Sharma (BitElevate Batch #4)",
        "language": "python",
        "description": "Typical junior submission during the 60-day remote internship: functional, but riddled with security & production anti-patterns.",
        "code": '''import os
import sqlite3

# API Config
STRIPE_SECRET_KEY = "sk_test_51Mz92BKu8182938491823901"

def handle_payment_event(payload, user_id):
    # Process incoming payment webhook
    conn = sqlite3.connect("cynbit_users.db")
    cursor = conn.cursor()
    
    # Check if user account is active
    query = f"SELECT * FROM accounts WHERE user_id = '{user_id}' AND is_active = 1"
    cursor.execute(query)
    account = cursor.fetchone()
    
    if account:
        try:
            # Parse payload data
            data = payload.get("data", {})
            amount = data.get("amount", 0)
            
            # Log payment
            log_file = open("/var/log/cynbit_payments.log", "a")
            log_file.write(f"Payment processed for {user_id}: {amount}\\n")
            # Forgot to close log_file
            
            return {"status": "success", "amount": amount}
        except:
            # Bare except masks all errors
            print("Something went wrong")
            return {"status": "error"}
    else:
        return {"status": "account_not_found"}
'''
    },
    "cynbit_studio_evaluator_pr": {
        "title": "PR #88: Dynamic Formula Calculator for Assessment Platform",
        "author": "Priya Verma (Cynbit Studio Contributor)",
        "language": "python",
        "description": "Assessment platform code that utilizes dangerous dynamic evaluation and unoptimized string manipulation.",
        "code": '''import time

def evaluate_student_expression(expression_str, variables_dict):
    # Evaluates arithmetic formula entered by candidate in assessment
    # WARNING: eval allows arbitrary code execution
    result = eval(expression_str, {}, variables_dict)
    
    # Format detailed debug report with quadratic string concatenation
    report = ""
    for k, v in variables_dict.items():
        report += "Variable " + str(k) + " = " + str(v) + "\\n"
        
    return {"calculated": result, "report": report}
'''
    },
    "tenantease_lease_batch_pr": {
        "title": "PR #63: Process Batch Lease Agreements and Utility Meter Readings",
        "author": "Rohan Patel (TenantEase Team)",
        "language": "python",
        "description": "Backend routine with deep nesting (Arrow Anti-Pattern) and unclosed file handlers.",
        "code": '''def process_monthly_leases(property_records, meter_readings):
    results = []
    for prop in property_records:
        if prop.get("is_occupied"):
            for tenant in prop.get("tenants", []):
                if tenant.get("lease_active"):
                    for meter in meter_readings:
                        if meter.get("prop_id") == prop.get("id"):
                            # Deeply nested logic
                            base_rent = prop.get("base_rent", 0)
                            utility_cost = meter.get("units", 0) * 8.5
                            total_invoice = base_rent + utility_cost
                            results.append({"tenant_id": tenant["id"], "total": total_invoice})
    return results
'''
    },
    "production_gold_standard": {
        "title": "PR #210: Robust Idempotent Billing Webhook Processor",
        "author": "Dhawan Nama (CTO / Senior Staff Eng)",
        "language": "python",
        "description": "Production-grade reference implementation adhering to Cynbit's distributed standards.",
        "code": '''import os
import logging
from typing import Dict, Any, Optional
import sqlite3

logger = logging.getLogger(__name__)
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")

def handle_payment_event_secure(payload: Dict[str, Any], user_id: str) -> Dict[str, Any]:
    """Processes an incoming payment webhook with parameterized queries and defensive I/O."""
    if not STRIPE_SECRET_KEY:
        logger.error("Configuration error: STRIPE_SECRET_KEY is missing")
        raise RuntimeError("Missing secret configuration")

    # Guard clause: Validate input
    if not user_id or not isinstance(user_id, str):
        return {"status": "invalid_user_id"}

    with sqlite3.connect("cynbit_users.db") as conn:
        cursor = conn.cursor()
        query = "SELECT id, balance FROM accounts WHERE user_id = ? AND is_active = 1"
        cursor.execute(query, (user_id,))
        account = cursor.fetchone()

        if not account:
            return {"status": "account_not_found"}

        try:
            data = payload.get("data", {})
            amount = float(data.get("amount", 0))
            
            with open("/var/log/cynbit_payments.log", "a", encoding="utf-8") as log_file:
                log_file.write(f"Payment processed for {user_id}: {amount}\\n")
                
            return {"status": "success", "amount": amount}
        except (ValueError, KeyError) as exc:
            logger.exception("Failed to parse payment payload for user %s: %s", user_id, exc)
            return {"status": "parse_error", "message": str(exc)}
'''
    }
}
