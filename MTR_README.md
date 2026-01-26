<img src="https://cdn.prod.website-files.com/66205eb2534d2143f98716a4/66206a200fb95db3d2a94a26_modelop_logo.svg" width="200" alt="ModelOp Logo" />

# **Governance Score Monitor**

This script is a custom **ModelOp Center Monitor** designed to run within a ModelOp runtime environment. It automates the calculation of governance scores for your entire Use Case inventory and generates visualization payloads for the ModelOp Dashboard.

---

### **<img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/info/default/48px.svg" width="24" height="24" /> Overview**

When attached to a Monitoring Job, this script performs the following:
1.  **Inventory Scan:** Fetches all unique Use Cases in the environment.
2.  **Score Calculation:** Computes the Governance Score (Passing Controls / Total Controls) for each Use Case.
3.  **Visualization Output:**
    * **Donut Charts:** Generates a pass/fail breakdown chart for *every* individual Use Case.
    * **Timeline Graph:** Plots the aggregate Governance Score over time for *all* Use Cases on a single timeline.

---

### **<img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/settings/default/48px.svg" width="24" height="24" /> Configuration**

This monitor requires specific **Job Parameters** to authenticate and fetch data. You must provide these when creating the Job in ModelOp Center.

| Parameter Name | Description | Example |
| :--- | :--- | :--- |
| `MOC_INSTANCE_URL` | The base URL of your ModelOp Center environment. | `https://your-company.modelop.center` |
| `MOC_USERNAME` | Service account or username for API access. | `admin@modelop.com` |
| `MOC_PASSWORD` | Password or Secret for the account. | `********` |

> **Security Note:** In a production environment, it is recommended to manage credentials via ModelOp's **Secrets Management** rather than plain text parameters, if available.

---

### **<img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/build/default/48px.svg" width="24" height="24" /> Prerequisites**

The runtime environment (or local testing environment) requires the following Python packages:

1.  **Public Packages:**
    ```bash
    pip install pandas requests
    ```

2.  **Private ModelOp SDK:**
    * This script utilizes `modelop-sdk` and `modelop.utils`.
    * **Action Required:** Ensure the environment is configured to pull from ModelOp's private PyPi repository, or that the `.whl` file is installed.

---

### **<img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/monitoring/default/48px.svg" width="24" height="24" /> Output Structure**

[cite_start]The script outputs a JSON dictionary containing visualization configurations compatible with the ModelOp Dashboard[cite: 5].

#### **1. Generic Donut Charts**
* **Purpose:** Visualizes the Pass/Fail ratio for a specific Use Case.
* **Key Format:** `[UseCaseName]_donut` (Sanitized)
* **Visual:** Green segment for "Passing Controls", Red segment for "Failing Controls".

#### **2. Timeline Graph**
* **Purpose:** Tracks the Governance Score (%) of all Use Cases over time.
* **Key:** `governance_score_timeline`
* **Visual:** A multi-series line graph where the X-axis is the timestamp of the job run, and the Y-axis is the compliance percentage.

---

### **<img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/play_circle/default/48px.svg" width="24" height="24" /> Local Testing**

You can test this script locally before deploying it to ModelOp Center.

1.  Open `gov_score_monitor.py`.
2.  Scroll to the `main()` function at the bottom.
3.  Update the `test_params` dictionary with your actual environment URL and credentials.
4.  Run the script:
    ```bash
    python mtr_gov_scores.py
    ```
5.  Review the console output to verify that:
    * Authentication is successful.
    * Inventory is fetched.
    * JSON output contains keys like `*_donut` and `governance_score_timeline`.