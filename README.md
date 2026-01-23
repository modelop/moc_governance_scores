<img src="https://cdn.prod.website-files.com/66205eb2534d2143f98716a4/66206a200fb95db3d2a94a26_modelop_logo.svg" width="200" alt="ModelOp Logo" />

# **Use Case Governance Score Reporter**

This script automates the retrieval of governance compliance scores for all Use Cases in your ModelOp Center inventory. It produces a simple CSV file showing the pass/fail rates for every model.

---

### **<img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/info/default/48px.svg" width="24" height="24" /> Prerequisites**

Before running the script, you must configure your environment to access the private ModelOp SDK.

#### **1. Configure Pip for Private SDK Access**

The `modelop-sdk` is hosted on ModelOp's private PyPi server. You must configure your local `pip` to access it before installation.

**Step 1: Upgrade Pip**
Run this command in your terminal:

```
python3 -m pip install --upgrade pip
```

**Step 2: Create Configuration File**

* **Mac/Linux:**
Run these commands to create the `~/.pip/pip.conf` file:


    ```bash
    mkdir -p ~/.pip
    echo "[global]
    extra-index-url = [https://modelop:opendatagroup@pypi.modelop.center/modelop/staging](https://modelop:opendatagroup@pypi.modelop.center/modelop/staging)
                    [https://modelop:opendatagroup@pypi.modelop.center/modelop/stable](https://modelop:opendatagroup@pypi.modelop.center/modelop/stable)" > ~/.pip/pip.conf

    ```


* **Windows:**
Create a file named `pip.ini` in your user's AppData folder (e.g., `C:\Users\YourName\AppData\Roaming\pip\pip.ini`) with the following content:
    ```ini
    [global]
    extra-index-url = [https://modelop:opendatagroup@pypi.modelop.center/modelop/staging](https://modelop:opendatagroup@pypi.modelop.center/modelop/staging)
                    [https://modelop:opendatagroup@pypi.modelop.center/modelop/stable](https://modelop:opendatagroup@pypi.modelop.center/modelop/stable)

    ```

2.  **Install Public Dependencies:**
    Once the SDK is configured, install the remaining libraries:
    ```bash
    pip install pandas requests modelop-sdk
    ```

---

### **<img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/settings/default/48px.svg" width="24" height="24" /> Setup & Usage**

1.  **Open the Script:**
    Open `moc_governance_scores.py` in any text editor (Notepad, VS Code, etc.).

2.  **Configuration:**
    Update the `MOC_INSTANCE_URL` variable with your specific ModelOp Center environment URL (e.g., `https://your-company.modelop.center`).

    **Authentication:**
    * **Obtain Token:** Obtain a valid **Access Token** for your environment using your organization's standard method (e.g., SSO, LDAP, or your internal API gateway). You may already be familiar with this process - for assistance, reach out to your organization's ModelOp Center System Admin for assistance.
    * **Update Script:** Modify the `authenticate()` function to accept your token directly. The script requires a valid session to proceed.

3.  **Run the Script:**
    Open your terminal or command prompt and run:

    ```bash
    python moc_governance_scores.py
    ```

---

### **<img src="https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/table_view/default/48px.svg" width="24" height="24" /> Output**

A file named **`use_case_governance_scores.csv`** will be created in the same folder.

**Example Output:**
| UUID | Use Case Name | Governance Score |
| :--- | :--- | :--- |
| 18bd00b1... | Probability of Default | **87.5% (7/8)** |
| 20385b24... | LLM Chatbot | **100.0% (5/5)** |