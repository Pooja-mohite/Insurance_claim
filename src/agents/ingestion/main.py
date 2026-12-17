import logging
import posixpath
import re
import time

import boto3


logger = logging.getLogger()
logger.setLevel(logging.INFO)

_POLICY_NUMBER_PATTERN = re.compile(
    r"\bpolicy\s*(?:number|no\.?|#|id)\s*[:#-]?\s*([A-Za-z0-9][A-Za-z0-9_-]*)",
    re.IGNORECASE,
)
_TEXTRACT_POLL_INTERVAL_SECONDS = 5
_LAMBDA_TIMEOUT_RESERVE_MILLISECONDS = 10_000


def _start_text_detection(textract, bucket, key):
    message = f"Starting Textract text detection for s3://{bucket}/{key}"
    print(message)
    logger.info(message)

    response = textract.start_document_text_detection(
        DocumentLocation={"S3Object": {"Bucket": bucket, "Name": key}}
    )
    return response["JobId"]


def _wait_for_text_detection(textract, job_id, context):
    message = f"Waiting for Textract job {job_id}"
    print(message)
    logger.info(message)

    while True:
        remaining_milliseconds = context.get_remaining_time_in_millis()
        available_wait_seconds = (
            remaining_milliseconds - _LAMBDA_TIMEOUT_RESERVE_MILLISECONDS
        ) / 1000
        if available_wait_seconds <= 0:
            raise TimeoutError(
                f"Lambda is nearly out of time while waiting for Textract job {job_id}"
            )

        response = textract.get_document_text_detection(JobId=job_id)
        status = response["JobStatus"]
        if status == "SUCCEEDED":
            return response
        if status == "FAILED":
            raise RuntimeError(f"Textract job {job_id} failed")
        if status != "IN_PROGRESS":
            raise RuntimeError(
                f"Textract job {job_id} returned unexpected status {status!r}"
            )

        time.sleep(min(_TEXTRACT_POLL_INTERVAL_SECONDS, available_wait_seconds))


def _read_detected_text(textract, job_id, first_response):
    blocks = first_response.get("Blocks", [])
    next_token = first_response.get("NextToken")

    while next_token:
        response = textract.get_document_text_detection(
            JobId=job_id,
            NextToken=next_token,
        )
        blocks.extend(response.get("Blocks", []))
        next_token = response.get("NextToken")

    text = "\n".join(
        block["Text"]
        for block in blocks
        if block.get("BlockType") == "LINE" and block.get("Text")
    )
    message = f"Extracted {len(text)} characters from Textract job {job_id}"
    print(message)
    logger.info(message)
    return text


def _extract_document_text(textract, bucket, key, context):
    message = f"Extracting document text from s3://{bucket}/{key}"
    print(message)
    logger.info(message)

    job_id = _start_text_detection(textract, bucket, key)
    first_response = _wait_for_text_detection(textract, job_id, context)
    return _read_detected_text(textract, job_id, first_response)


def _find_policy_number(claim_text):
    match = _POLICY_NUMBER_PATTERN.search(claim_text)
    if not match:
        message = "No policy number was found in the extracted claim text"
        print(message)
        logger.error(message)
        raise ValueError("No policy number was found in the extracted claim text")
    policy_number = match.group(1)
    message = f"Found policy number {policy_number!r} in the extracted claim text"
    print(message)
    logger.info(message)
    return policy_number


def _find_receipt_key(s3, bucket, claim_key):
    prefix = posixpath.dirname(claim_key)
    prefix = f"{prefix}/" if prefix else ""
    response = s3.list_objects_v2(Bucket=bucket, Prefix=prefix)
    receipt_keys = []

    while True:
        receipt_keys.extend(
            item["Key"]
            for item in response.get("Contents", [])
            if re.search(r"receipt", posixpath.basename(item.get("Key", "")), re.IGNORECASE)
        )
        if not response.get("IsTruncated"):
            break
        response = s3.list_objects_v2(
            Bucket=bucket,
            Prefix=prefix,
            ContinuationToken=response["NextContinuationToken"],
        )

    return sorted(receipt_keys)[0] if receipt_keys else None


