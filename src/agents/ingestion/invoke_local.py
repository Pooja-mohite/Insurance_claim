import json
import logging
import sys

import boto3
from botocore.exceptions import (
    ClientError,
    CredentialRetrievalError,
    LoginRefreshRequired,
    NoCredentialsError,
    PartialCredentialsError,
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    # Match the event fields read by the deployed ingestion handler.
    event = {
        "job_id": "1234567890",
        "s3": {
            "bucket": "insurance-claim-dev-claims",
            "key": "appicenter/claim.pdf",
        },
    }

    # Create a regional Lambda client and serialize the event for Invoke.
    lambda_client = boto3.client("lambda", region_name="us-east-1")
    logger.info("Invoking Lambda function %s", "insurance-claim-dev-ingestion")
    print("Invoking insurance-claim-dev-ingestion in us-east-1")

    response = lambda_client.invoke(
        FunctionName="insurance-claim-dev-ingestion",
        InvocationType="RequestResponse",
        Payload=json.dumps(event),
    )

    # Read the streamed payload before reporting the invocation result.
    response_payload = response["Payload"].read().decode("utf-8")
    status_code = response.get("StatusCode")
    executed_version = response.get("ExecutedVersion")

    print(f"Invocation status code: {status_code}")
    print(f"Executed version: {executed_version}")
    print("Lambda response payload:")
    print(response_payload)
    logger.info(
        "Lambda invocation returned status %s, version %s",
        status_code,
        executed_version,
    )

    # FunctionError means the invocation reached Lambda but its handler failed.
    function_error = response.get("FunctionError")
    if function_error:
        logger.error("Lambda execution failed with FunctionError=%s", function_error)
        print(f"Lambda execution error: {function_error}")
        return 1

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        CredentialRetrievalError,
        LoginRefreshRequired,
        NoCredentialsError,
        PartialCredentialsError,
    ) as exc:
        logger.error("AWS credentials are missing, expired, or unavailable: %s", exc)
        print(f"AWS credentials error: {exc}", file=sys.stderr)
        sys.exit(1)
    except ClientError as exc:
        error = exc.response.get("Error", {})
        logger.exception("AWS Lambda API request failed")
        print(
            f"AWS Lambda API error ({error.get('Code', 'Unknown')}): "
            f"{error.get('Message', exc)}",
            file=sys.stderr,
        )
        sys.exit(1)
