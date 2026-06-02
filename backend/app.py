from flask import Flask, request, jsonify
from flask_cors import CORS
from database import init_db, get_db, SessionLocal, ResumeAnalysis
from analyzer import extract_text, analyze_resume
import os

app = Flask(__name__)
# Enable CORS so frontend can hit the API
CORS(app)

# Initialize the SQLite database
init_db()

@app.route('/api/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        return jsonify({'error': 'No resume file provided'}), 400
    
    job_description = request.form.get('job_description')
    if not job_description:
        return jsonify({'error': 'No job description provided'}), 400

    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400

    if not (file.filename.lower().endswith('.pdf') or file.filename.lower().endswith('.docx')):
        return jsonify({'error': 'Only PDF and DOCX files are supported'}), 400

    try:
        # Extract text from file stream directly
        resume_text = extract_text(file, file.filename)
        
        # Analyze the text against JD
        score, matched_keywords, missing_keywords, suggestions = analyze_resume(resume_text, job_description)

        # Save to DB
        db = SessionLocal()
        new_analysis = ResumeAnalysis(
            filename=file.filename,
            job_description=job_description,
            resume_text=resume_text,
            match_score=score,
            matched_keywords=",".join(matched_keywords),
            missing_keywords=",".join(missing_keywords)
        )
        db.add(new_analysis)
        db.commit()
        db.refresh(new_analysis)
        db.close()

        return jsonify({
            'success': True,
            'filename': file.filename,
            'score': score,
            'matched_keywords': matched_keywords,
            'missing_keywords': missing_keywords,
            'suggestions': suggestions
        })
    except Exception as e:
        print("Error during analysis:", str(e))
        return jsonify({'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def history():
    db = SessionLocal()
    records = db.query(ResumeAnalysis).order_by(ResumeAnalysis.created_at.desc()).limit(10).all()
    results = []
    for r in records:
        results.append({
            'id': r.id,
            'filename': r.filename,
            'score': r.match_score,
            'created_at': r.created_at.isoformat()
        })
    db.close()
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
