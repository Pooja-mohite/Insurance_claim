import json
import os
import uuid
from urllib.parse import unquote_plus

import boto3


def handler(event, context):
    step_functions = boto3.client("stepfunctions")
    state_machine_arn = os.environ["STATE_MACHINE_ARN"]

    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])

        if not key.startswith("appicenter/"):
            continue

        filename = key.rsplit("/", 1)[-1]
        if not filename.lower().startswith("claim") or not filename.endswith(".pdf"):
            continue

        execution_input = {
            "job_id": str(uuid.uuid4()),
            "s3": {"bucket": bucket, "key": key},
        }

        step_functions.start_execution(
            stateMachineArn=state_machine_arn,
            input=json.dumps(execution_input),
        )
