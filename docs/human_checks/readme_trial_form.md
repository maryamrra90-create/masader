# Setup test: a classmate starts Masader from the README only

Purpose: proposal criterion M8, "another person can reproduce the development environment in under 30 minutes".
The classmate uses **only** `README.md` from the submitted `masader-source.zip`. MRA watches and does not help
unless the classmate is stuck for more than 5 minutes. Every time MRA helps, it counts as a correction.

**What the classmate needs:** a laptop with Docker Desktop (or Docker Engine with Compose) and Python 3.12, and
the file `masader-source.zip`. No API key: the example runs in simulated mode.

**Steps for the classmate:**
1. Unzip `masader-source.zip` and open `README.md`.
2. Follow the "Install" and "Run" sections until the UI answers at http://127.0.0.1:8000.
3. Create an API key as the README says.
4. Press **Request brief** on the pre-filled Hormuz example (README "Run") and open the delivered brief.
5. Run the test command given in the README (`make test-fast` is enough).

**Form (MRA fills it in while watching):**

| Field | Value |
|-------|-------|
| Classmate name |  |
| Date |  |
| Computer and operating system |  |
| Docker version (`docker --version`) |  |
| Start time (step 1) |  |
| Time the API answered (step 2) |  |
| Time the brief was delivered (step 4) |  |
| Total minutes (step 1 to step 4) |  |
| Tests passed (step 5), for example "98 passed" |  |
| Corrections needed (what was unclear or wrong, and what MRA said) |  |
| README changes made afterwards |  |
| Classmate's signature |  |

**After the test:** save the filled-in form (a photo is fine) as `implementation/setup_test.pdf` or `.jpg`.
Tell Claude the times and corrections. Claude will put them in the report (M8) and fix the README if a step was
unclear. If the total is over 30 minutes, the report will say so.
