# 🛡️ cm-basic-cicd-app (CodeMender Enterprise 101 Integration)

This repository serves as a **production-ready 101 blueprint** for integrating **CodeMender** with enterprise-grade CI/CD and Version Control (GitHub) hooks, specifically aligned with **Zero-Trust networking sandboxes**.

---

## 🏗️ The Zero-Trust Sandbox Challenge & Architecture

In an enterprise deployment, the VM running CodeMender (`codemender-cli-host` inside the GCP VPC) has **no external IP address** and **all direct outbound internet egress is blocked**. This prevents untrusted code execution or active exploits from exfiltrating customer code or credentials.

Because the sandbox is network-locked and cannot pull from GitHub, and GitHub's public runners cannot connect directly into the private VPC subnet:
We use an **IAP-Tunneled CI/CD Trigger Pattern** to bridge the pipeline safely.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant GH as GitHub Repository
    participant GHA as GitHub Actions Runner
    participant IAP as Google Cloud IAP
    participant VM as Private CLI Host VM

    Dev->>GH: Push vulnerable code (app.py)
    GH->>GHA: Triggers Pipeline (.github/workflows/codemender-ci.yml)
    GHA->>GHA: Runs local unit tests (test_app.py)
    GHA->>IAP: Authenticates using Service Account Key (GCP_SA_KEY)
    GHA->>IAP: Deploys codebase tarball via gcloud compute scp
    IAP-->>VM: Transited securely into VM sandbox (~/dummy-app-cm)
    GHA->>IAP: Triggers "cm find" and "cm fix" via SSH tunnel
    VM->>VM: CLI verifies & applies python shlex patch in sandbox
    IAP-->>GHA: Copies remediated codebase tarball back to Runner
    GHA->>GH: Commits and pushes safe patches back to main branch
```

### Why this pattern is chosen:
1. **Zero Egress In Sandbox**: The private VM host remains fully egress-locked. It never connects to GitHub or the internet.
2. **Zero Credentials On VM**: The private VM host does not store any GitHub personal access tokens (PATs) or private SSH keys.
3. **Automated Quality Gates**: The public runner only receives and commits code that has been successfully compiled and proven regression-free inside the isolated VM.

---

## 📁 Repository Structure

*   [`app.py`](app.py): The main application module containing an active **Command Injection** vulnerability.
*   [`test_app.py`](test_app.py): A test suite verifying standard ping functionality.
*   [`.codemender/config.yaml`](.codemender/config.yaml): CodeMender CLI configurations mapping the workspace root and the verification test command.
*   [`.github/workflows/codemender-ci.yml`](.github/workflows/codemender-ci.yml): The GHA pipeline orchestrating secure code deployment, scanning, patching, retrieval, and commits.

---

## ⚙️ One-Time Setup Instructions

To hook this repository up to your live CodeMender sandbox:

### Step 1: Create a Google Cloud Service Account
Create a service account inside your sandbox GCP project (`codemender-sandbox-9d49`) with the required roles to establish secure IAP SSH tunnels:

1. **Create the service account:**
   ```bash
   gcloud iam service-accounts create codemender-ci-sa \
       --description="Service account for GitHub Actions CodeMender integration" \
       --display-name="CodeMender CI/CD Service Account" \
       --project=codemender-sandbox-9d49
   ```

2. **Grant IAP Tunneling Permissions:**
   Allows the service account to forward SSH traffic over Cloud IAP:
   ```bash
   gcloud projects add-iam-policy-binding codemender-sandbox-9d49 \
       --member="serviceAccount:codemender-ci-sa@codemender-sandbox-9d49.iam.gserviceaccount.com" \
       --role="roles/iap.tunnelResourceAccessor"
   ```

3. **Grant VM Login Permissions:**
   Allows the service account to log in as an OS user on the VM:
   ```bash
   gcloud projects add-iam-policy-binding codemender-sandbox-9d49 \
       --member="serviceAccount:codemender-ci-sa@codemender-sandbox-9d49.iam.gserviceaccount.com" \
       --role="roles/compute.instanceAdmin.v1"
   ```

4. **Generate JSON Key:**
   ```bash
   gcloud iam service-accounts keys create codemender-sa-key.json \
       --iam-account=codemender-ci-sa@codemender-sandbox-9d49.iam.gserviceaccount.com \
       --project=codemender-sandbox-9d49
   ```

### Step 2: Save key as a GitHub Secret
1. Open your GitHub repository settings.
2. Navigate to **Secrets and variables** -> **Actions**.
3. Click **New repository secret**.
4. Name the secret exactly: **`GCP_SA_KEY`**
5. Paste the complete contents of `codemender-sa-key.json` and save.

---

## 🧪 Triggering the Pipeline & Active Hooks

To see CodeMender act automatically:
1. Make a code change or trigger a manual commit.
2. Push your change to GitHub:
   ```bash
   git add .
   git commit -m "trigger codemender pipeline"
   git push origin main
   ```
3. Monitor your GitHub Actions tab! The runner will automatically compile, copy the code to your secure sandbox, run CodeMender, apply patches, retrieve the safe code, and push the patch commit back to your branch autonomously.
