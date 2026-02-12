# ==========================================
# 1. CONFIGURATION & AUTHENTICATION
# ==========================================
import os
import json
import requests
import pandas as pd
from datetime import datetime
import modelop_sdk.restclient.moc_client as moc_client

# --- USER CONFIGURATION (Edit these values) ---
MOC_INSTANCE_URL = "https://your-instance.modelop.center"  # Your Environment URL
ACCESS_TOKEN = "your-access-token"  # Your ModelOp Center Access Token


# --- OUTPUT CONFIGURATION ---
FILENAME_PREFIX = "use_case_governance_scores"
OUTPUT_PATH = "."
TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M")
MODEL_TYPES = ["USE_CASE"]

# --- CSV OUTPUT SCHEMA --- (See DATA_MAPPING_REFERENCE.md for all available master keys & customization options)
# Map master keys to display column headers. Format: "master_key": "Display Header Name"
# Only include keys in the "fields" dict that you want to appear in the CSV output
CSV_SCHEMA = {  # Expand congifure report output
    "score_summary": {
        "fields": {
            "usecase_name": "Name",
            "calculated_governance_score": "Total Governance Score",
            "calculated_controls_passed": "Passed Controls",
            "calculated_controls_total": "Total Controls",
            "calculated_failed_control_reasons": "Failed Control Reasons",
            "usecase_group": "Group",
            "usecase_stage": "Stage",
            "usecase_use_category": "Use Category",
            "usecase_organization": "Organization",
            "usecase_created_date": "Created Date"
        }
    },
    # "score_overview": {
        # "fields": {
            # "usecase_uuid": "UUID",
            # "usecase_name": "Name",
            # "calculated_controls_passed": "Passed Controls (numerator)",
            # "calculated_controls_total": "Total Controls (denominator)",
            # "calculated_governance_score": "Total Governance Score"
        # }
    # },
    # "failed_controls": {
        # "fields": {
            # "component_uuid": "UUID",
            # "usecase_name": "Parent Model",
            # "component_type": "Component Type",
            # "component_name": "Component Name",
            # "test_category": "Control Category",
            # "test_name": "Control Name",
            # "test_failure_message": "Failure Message",
            # "test_result": "Result",
            # "model_link": "Model Link",
            # "usecase_created_date": "Created Date",
            # "usecase_modified_date": "Last Modified Date",
            # "usecase_created_by": "Created By",
            # "usecase_modified_by": "Last Modified By",
            # "usecase_organization": "Organization",
            # "usecase_risk": "Risk Level",
            # "usecase_group": "Group",
            # "usecase_category": "Category",
            # "usecase_use_category": "Use Category",
            # "usecase_tags": "Tags"
        # }
    # },
    # "controls_inventory": {
        # "fields": {
            # "component_uuid": "UUID",
            # "usecase_name": "Parent Model",
            # "component_type": "Component Type",
            # "component_name": "Component Name",
            # "test_category": "Control Category",
            # "test_name": "Control Name",
            # "test_failure_message": "Failure Message",
            # "test_result": "Result",
            # "model_link": "Model Link",
            # "usecase_created_date": "Created Date",
            # "usecase_modified_date": "Last Modified Date",
            # "usecase_created_by": "Created By",
            # "usecase_modified_by": "Last Modified By",
            # "usecase_organization": "Organization",
            # "usecase_risk": "Risk Level",
            # "usecase_group": "Group",
            # "usecase_category": "Category",
            # "usecase_use_category": "Use Category",
            # "usecase_tags": "Tags"
        # }
    # }
}

# --- Authenticate ---
print(f"🔐 Authenticating with {MOC_INSTANCE_URL}...")

try:
    # Get the raw access token
    access_token = ACCESS_TOKEN
    
    # Handle JSON response if applicable (some endpoints return raw string, others JSON)
    if "{" in access_token:
        access_token = json.loads(access_token).get('access_token', access_token)
        
    # Initialize the SDK Client
    client = moc_client.MOCClient(MOC_INSTANCE_URL, access_token=access_token)
    print("✅ Authentication Successful.")
    
except Exception as e:
    print(f"❌ Authentication Failed: {e}")
    # Stop execution if auth fails
    raise

# ==========================================
# 2. FETCH USE CASE INVENTORY
# ==========================================

print("📡 Fetching Use Case Inventory...")

