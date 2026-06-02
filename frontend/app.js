document.addEventListener('DOMContentLoaded', () => {
    // UI Elements
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('resume-upload');
    const fileNameDisplay = document.getElementById('file-name');
    const jobDescriptionInput = document.getElementById('job-description');
    
    const analyzeBtn = document.getElementById('analyze-btn');
    const btnText = analyzeBtn.querySelector('span');
    const spinner = document.getElementById('spinner');
    
    const inputSection = document.getElementById('input-section');
    const resultsSection = document.getElementById('results-section');
    const backBtn = document.getElementById('back-btn');
    
    // Results Elements
    const scoreCircle = document.getElementById('score-circle');
    const scoreText = document.getElementById('score-text');
    const matchedKeywordsContainer = document.getElementById('matched-keywords');
    const missingKeywordsContainer = document.getElementById('missing-keywords');
    const suggestionsList = document.getElementById('suggestions-list');

    let selectedFile = null;

    // --- Drag and Drop Logic ---
    dropZone.addEventListener('click', () => fileInput.click());

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('dragover'), false);
    });

    dropZone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    });

    fileInput.addEventListener('change', function() {
        handleFiles(this.files);
    });

    function handleFiles(files) {
        if (files.length > 0) {
            const file = files[0];
            const validTypes = ['.pdf', '.docx'];
            const fileExtension = file.name.substring(file.name.lastIndexOf('.')).toLowerCase();
            
            if (validTypes.includes(fileExtension)) {
                selectedFile = file;
                fileNameDisplay.innerHTML = `Selected: <span class="highlight">${file.name}</span>`;
            } else {
                alert('Please upload a PDF or DOCX file.');
                selectedFile = null;
                fileNameDisplay.innerHTML = `Drag & drop your PDF or DOCX here<br>or <span class="highlight">browse files</span>`;
            }
        }
    }

    // --- Analysis Logic ---
    analyzeBtn.addEventListener('click', async () => {
        const jd = jobDescriptionInput.value.trim();
        
        if (!jd) {
            alert('Please paste a job description.');
            return;
        }
        if (!selectedFile) {
            alert('Please upload a resume (PDF/DOCX).');
            return;
        }

        // Set loading state
        analyzeBtn.disabled = true;
        btnText.classList.add('hidden');
        spinner.classList.remove('hidden');

        const formData = new FormData();
        formData.append('resume', selectedFile);
        formData.append('job_description', jd);

        try {
            // Point to local Flask server
            const response = await fetch('http://127.0.0.1:5000/api/analyze', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.error) {
                alert('Error: ' + data.error);
            } else {
                displayResults(data);
            }
        } catch (error) {
            console.error('Analysis failed:', error);
            alert('Failed to connect to the analysis server. Make sure the backend is running.');
        } finally {
            // Reset loading state
            analyzeBtn.disabled = false;
            btnText.classList.remove('hidden');
            spinner.classList.add('hidden');
        }
    });

    function displayResults(data) {
        // Toggle UI
        inputSection.classList.add('hidden');
        resultsSection.classList.remove('hidden');

        // Animate circular progress
        const targetScore = Math.round(data.score);
        scoreText.textContent = '0%';
        let currentScore = 0;
        
        let color = '#ef4444'; // Red
        if (targetScore > 70) color = '#10b981'; // Green
        else if (targetScore > 40) color = '#f59e0b'; // Yellow

        // Animate score from 0 to target
        const interval = setInterval(() => {
            if (currentScore >= targetScore) {
                clearInterval(interval);
            } else {
                currentScore++;
                scoreText.textContent = `${currentScore}%`;
                scoreText.style.color = color;
                scoreCircle.style.background = `conic-gradient(${color} ${currentScore * 3.6}deg, rgba(255,255,255,0.1) 0deg)`;
            }
        }, 15);

        // Populate matched keywords
        matchedKeywordsContainer.innerHTML = '';
        if (data.matched_keywords && data.matched_keywords.length > 0) {
            data.matched_keywords.forEach(keyword => {
                const span = document.createElement('span');
                span.className = 'badge match';
                span.textContent = keyword;
                matchedKeywordsContainer.appendChild(span);
            });
        } else {
            matchedKeywordsContainer.innerHTML = '<span class="text-muted">No keywords matched.</span>';
        }

        // Populate missing keywords
        missingKeywordsContainer.innerHTML = '';
        if (data.missing_keywords && data.missing_keywords.length > 0) {
            // Show only top 15 missing words so it doesn't flood the UI
            const topMissing = data.missing_keywords.slice(0, 15);
            topMissing.forEach(keyword => {
                const span = document.createElement('span');
                span.className = 'badge missing';
                span.textContent = keyword;
                missingKeywordsContainer.appendChild(span);
            });
            if (data.missing_keywords.length > 15) {
                const  span = document.createElement('span');
                span.className = 'badge missing';
                span.textContent = `+${data.missing_keywords.length - 15} more`;
                missingKeywordsContainer.appendChild(span);
            }
        } else {
            missingKeywordsContainer.innerHTML = '<span class="text-muted">No missing key requirements found!</span>';
        }

        // Populate suggestions
        suggestionsList.innerHTML = '';
        if (data.suggestions && data.suggestions.length > 0) {
            data.suggestions.forEach(suggestion => {
                const li = document.createElement('li');
                li.textContent = suggestion;
                suggestionsList.appendChild(li);
            });
        } else {
            const li = document.createElement('li');
            li.textContent = 'No suggestions available.';
            suggestionsList.appendChild(li);
        }
    }

    // --- Reset ---
    backBtn.addEventListener('click', () => {
        resultsSection.classList.add('hidden');
        inputSection.classList.remove('hidden');
        
        // Reset score visuals
        scoreText.textContent = '0%';
        scoreCircle.style.background = `conic-gradient(var(--success) 0deg, rgba(255,255,255,0.1) 0deg)`;
        scoreText.style.color = 'white';
    });
});
