<img src="https://cdn.prod.website-files.com/66205eb2534d2143f98716a4/66206a200fb95db3d2a94a26_modelop_logo.svg" width="200" alt="ModelOp Logo" />

# **Use Case Governance Score Reporter**

### ***Automated compliance auditing for your entire AI portfolio.***

---

## Overview

Governance compliance doesn't scale manually. This script automates the retrieval of compliance scores for all Use Cases in your ModelOp Center inventory, producing three actionable CSV reports showing control pass/fail rates, failure reasons, and detailed control inventories.

**Why This Matters:**

* **For Model Owners:** Quickly identify which controls are failing and why, without manual spreadsheet work.
* **For Risk & Compliance Teams:** Get verifiable evidence of your governance posture across all AI systems—perfect for audits and executive reporting.
* **For Enterprise Governance:** Establish a repeatable, auditable process for ongoing compliance monitoring rather than point-in-time assessments.

**Key Capabilities:**

* Fetches governance scores for all Use Cases from ModelOp Center API
* Aggregates failed control reasons at the use case level (multiline detail)
* Generates three specialized CSVs: Summary Scores, Failed Controls Detail, and Full Controls Inventory
* Fully configurable output schema—customize which fields appear in each report
* Reference documentation mapping all available data fields and their sources

---

## <img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/account_tree/default/48px.svg" width="24" height="24" /> Visual Logic

```mermaid
flowchart TD
    A["ModelOp Center API<br/>(Inventory & Governance)"] -->|Step 1: Fetch| B["Use Case Metadata"]
    A -->|Step 2: Fetch| C["Governance Score Tree"]
    B -->|Aggregate| D["Model Metadata Lookup<br/>(name, org, stage, tags, etc.)"]
    C -->|Calculate| E["Root Component Tests<br/>(Pass/Fail counts)"]
    C -->|Collect| F["Failed Control Names<br/>(multiline reasons)"]
    D --> G["Generate Summary CSV<br/>(Use Case view)"]
    E --> G
    F --> G
    C -->|Flatten| H["All Components & Tests"]
    H -->|Filter| I["Failed Controls Only"]
    H --> J["Generate Inventory CSV<br/>(All controls)"]
    I --> K["Generate Verbose CSV<br/>(Failed controls only)"]
    G --> L["Output Reports<br/>with timestamps"]
    J --> L
    K --> L
```

---

## <img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/folder/default/48px.svg" width="24" height="24" /> Repository Structure

```
moc_governance_scores/
├── moc_governance_scores.py        # Main orchestration script
├── README.md                        # This documentation
└── DATA_MAPPING_REFERENCE.md        # Comprehensive field mapping & customization guide
```

---

## <img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/settings/default/48px.svg" width="24" height="24" /> Configuration & Setup

### Step 1: Prerequisites

Before running the script, you must configure your environment to access the ModelOp SDK.

**Configure Pip for Private SDK Access:**

The `modelop-sdk` is hosted on ModelOp's private PyPi server. You must configure your local `pip` to access it.

**Mac/Linux:**
```bash
mkdir -p ~/.pip
echo "[global]
extra-index-url = https://modelop:opendatagroup@pypi.modelop.center/modelop/staging
                  https://modelop:opendatagroup@pypi.modelop.center/modelop/stable" > ~/.pip/pip.conf
```

**Windows:**
Create `%APPDATA%\pip\pip.ini` with:
```ini
[global]
extra-index-url = https://modelop:opendatagroup@pypi.modelop.center/modelop/staging
                  https://modelop:opendatagroup@pypi.modelop.center/modelop/stable
```

**Install Dependencies:**
```bash
pip install --upgrade pip
pip install pandas requests modelop-sdk
```

### Step 2: Script Configuration

Open `moc_governance_scores.py` and update these required values:

```python
# --- USER CONFIGURATION (Edit these values) ---
MOC_INSTANCE_URL = "https://your-instance.modelop.center"  # Your Environment URL
ACCESS_TOKEN = "YOUR_ACCESS_TOKEN"  # Your Environment Access Token
```

**To obtain your Access Token:**
1. Log in to your ModelOp Center instance
2. Navigate to **Settings > API Access** or contact your ModelOp administrator
3. Copy your access token and paste it into the `ACCESS_TOKEN` variable above

### Step 3: Output Schema Configuration

Customize which fields appear in each CSV and what headers they display by editing the `CSV_SCHEMA` dictionary. Map master keys to display column headers:

```python
CSV_SCHEMA = {
    "score_summary": {
        "fields": {
            "usecase_uuid": "UUID",
            "usecase_name": "Name",
            "calculated_controls_passed": "Passed Controls (numerator)",
            "calculated_controls_total": "Total Controls (denominator)",
            "calculated_governance_score": "Total Governance Score"
        }
    },
    "failed_controls": {
        "fields": {
            "component_uuid": "UUID",
            "usecase_name": "Parent Model",
            "component_type": "Component Type",
            "component_name": "Component Name",
            "test_category": "Control Category",
            "test_name": "Control Name",
            "test_failure_message": "Failure Message",
            "test_result": "Result",
            "model_link": "Model Link",
            "usecase_created_date": "Created Date",
            "usecase_created_by": "Created By",
            "usecase_organization": "Organization",
            "usecase_risk": "Risk Level",
            "usecase_group": "Group",
            "usecase_category": "Category",
            "usecase_use_category": "Use Category",
            "usecase_tags": "Tags"
        }
    }
}
```

