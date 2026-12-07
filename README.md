# Victoria Health Search

Victoria is a Python/Flask, HTML, CSS, and JavaScript chat interface that helps
find Google Search results about women's and girls' health. It returns links
filtered to selected health-information domains, including Women's Health,
NHS, WHO, MedlinePlus, CDC, and ACOG.

This project does not generate medical answers or diagnose conditions. Google
receives the search query only when the user opens a results link. Users should
avoid putting names or other identifying details in their searches. For urgent
symptoms, contact local emergency services rather than relying on search.

## Run on Windows

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open <http://127.0.0.1:5000> while the Python app is running. No Google API key
is needed to generate the search links.

## Run tests

```powershell
.\.venv\Scripts\python.exe -m unittest .\test_app.py -v
```

This Flask app needs a Python host; GitHub Pages alone cannot run the Python
backend.
