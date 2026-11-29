# Pilot development

All application code, configuration, tests, assets and documentation belong in this folder. Treat the surrounding research documents and `sources/` as read-only.

After each completed code update, run the relevant checks, commit the intended files and push branch `pilot-study` to `origin`. Do not publish participant records, secrets, copyrighted rulebook PDFs, or source research documents. Keep the demo on `main` intact.

Use the 7 November 2026 Ana Maria revised questionnaire and source register. English wording is the reference. Chinese translations and explicitly identified pilot-specific measures require review before recruitment. Do not silently substitute scale items or add AI assistance to this pilot.

For generated teaching illustrations containing instructional words, create English and Simplified Chinese variants and select the asset using the participant language. Keep product brand names unchanged; numeral-only diagrams may be shared.

Before finishing any website update, verify that the deployed Streamlit app actually runs after the push: start/resume a session, exercise the changed pages and buttons, and reach the end of the preview flow without an exception. Local tests or a successful Git push alone are not sufficient. Test hot updates as well as clean starts. If a verification tool fails, use another available method and continue investigating; explicitly report an unresolved live blocker instead of claiming completion.