**Schema Format:**
- Each schema entry is a dictionary mapping **master keys** (left) to **display column headers** (right)
- Order in the dict determines column order in the output CSV
- The display names are what appears as column headers in your CSV file
- Master keys reference the underlying data fields from DATA_MAPPING_REFERENCE.md

**Customization:**
1. Add or remove field mappings from any schema
2. Reorder fields by changing their position in the dictionary
3. Change display names without affecting data collection
4. Create new schemas with any name and any combination of fields
5. See [DATA_MAPPING_REFERENCE.md](DATA_MAPPING_REFERENCE.md) for complete list of available master keys

---

## <img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/terminal/default/48px.svg" width="24" height="24" /> Usage

1. **Run the Script:**
   ```bash
   python moc_governance_scores.py
   ```

2. **Monitor Output:**
   The script will:
   * Authenticate with your ModelOp Center instance
   * Fetch the full use case inventory
   * Query governance scores for each use case
   * Generate three CSV reports with timestamps

3. **Review Reports:**
   Three files are created in the output directory (default: current folder):
   * `use_case_governance_scores_YYYYMMDD_HHMM_score_summary.csv` — Executive summary by use case
   * `use_case_governance_scores_YYYYMMDD_HHMM_failed_controls.csv` — Detailed failed control records
   * `use_case_governance_scores_YYYYMMDD_HHMM_controls_inventory.csv` — Complete control inventory (all statuses)

---

## <img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/summarize/default/48px.svg" width="24" height="24" /> Output Examples

### Summary CSV (Default Schema)

| UUID | name | Total Governance Score | Controls (Passed/Total) | failed_control_reasons | group | modelStage | modelUseCategory | modelOrganization | createdDate |
|---|---|---|---|---|---|---|---|---|---|
| a7f2c19d-... | Customer Risk Scoring Model | 80.0% | [12/15] | 1. Risk assessment documentation required<br/>2. Business sponsor approval pending<br/>3. PII data classification missing | RISK_OPS | Production | CREDIT_AND_COUNTERPARTY | Retail Banking | 2026-01-15T10:22:45.123Z |
| b4e8d52f-... | Fraud Detection Pipeline | 100.0% | [18/18] | N/A | FRAUD_TEAM | Validated | OPERATIONAL | Financial Crimes | 2026-01-20T14:35:12.456Z |
| c9h3k71m-... | Portfolio Allocation Engine | 66.7% | [8/12] | 1. Model performance baseline not established<br/>2. Validation report missing<br/>3. Model governance approval not obtained<br/>4. Change control documentation required | PORTFOLIO_MGT | Onboarding | MARKET_AND_LIQUIDITY | Asset Management | 2026-01-18T09:18:33.789Z |

### Failed Controls CSV

| UUID | Parent Model | Control Category | Control Name | Result | Failure Message |
|---|---|---|---|---|---|
| d2x5y89j-... | Customer Risk Scoring Model | Model Controls | Risk assessment documentation required | FAIL | Please add the documentation with required role 'RISK_ASSESSMENT' to the Use Case or Model Implementation page |
| d2x5y89j-... | Customer Risk Scoring Model | Model Controls | Business sponsor approval pending | FAIL | Please ensure that approval with type 'BUSINESS' has been obtained for the Use Case or Model Implementation |
| e7n1q44r-... | Fraud Detection Pipeline | Transparency Controls | Data sensitivity classification | PASS | Field 'modelMetaData.custom.compliance.dataClassification' is present |
| f3m8p62s-... | Portfolio Allocation Engine | Model Controls | Model governance approval not obtained | FAIL | Please ensure that approval with type 'GOVERNANCE' has been obtained for the Use Case or Model Implementation |

---

## <img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/warning/default/48px.svg" width="24" height="24" /> Troubleshooting

| Issue | Cause | Solution |
|---|---|---|
| `ModuleNotFoundError: No module named 'modelop_sdk'` | SDK not installed or pip not configured for private PyPi | Verify `pip.ini` / `pip.conf` is set up correctly, then run `pip install modelop-sdk` |
| `Authentication Failed: 401 Unauthorized` | Invalid or expired access token | Verify your `ACCESS_TOKEN` is current and valid by requesting a fresh token from your ModelOp admin |
| `No data was processed` | No use cases found matching MODEL_TYPES filter | Check your instance has use cases with `modelMetaData.type == "USE_CASE"` |
| Empty `calculated_failed_control_reasons` column | All controls passing (this is good!) | No action needed; N/A indicates perfect compliance |
| Schema key "skipped" message | CSV_SCHEMA references incorrect or undefined master keys | Verify all field names in your schema exactly match those in [DATA_MAPPING_REFERENCE.md](DATA_MAPPING_REFERENCE.md) |
| CSV not generated for a schema | Field prefixes don't match any valid data source | Ensure you're using master keys (usecase_*, component_*, test_*, calculated_*) not custom names |

---

## <img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/menu_book/default/48px.svg" width="24" height="24" /> Additional Resources

| Resource | Type | Description | Link |
|---|---|---|---|
| **Data Mapping Reference** | Local Docs | Complete field mapping, available data sources, and schema customization guide | [DATA_MAPPING_REFERENCE.md](DATA_MAPPING_REFERENCE.md) |
| **ModelOp Governance API** | Official Docs | API reference for governance completion scores and model inventory | [ModelOp Documentation](https://modelopdocs.atlassian.net/) |
| **Pandas Documentation** | External Library | Reference for CSV handling and DataFrame operations | [Pandas Docs](https://pandas.pydata.org/docs/) |
| **Python Requests Library** | External Library | HTTP library used for API communication | [Requests Docs](https://requests.readthedocs.io/) |