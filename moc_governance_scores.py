# ==========================================
# 1. CONFIGURATION & AUTHENTICATION
# ==========================================
import requests
import pandas as pd
import json
import modelop_sdk.restclient.moc_client as moc_client

# --- USER CONFIGURATION (Edit these values) ---
MOC_INSTANCE_URL = "https://your-instance.modelop.center"  # Your Environment URL
USERNAME = "your.email@modelop.com"
PASSWORD = "your-password"

# --- Authenticate ---
print(f"🔐 Authenticating with {MOC_INSTANCE_URL}...")

token_url = f"{MOC_INSTANCE_URL}/gocli/token"
payload = {'username': USERNAME, 'password': PASSWORD}
headers = {'Content-Type': 'application/x-www-form-urlencoded'}

try:
    # Get the raw access token
    response = requests.post(token_url, data=payload, headers=headers)
    response.raise_for_status()
    access_token = response.text.strip()
    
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
    # API Call: Get all stored models, filtered by isUseCase=true
    # Note: We fetch a large page size (100) to grab as many as possible in one go
    response = client.get(path="model-manage/api/storedModels?isUseCase=true&page=0&size=100")
    use_cases_json = response.json.get("_embedded", {}).get("storedModels", [])

    # Extract UUIDs for all models that are explicitly typed as "USE_CASE"
    use_cases_uuid_list = [
        model.get("id") 
        for model in use_cases_json 
        if model.get("modelMetaData", {}).get("type") == "USE_CASE"
    ]
    
    # Create a lookup for Model Names to avoid extra API calls later
    model_names = {
        model.get("id"): model.get("modelMetaData", {}).get("name", "Unknown Name")
        for model in use_cases_json
    }

    print(f"✅ Found {len(use_cases_uuid_list)} Use Cases.")

except Exception as e:
    print(f"❌ Error fetching inventory: {e}")
    use_cases_uuid_list = []
    model_names = {}

# ==========================================
# 3. CALCULATE SCORES & SAVE CSV
# ==========================================

final_output = []

print("⚙️  Processing governance scores (this may take a moment)...")

for uuid in use_cases_uuid_list:
    try:
        # API Call: Get Governance Completion Score Tree
        gov_response = client.get(path=f"model-manage/api/governance/completionScore?storedModelId={uuid}")
        gov_tree = gov_response.json

        # Safety Check: Ensure response is a list (valid tree)
        if not isinstance(gov_tree, list):
            continue

        # Get the Use Case Name from our lookup dict (or fetch if missing)
        use_case_name = model_names.get(uuid, "Unknown Model")

        # 1. Filter for the Root Use Case component scores only
        #    (We ignore child models/snapshots for this high-level table)
        root_component = next((item for item in gov_tree if item.get("rootId") == uuid), None)
        
        if not root_component:
            # If no governance data found for root, report 0
            final_output.append([uuid, use_case_name, "0.0% (0/0)"])
            continue

        # 2. Tally Pass/Fail results
        tests = root_component.get("tests", {})
        results = [t.get("result") for t in tests.values() if t.get("result")]
        
        total = len(results)
        pass_count = results.count("PASS")
        
        # 3. Format Score: "Percentage% (Pass/Total)"
        #    Example: "80.0% (4/5)"
        if total == 0:
            score_str = "0.0% (0/0)"
        else:
            percentage = (pass_count / total) * 100
            score_str = f"{percentage:.1f}% ({pass_count}/{total})"

        final_output.append([uuid, use_case_name, score_str])

    except Exception as e:
        print(f"⚠️ Error processing {uuid}: {e}")

# --- Save to CSV ---
output_filename = "use_case_governance_scores.csv"

if final_output:
    df = pd.DataFrame(final_output, columns=["UUID", "Use Case Name", "Governance Score"])
    df.to_csv(output_filename, index=False)
    print(f"\n🎉 Success! Report saved to: {output_filename}")
    print(df.head()) # Preview first few rows
    print(df.tail()) # Preview last few rows
else:
    print("\n⚠️ No data was processed.")