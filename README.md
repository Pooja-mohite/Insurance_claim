# Insurance Claims Processing System using Agentic AI

An automated insurance claims processing project built using **Python, AWS, Terraform, Amazon Textract, AWS Step Functions, and Google Gemini API**.

This project helps automate the insurance claim review process. It extracts information from claim documents, policy documents, and hospital receipts, then uses AI to assess whether the claim matches the policy conditions.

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

## How Does the Project Work?

### 1. Claim Upload – Amazon S3

The user uploads a claim PDF into the configured S3 bucket.

S3 automatically detects the new file and triggers the workflow.

Only files matching the configured claim file path and PDF extension are accepted. Policy and receipt files do not independently start the workflow.

### 2. Trigger Lambda

The Trigger Lambda receives the S3 upload event.

It:
- Checks whether the uploaded file is a claim PDF.
- Generates a unique Job ID.
- Starts the AWS Step Functions workflow.

### 3. Ingestion Lambda – Document Extraction

The Ingestion Lambda uses **Amazon Textract** to read text from PDF documents.

It processes three documents:

- Claim PDF
- Matching policy PDF
- Hospital receipt PDF

It extracts the policy number from the claim document and finds the corresponding policy PDF.

It also searches for a receipt file in the same S3 folder.

From the receipt, it extracts:
- Base procedure amount paid
- Consumables amount paid
- Total amount paid

### 4. Payout Lambda – Receipt Amount Details

The Payout Lambda receives the extracted receipt information.

It returns the available expense amounts in a structured format.

If the receipt information is missing, it returns an unavailable response.

### 5. Coverage Lambda – AI-Based Assessment

The Coverage Lambda uses the **Google Gemini API** to review the claim and policy information.

It checks details such as:
- Policy number
- Insured person's information
- Hospitalization dates
- Policy validity period
- Treatment and policy conditions

Gemini returns a structured coverage assessment, including the claim status, policy basis, missing information, and review requirements.

Configured Gemini models:

- Primary: `gemini-4-hydrogen`
- Fallback: `gemini-3.5-flash-lite`

### 6. Final Output – AWS Step Functions

AWS Step Functions manages the complete workflow in this order:

`Ingestion → Payout → Coverage → FinalOutput`

The final output contains:

- Job ID
- Policy number
- Payout result
- Coverage result

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.12 | Backend logic |
| Amazon S3 | Store claim documents |
| AWS Lambda | Run processing functions |
| AWS Step Functions | Manage workflow execution |
| Amazon Textract | Extract text from PDF files |
| AWS IAM | Manage permissions |
| Amazon CloudWatch | Monitor Lambda logs |
| Terraform | Create AWS infrastructure |
| Google Gemini API | AI-based coverage assessment |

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

## Sample Successful Execution

The project was successfully tested using sample insurance documents.

| Details | Sample Result |
|---|---|
| Policy Number | POL-1234 |
| Base Procedure Amount | ₹45,000 |
| Consumables Amount | ₹8,500 |
| Total Amount | ₹53,500 |
| Coverage Assessment | potentially_covered |
| Claim Status | APPROVED |
| Missing Information | None |

The workflow successfully completed all four stages and returned the payout and coverage results.

## How to Run the Project

### Prerequisites

- AWS Account
- AWS CLI
- Terraform
- Python 3.12
- Google Gemini API key
- ZIP utility

### 1. Clone the Repository

```bash
git clone https://github.com/Pooja-mohite/Insurance_claim.git
cd Insurance_claim
```

### 2. Create Lambda Deployment Packages

```bash
(cd src/agents/trigger && zip -j trigger.zip main.py)

(cd src/agents/ingestion && zip -j ingestion.zip main.py)

bash src/agents/payout/package.sh

bash src/agents/coverage/package.sh
```

### 3. Configure Terraform

```bash
cd src/infra/tenants/appicenter/dev

cp dev.auto.tfvars.example dev.auto.tfvars
```

Update the local configuration according to your AWS account and environment.

### 4. Initialize and Validate Terraform

```bash
terraform init
terraform fmt -check -recursive
terraform validate
```

### 5. Review and Deploy AWS Resources

```bash
terraform plan
terraform apply
```

Review the plan carefully before approving deployment. AWS resource usage may incur charges.

Configure the Gemini API key securely in the Coverage Lambda environment. Never commit API keys or AWS credentials to GitHub.

## Future Improvements

- Build a public claim upload website.
- Add secure document upload.
- Display live workflow execution status.
- Add duplicate event handling.
- Improve human review and exception handling.

## Project Status

- AWS infrastructure deployed using Terraform.
- Four Lambda functions deployed successfully.
- S3 automatic trigger verified.
- Step Functions workflow verified.
- End-to-end sample execution completed successfully.

## Disclaimer

This is an educational project demonstrating AI-assisted insurance claim processing. The generated coverage assessment is advisory and does not represent an official insurance approval or payment authorization. Human review is required.

## Author

**Pooja Mohite**

GitHub: [Pooja-mohite](https://github.com/Pooja-mohite)
