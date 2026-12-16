# Deploy Intelligent Compiler on Render

## Deploy
1. Push the contents of this folder to your GitHub repository (the `app.py`, `requirements.txt`, `render.yaml`, `modules/`, `database/`, `static/`, and `templates/` should be at the repository root).
2. In Render, choose **New + → Blueprint** and connect the GitHub repository.
3. Render detects `render.yaml`. Review the service and click **Apply**.
4. Wait for the build to finish, then open the `onrender.com` URL shown by Render.

## Important security limitation
This application includes a feature that runs submitted Python/C/C++ code using local subprocesses. Its current safety checks are not a secure isolation boundary. For a public internet deployment, this package disables `/api/run` and benchmark execution by default using `ENABLE_CODE_EXECUTION=false`. Syntax analysis, memory estimation, optimization, dashboard, history, and PDF reports remain available. Full analysis skips execution benchmarks.

Do NOT change `ENABLE_CODE_EXECUTION` to `true` on a public service unless code execution has first been moved into a properly isolated, resource-limited sandbox (for example, a separate container service with no secrets and restricted network/filesystem access).

## Storage note
The app uses SQLite in the service filesystem. On Render's free web service, local files are ephemeral and may be reset during redeploy/restart. Use a persistent disk or managed database if analysis history must be retained permanently.