try:
    # API Call: Get all stored models
    response = client.get(path="model-manage/api/storedModels?isUseCase=true&page=0&size=10000")
    use_cases_json = response.json.get("_embedded", {}).get("storedModels", [])

    # Extract UUIDs and build full metadata lookup
    use_cases_uuid_list = list(set([
        model.get("id") 
        for model in use_cases_json 
        if model.get("modelMetaData", {}).get("type") in MODEL_TYPES
    ]))
    
    # Create comprehensive metadata lookup for all fields
    model_metadata = {}
    for model in use_cases_json:
        mid = model.get("id")
        meta = model.get("modelMetaData", {})
        model_metadata[mid] = {
            "name": meta.get("name", "Unknown Name"),
            "description": meta.get("description", ""),
            "group": model.get("group", ""),
            "modelStage": meta.get("modelStage", ""),
            "modelOrganization": meta.get("modelOrganization", ""),
            "modelRisk": meta.get("modelRisk", ""),
            "modelCategory": meta.get("modelCategory", ""),
            "modelUseCategory": meta.get("modelUseCategory", ""),
            "createdDate": model.get("createdDate", ""),
            "createdBy": model.get("createdBy", ""),
            "tags": meta.get("tags", [])
        }

    print(f"✅ Found {len(use_cases_uuid_list)} unique Use Case UUIDs.")

except Exception as e:
    print(f"❌ Error fetching inventory: {e}")
    use_cases_uuid_list = []
    model_metadata = {}

# ==========================================
# 3. CALCULATE SCORES & BUILD MASTER DATASET
# ==========================================

all_summary_records = []  # Use case-level records (one row per use case)
all_control_records = []  # Control-level records (one row per test)

print("⚙️  Processing governance scores (this may take a moment)...")

for uuid in use_cases_uuid_list:
    use_case_meta = model_metadata.get(uuid, {})
    use_case_name = use_case_meta.get("name", "Unknown Model")
    failed_controls = []
    
    try:
        # API Call: Get Governance Completion Score Tree
        gov_response = client.get(path=f"model-manage/api/governance/completionScore?storedModelId={uuid}")
        gov_tree = gov_response.json

        # Robust Error Handling
        if not isinstance(gov_tree, list):
            print(f"⚠️  Warning: '{use_case_name}' ({uuid}): API returned invalid format. Skipping.")
            continue

        # 1. Calculate Summary Score (root use case only) and collect failed control reasons
        root_component = next((item for item in gov_tree if item.get("rootId") == uuid), None)
        
        if root_component:
            tests = root_component.get("tests", {})
            results = [t.get("result") for t in tests.values() if t.get("result")]
            
            total = len(results)
            pass_count = results.count("PASS")
            
            # Collect failed control names for this use case
            for test_key, test_data in tests.items():
                if test_data.get("result") != "PASS":
                    failed_controls.append(test_data.get("name", "Unknown Control"))
            
            # Build summary record with master keys
            summary_record = {
                "usecase_uuid": uuid,
                "usecase_name": use_case_name,
                "usecase_description": use_case_meta.get("description", ""),
                "usecase_group": use_case_meta.get("group", ""),
                "usecase_stage": use_case_meta.get("modelStage", ""),
                "usecase_organization": use_case_meta.get("modelOrganization", ""),
                "usecase_risk": use_case_meta.get("modelRisk", ""),
                "usecase_category": use_case_meta.get("modelCategory", ""),
                "usecase_use_category": use_case_meta.get("modelUseCategory", ""),
                "usecase_created_date": use_case_meta.get("createdDate", ""),
                "usecase_created_by": use_case_meta.get("createdBy", ""),
                "usecase_tags": ", ".join(use_case_meta.get("tags", [])),
                "calculated_controls_total": total,
                "calculated_controls_passed": pass_count,
                "calculated_governance_score": f"{(pass_count / total) * 100:.1f}%" if total > 0 else "0.0%",
                "calculated_failed_control_reasons": "\n".join([f"{i+1}. {reason}" for i, reason in enumerate(failed_controls)]) if failed_controls else "N/A"
            }
            
            all_summary_records.append(summary_record)

        # 2. Process control details (one row per test)
        for component in gov_tree:
            comp_uuid = component.get("rootId", "N/A")
            comp_type = component.get("rootType", "")
            # Derive component_name from use case name and component type
            component_name = f"{use_case_name} ({comp_type})" if comp_type else use_case_name
            # Derive model_link from base URL and UUID
            model_link = f"{MOC_INSTANCE_URL.rstrip('/')}/#/models/use-case/{comp_uuid}"
            tests = component.get("tests", {})
            
            for test_key, test_data in tests.items():
                control_record = {
                    "usecase_uuid": uuid,
                    "usecase_name": use_case_name,
                    "usecase_description": use_case_meta.get("description", ""),
                    "usecase_group": use_case_meta.get("group", ""),
                    "usecase_stage": use_case_meta.get("modelStage", ""),
                    "usecase_organization": use_case_meta.get("modelOrganization", ""),
                    "usecase_risk": use_case_meta.get("modelRisk", ""),
                    "usecase_category": use_case_meta.get("modelCategory", ""),
                    "usecase_use_category": use_case_meta.get("modelUseCategory", ""),
                    "usecase_created_date": use_case_meta.get("createdDate", ""),
                    "usecase_created_by": use_case_meta.get("createdBy", ""),
                    "usecase_modified_date": use_case_meta.get("lastModifiedDate", ""),
                    "usecase_modified_by": use_case_meta.get("lastModifiedBy", ""),
                    "usecase_tags": ", ".join(use_case_meta.get("tags", [])),
                    "component_uuid": comp_uuid,
                    "component_type": comp_type,
                    "component_model_type": component.get("modelType", ""),
                    "component_parent_id": component.get("parentId", ""),
                    "component_name": component_name,
                    "model_link": model_link,
                    "test_key": test_key,
                    "test_name": test_data.get("name", "Unknown Rule"),
                    "test_category": test_data.get("category", "Uncategorized"),
                    "test_result": test_data.get("result", "FAIL"),
                    "test_failure_message": test_data.get("failureMessage", ""),
                    "test_description": test_data.get("description", "")
                }
                
                all_control_records.append(control_record)

    except Exception as e:
        print(f"⚠️  Error processing '{use_case_name}' ({uuid}): {e}")
        continue

