def handler(event, context):
    unavailable = {
        "base_procedure_amount_paid": None,
        "consumables_amount_paid": None,
        "total_amount_paid": None,
        "message": "Receipt details are unavailable.",
    }

    if not isinstance(event, dict):
        return unavailable

    ingestion_result = event.get("ingestion_result")
    if not isinstance(ingestion_result, dict):
        return unavailable

    amount_keys = (
        "base_procedure_amount_paid",
        "consumables_amount_paid",
        "total_amount_paid",
    )
    if all(ingestion_result.get(key) is not None for key in amount_keys):
        return {key: ingestion_result[key] for key in amount_keys}

    return unavailable
