<img src="https://cdn.prod.website-files.com/66205eb2534d2143f98716a4/66206a200fb95db3d2a94a26_modelop_logo.svg" width="200" alt="ModelOp Logo" />

# **Use Case Governance Score Reporter**

This script automates the retrieval of governance compliance scores for all Use Cases in your ModelOp Center inventory. It produces a simple CSV file showing the pass/fail rates for every model.

---

### **<img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/info/default/48px.svg" width="24" height="24" /> Prerequisites**

Before running the script, ensure you have Python installed along with the required libraries.

1.  **Install Dependencies:**
    ```bash
    pip install pandas requests modelop-sdk
    ```

    > **Note:** If `pip` cannot find `modelop-sdk`, you may need to configure your pip settings to point to the ModelOp Private PyPi server. Please contact your ModelOp Customer Success representative for these configuration steps.

---

### **<img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/settings/default/48px.svg" width="24" height="24" /> Setup & Usage**

1.  **Open the Script:**
    Open `use_case_governance_scores.py` in any text editor (Notepad, VS Code, etc.).

2.  **Configure Credentials:**
    Edit the top section of the file with your specific environment details:

    ```python
    # ==========================================
    # 1. CONFIGURATION (Edit this section)
    # ==========================================
    MOC_INSTANCE_URL = "[https://your-environment.modelop.center](https://your-environment.modelop.center)"
    USERNAME = "your.email@company.com"
    PASSWORD = "your-password"
    ```

3.  **Authentication Method (Important):**
    The script defaults to using the standard `/gocli/token` endpoint with a username and password.
    
    * **If your organization uses custom authentication** (e.g., SSO, SAML, or specific headers), you may need to edit the `authenticate()` function in the script to use the correct method for obtaining your Access Token.

4.  **Run the Script:**
    Open your terminal or command prompt and run:

    ```bash
    python use_case_governance_scores.py
    ```

---

### **<img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/table_view/default/48px.svg" width="24" height="24" /> Output**

A file named **`use_case_governance_scores.csv`** will be created in the same folder.

**Example Output:**
| UUID | Use Case Name | Governance Score |
| :--- | :--- | :--- |
| 18bd00b1... | Probability of Default | **87.5% (7/8)** |
| 20385b24... | LLM Chatbot | **100.0% (5/5)** |