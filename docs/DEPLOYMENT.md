# GitHub and Streamlit deployment checklist

1. Keep a backup of your working project. Copy `.gitignore`, `requirements.txt`, `.streamlit/config.toml`, `runtime.txt`, `README.md`, and `docs/` from this package into its root.
2. Confirm the app runs locally: `python -m streamlit run app.py`.
3. Check files for secrets, real plant data, personal information and large binaries. `.gitignore` intentionally excludes `.venv` and local maintenance notes. Consider Git LFS or an artifact build workflow for large model/data files.
4. Initialize and commit:

```powershell
git init
git add .
git status
git commit -m "Initial synthetic turbine AI demo"
```

5. Create an empty **private** GitHub repository first; review contents before making it public. Add your own repository URL:

```powershell
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

6. In Streamlit Community Cloud, connect GitHub, choose the repository and `main` branch, set entry point `app.py`, and deploy. Confirm the deployment supports your chosen Python/TensorFlow versions and artifact sizes. If it cannot install TensorFlow or load models within resource limits, reduce dependencies or use a host with more memory; do not pretend live inference is available.
7. Check every page, Start/Pause/Reset, synthetic fault injection, saved prediction plots, and missing-file messages. Re-test on a fresh browser session.
8. Cloud file writes may disappear on restart or be shared between users. For a public demo, disable or label maintenance persistence as ephemeral and avoid personal information.

**Stop criteria:** Do not publish if real data, credentials, unsupported model artifacts, or failing critical app pages are present.
