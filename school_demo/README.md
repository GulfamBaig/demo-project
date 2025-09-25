# School Management Streamlit Demo

This is a lightweight Streamlit demo app to showcase a simple school management system.

## Files
- `streamlit_school_demo.py` : Main Streamlit app
- `students.csv` : Sample students dataset
- `marks.csv` : Sample marks dataset
- `requirements.txt` : Python dependencies
- `.env.example` : Example env vars for Twilio (optional)

## How to run (Windows)
1. Open Command Prompt and go to project folder
   ```bash
   cd %USERPROFILE%\Desktop\chatbot-project
   ```
2. Create & activate venv (if not already)
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
4. Run Streamlit app
   ```bash
   streamlit run streamlit_school_demo.py
   ```

## Notes
- This is a demo with local CSV storage. For production use a proper database and secure authentication.
- For real SMS integration replace simulated SMS with Twilio code and add keys to `.env`.
