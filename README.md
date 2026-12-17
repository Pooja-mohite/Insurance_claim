# Insurance Claims Processing System using Agentic AI

An automated insurance claims processing project built using **Python, AWS, Terraform, Amazon Textract, AWS Step Functions, and Google Gemini API**.

This project helps automate the insurance claim review process. It extracts information from claim documents, policy documents, and hospital receipts, then uses AI to assess whether the claim matches the policy conditions.

## Live Demo: **[View Insurance Claims Demo](https://pooja-mohite.github.io/Insurance_claim/)**

## Project Overview

Normally, insurance claim processing requires checking multiple documents manually, such as:

- Claim form
- Insurance policy document
- Hospital receipt

This project automates these steps using AWS services and AI.

When a claim PDF is uploaded to Amazon S3, the workflow starts automatically. Different Lambda functions handle document extraction, payout information, and coverage assessment.

## Project Architecture

```mermaid
flowchart LR
    S3["Amazon S3<br/>(Claim, Policy & Receipt PDFs)"] -->|Claim Upload Event| Trigger["Trigger Lambda"]
    Trigger -->|Start Execution| SFN["AWS Step Functions"]
    SFN --> Ingestion["1. Ingestion Lambda<br/>(Amazon Textract)"]
    Ingestion --> Payout["2. Payout Lambda<br/>(Receipt Amounts)"]
    Payout --> Coverage["3. Coverage Lambda<br/>(Google Gemini API)"]
    Coverage --> Final["Final Output<br/>(Payout + Coverage Results)"]
```

## Project Folder Structure

```text
Insurance_claim/
│
├── README.md
├── .gitignore
│
└── src/
    ├── agents/
    │   ├── trigger/
    │   ├── ingestion/
    │   ├── payout/
    │   └── coverage/
    │
    ├── infra/
    │   ├── modules/
    │   │   ├── iam/
    │   │   ├── lambda/
    │   │   ├── s3/
    │   │   └── step_functions/
    │   │
    │   └── tenants/
    │       └── appicenter/
    │           └── dev/
    │
    └── step_functions/
        └── claims-processing.asl.json
```

### Prerequisites

- AWS Account
- AWS CLI
- Terraform
- Python 3.12
- Google Gemini API key
- ZIP utility

### Setup and Deployement & Testing
1. **Clone the Repository**
git clone https://github.com/Pooja-mohite/Insurance_claim.git
cd Insurance_claim
2. **Configure AWS Access**
Configure AWS CLI with an appropriately permissioned IAM identity:

aws configure
aws sts get-caller-identity
Set the AWS region to us-east-1.

3. **Create Lambda Deployment Packages**
Run from the project root:

(cd src/agents/trigger && zip -j trigger.zip main.py)
(cd src/agents/ingestion && zip -j ingestion.zip main.py)
bash src/agents/payout/package.sh
bash src/agents/coverage/package.sh
These commands create four separate Lambda ZIP packages. The Coverage package script also installs its required dependencies.

4. **Configure Terraform**
cd src/infra/tenants/appicenter/dev
cp dev.auto.tfvars.example dev.auto.tfvars


5. **Configure Gemini API**
In AWS Console → Lambda → insurance-claim-dev-coverage → Configuration → Environment variables, add:
GEMINI_API_KEY

Enter your Gemini API key and save.

6.**Deploy AWS Infrastructure**
Run from src/infra/tenants/appicenter/dev:

terraform init
terraform fmt -check -recursive
terraform validate
terraform plan
terraform apply

7. **Test the Complete Workflow**
Upload the supporting documents to the configured S3 bucket in this order:

Policy PDF:

aws s3 cp POL-1234.pdf s3://insurance-claim-dev-claims/appicenter/POL-1234.pdf --region us-east-1
Receipt PDF:

aws s3 cp receipt.pdf s3://insurance-claim-dev-claims/appicenter/receipt.pdf --region us-east-1
Claim PDF (upload last):

aws s3 cp claim-final.pdf s3://insurance-claim-dev-claims/appicenter/claim-final.pdf --region us-east-1
Uploading the claim automatically starts the workflow.

View the execution in:

AWS Console → Step Functions → insurance-claim-dev-claims-processing → Executions

Open the execution Graph View to monitor Ingestion, Payout, Coverage, and FinalOutput.