def _extract_labeled_amount(receipt_text, label_pattern):
    amount_pattern = re.compile(
        r"(?:₹|Rs\.?|INR|\$)?\s*"
        r"([0-9][0-9,]*(?:\.[0-9]{1,2})?)",
        re.IGNORECASE,
    )
    candidates = set()
    lines = receipt_text.splitlines()

    for index, line in enumerate(lines):
        if not re.search(label_pattern, line, re.IGNORECASE):
            continue

        candidate_lines = [line]
        for next_line in lines[index + 1:]:
            if next_line.strip():
                candidate_lines.append(next_line)
                break

        for candidate_line in candidate_lines:
            for match in amount_pattern.finditer(candidate_line):
                try:
                    amount_text = match.group(1).replace(",", "")
                    amount = float(amount_text)
                    if amount >= 0:
                        candidates.add(amount if not amount.is_integer() else int(amount))
                except ValueError:
                    continue

    return candidates.pop() if len(candidates) == 1 else None


def _extract_receipt_details(receipt_text):
    return {
        "base_procedure_amount_paid": _extract_labeled_amount(
            receipt_text,
            r"\b(?:base\s*procedure|procedure\s+amount(?:\s+paid)?|base\s+procedure\s+amount(?:\s+paid)?)\b",
        ),
        "consumables_amount_paid": _extract_labeled_amount(
            receipt_text,
            r"\b(?:consumables?|consumption)(?:\s+amount)?(?:\s+paid)?\b",
        ),
        "total_amount_paid": _extract_labeled_amount(
            receipt_text,
            r"\b(?:grand\s+)?total(?:\s+amount)?(?:\s+paid)?\b",
        ),
    }


def handler(event, context):
    message = "Processing claim document event"
    print(message)
    logger.info(message)

    s3_event = event.get("s3")
    if not isinstance(s3_event, dict):
        raise ValueError("Event must contain an 's3' object with bucket and key")

    bucket = s3_event.get("bucket")
    claim_key = s3_event.get("key")
    if not isinstance(bucket, str) or not bucket:
        raise ValueError("Event s3.bucket must be a non-empty string")
    if not isinstance(claim_key, str) or not claim_key:
        raise ValueError("Event s3.key must be a non-empty string")

    textract = boto3.client("textract")
    s3 = boto3.client("s3")
    claim_text = _extract_document_text(textract, bucket, claim_key, context)
    policy_number = _find_policy_number(claim_text)

    policy_key = posixpath.join(
        posixpath.dirname(claim_key),
        f"{policy_number}.pdf",
    )
    policy_text = _extract_document_text(textract, bucket, policy_key, context)

    receipt_key = _find_receipt_key(s3, bucket, claim_key)
    receipt_details = {
        "base_procedure_amount_paid": None,
        "consumables_amount_paid": None,
        "total_amount_paid": None,
    }

    documents = {
        "claim": {"bucket": bucket, "key": claim_key},
        "policy": {"bucket": bucket, "key": policy_key},
    }
    receipt_text = None
    if receipt_key:
        receipt_text = _extract_document_text(textract, bucket, receipt_key, context)
        receipt_details = _extract_receipt_details(receipt_text)
        documents["receipt"] = {"bucket": bucket, "key": receipt_key}

    result = {
        "job_id": event.get("job_id"),
        "policy_number": policy_number,
        "documents": documents,
        "claim_text": claim_text,
        "policy_text": policy_text,
        "receipt": receipt_text,
        **receipt_details,
    }
    message = (
        f"Completed ingestion for contract {event.get('job_id')!r} "
        f"and policy {policy_number!r}"
    )
    print(message)
    logger.info(message)
    return result
