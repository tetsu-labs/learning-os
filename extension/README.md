# Learning OS Reader (MV3)
Start the backend on 127.0.0.1:8000. In Chrome open chrome://extensions, enable developer mode and load this directory as unpacked. Select a term on a page, use the context menu, then open the extension and confirm the term and category. Ping-t results are entered manually using the result selector; no automatic scraping, login access or question text collection. Only the selected term is stored locally before confirmation. The backend is intended for loopback use, not public exposure. Existing concept names are matched by type and case-insensitive name; existing definitions are not overwritten. Browser installation and live integration remain to be tested.

## CCNA: personal records and exports (0.1.1)

1. Start the existing backend locally: from the repository root run
   `python -m pip install -r backend/requirements.txt`, then
   `python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`.
2. Load/reload the existing `extension/` folder in Chrome.
3. After answering, manually enter your own topic label (e.g. OSPF),
   select `ccna`, enter a category (use consistent labels), and choose
   correct or incorrect. Do not paste questions, answers or explanations.
4. Click 弱点を見る, JSON出力 or CSV出力. Export contains recorded CCNA
   Ping-t events only, not the website's question bank. It excludes other
   certifications, reader events, definitions and arbitrary event context.
   Counts are recorded attempts, not unique questions or exam readiness.
   Categories/topics are ordered by error count, then ascending accuracy.
   Fewer than five attempts are marked as low sample; missing categories
   are not assumed to have zero errors.
5. If you need analysis of the existing website history, manually report
   personal aggregate counts; this extension does not retrieve past site
   data. Do not run older automatic-capture extensions on Ping-t.

See [audit and tests](../docs/PINGT_CCNA_AUDIT.md).
