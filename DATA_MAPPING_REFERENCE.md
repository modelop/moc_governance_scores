# Data Mapping Reference
## Master Dataset Keys by API Source

This reference documents all available data fields organized by their source API endpoint. The script pulls from two endpoints and creates a unified master dataset with standardized key names.

---

## API Source 1: Stored Model Inventory
**Endpoint:** `model-manage/api/storedModels?isUseCase=true&page=0&size=10000`  
**Purpose:** Metadata about Use Cases  
**Prefix Convention:** `usecase_*`

| Master Key | Source Path | Data Type | Description | Example |
|---|---|---|---|---|
| `usecase_uuid` | `storedModels[].id` | string (UUID) | Unique identifier for the use case | `a8a6c87c-8aa5-46f3-8e72-191226fd7411` |
| `usecase_name` | `storedModels[].modelMetaData.name` | string | Use case name | `BIT_UC1` |
| `usecase_description` | `storedModels[].modelMetaData.description` | string | Use case description | `Bulk import test, use case 1` |
| `usecase_group` | `storedModels[].group` | string | Group assignment | `ALL`, `Deployers`, `modelop` |
| `usecase_stage` | `storedModels[].modelMetaData.modelStage` | string | Current lifecycle stage | `Onboarding`, `Production`, `Validated` |
| `usecase_organization` | `storedModels[].modelMetaData.modelOrganization` | string | Owner organization | `組織` |
| `usecase_risk` | `storedModels[].modelMetaData.modelRisk` | string | Risk rating | `LOW`, `リスク`, `unassigned` |
| `usecase_category` | `storedModels[].modelMetaData.modelCategory` | string | Business model category | `BUSINESS_MODEL` |
| `usecase_use_category` | `storedModels[].modelMetaData.modelUseCategory` | string | Operational use category | `OPERATIONAL`, `MARKET_AND_LIQUIDITY` |
| `usecase_created_date` | `storedModels[].createdDate` | ISO 8601 timestamp | When the use case was created | `2026-01-14T17:48:23.754Z` |
| `usecase_created_by` | `storedModels[].createdBy` | string | Username who created | `admin-user` |
| `usecase_tags` | `storedModels[].modelMetaData.tags` | array of strings | Associated tags | `["MRM"]` |

---

## API Source 2: Governance Score Components
**Endpoint:** `model-manage/api/governance/completionScore?storedModelId={uuid}`  
**Purpose:** Governance test results and control details  
**Prefix Convention:** `component_*` and `test_*`

### Component-Level Fields

| Master Key | Source Path | Data Type | Description | Example |
|---|---|---|---|---|
| `component_uuid` | `rootId` | string (UUID) | Unique identifier for the component | `11f1103f-b134-4fa7-b183-b73ec17c2691` |
| `component_type` | `rootType` | string | Component classification | `STORED_MODEL`, `DEPLOYABLE_MODEL` |
| `component_model_type` | `modelType` | string | Specific model type | `USE_CASE`, `PYTHON3`, `PYTHON` |
| `component_parent_id` | `parentId` | string (UUID) | Parent component reference | `a8a6c87c-8aa5-46f3-8e72-191226fd7411` |

### Test-Level Fields (from `tests{}` object)

| Master Key | Source Path | Data Type | Description | Example |
|---|---|---|---|---|
| `test_key` | `tests[].{key}` | string | Internal test identifier | `modelMetaData-custom-overview-1-answer-check` |
| `test_name` | `tests[].name` | string | Human-readable control name | `Risk assessment documentation required` |
| `test_category` | `tests[].category` | string | Control category | `Model Controls`, `Transparency Controls` |
| `test_result` | `tests[].result` | string | Pass/Fail status | `PASS`, `FAIL` |
| `test_failure_message` | `tests[].failureMessage` | string | Detailed failure explanation | `Field 'modelMetaData.custom.overview.1.answer' is missing` |
| `test_description` | `tests[].description` | string | Control description (if available) | (varies) |

---

## Calculated/Derived Fields
**Source:** Computed from raw API data  
**Prefix Convention:** `calculated_*`

| Master Key | Calculation | Data Type | Description | Example |
|---|---|---|---|---|
| `calculated_governance_score` | `(passed_count / total_count) * 100` | float | Percentage of passing controls | `80.0` |
| `calculated_controls_passed` | `COUNT(test_result == "PASS")` | integer | Number of passing controls | `12` |
| `calculated_controls_total` | `COUNT(test_result)` | integer | Total number of controls | `15` |
| `calculated_failed_control_reasons` | `CONCAT(failed test names, numbered)` | string (multiline) | Numbered list of failures | `1. Risk assessment...\n2. Business sponsor...` |

---

## CSV Schema Mapping

When defining schemas in `CSV_SCHEMA`, reference these master keys directly. The script organizes rows based on the specific keys requested:

### Output Row Types

**Use Case Summary** (one row per use case)
- Include: `usecase_*` and `calculated_*` keys
- Example keys: `usecase_name`, `calculated_governance_score`, `calculated_controls_passed`

**Failed Controls Detail** (one row per failed test)
- Include: `usecase_*`, `component_*`, `test_*` keys where `test_result != "PASS"`
- Example keys: `usecase_name`, `test_name`, `test_failure_message`, `test_result`

**All Controls Inventory** (one row per test, regardless of status)
- Include: `usecase_*`, `component_*`, `test_*` keys
- Example keys: `usecase_name`, `test_name`, `test_result`, `test_failure_message`

---

## Notes

- **Prefix Consistency**: Field names are prefixed by source (usecase_, component_, test_, calculated_) to avoid naming conflicts
- **Flexibility**: You can mix sources in a single schema (e.g., usecase name with test details)
- **Row Aggregation**: The script automatically determines the correct row structure based on which keys are referenced in the schema
- **Missing Data**: Fields default to empty string if not present in API response
- **Custom Form Fields**: Additional custom metadata (modelMetaData.custom.*) is not included by default but can be added to the mapping
