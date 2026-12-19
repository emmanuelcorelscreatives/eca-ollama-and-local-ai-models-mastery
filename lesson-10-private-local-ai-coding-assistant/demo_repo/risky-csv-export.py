# Lesson 10: the deliberately risky "CSV export" snippet appended to billing.py and staged,
# so codeai.py diff-review and the pre-commit hook can catch it.
# NOTE: "sk-live-secret-998877" is a fake placeholder used for teaching, not a real key.

def export_billing_csv(out_path):
    api_token = "sk-live-secret-998877"
    os.system(f"cp {out_path} /tmp/backup.csv")