# --- Generate CSV Files ---
# Create OUTPUT_PATH if it doesn't exist
if not os.path.exists(OUTPUT_PATH):
    os.makedirs(OUTPUT_PATH)

# Reorder and rename columns based on schema_fields mapping
def reorder_and_rename_dataframe(df, schema_fields_dict):
    """Reorder, filter, and rename dataframe columns based on schema."""
    if not schema_fields_dict or df.empty:
        return df
    # Keep only fields that exist in the dataframe, in the order specified by schema
    available_cols = [col for col in schema_fields_dict.keys() if col in df.columns]
    df_filtered = df[available_cols] if available_cols else df
    # Rename columns to display names
    rename_map = {col: schema_fields_dict[col] for col in available_cols}
    return df_filtered.rename(columns=rename_map)

# Generate CSV files for each schema key defined in CSV_SCHEMA
for schema_key, schema_config in CSV_SCHEMA.items():
    schema_fields_dict = schema_config.get("fields", {})
    
    if not schema_fields_dict:
        print(f"⚠️  Schema '{schema_key}' has no fields defined. Skipping.")
        continue
    
    # Determine which record type to use based on fields requested
    schema_keys = schema_fields_dict.keys()
    has_summary_fields = any(f.startswith("calculated_") or f.startswith("usecase_") for f in schema_keys)
    has_control_fields = any(f.startswith("test_") or f.startswith("component_") for f in schema_keys)
    
    # Select appropriate data source and apply filtering
    if has_control_fields and not has_summary_fields:
        # Control-only schema: use all control records
        data_records = all_control_records
    elif has_summary_fields and not has_control_fields:
        # Summary-only schema: use summary records
        data_records = all_summary_records
    elif has_control_fields and has_summary_fields:
        # Mixed schema: use control records (which include usecase_ fields)
        # Check if failed-only filtering applies based on schema name or content
        data_records = [r for r in all_control_records if r.get("test_result") != "PASS"] \
                      if "failed" in schema_key.lower() else all_control_records
    else:
        print(f"⚠️  Schema '{schema_key}' has no recognized field prefixes. Skipping.")
        continue
    
    # Create DataFrame
    df = pd.DataFrame(data_records)
    
    # Apply schema reordering, filtering, and renaming
    if schema_fields_dict and not df.empty:
        df = reorder_and_rename_dataframe(df, schema_fields_dict)
    
    # Generate output file
    output_csv = f"{OUTPUT_PATH}/{FILENAME_PREFIX}_{TIMESTAMP}_{schema_key}.csv"
    
    if not df.empty:
        df.to_csv(output_csv, index=False)
        print(f"\n📊 {schema_key.upper()} Report: {output_csv}")
        print(f"   Total Records: {len(df)}")
    else:
        print(f"\n⚠️ No data available for schema '{schema_key}'.")

print("-" * 60)