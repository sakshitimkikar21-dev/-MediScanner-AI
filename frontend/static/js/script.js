document.addEventListener('DOMContentLoaded', () => {
    const uploadForm = document.getElementById('uploadForm');
    const resultSection = document.getElementById('resultSection');
    const summaryText = document.getElementById('summaryText');
    const playVoiceBtn = document.getElementById('playVoiceBtn');
    const downloadPdfBtn = document.getElementById('downloadPdfBtn');
    
    let currentSummary = '';
    let currentLanguage = 'English';
    let currentReportId = null;

    if (uploadForm) {
        uploadForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(uploadForm);
            
            // Show loading state
            summaryText.innerHTML = '<div style="text-align:center; padding: 20px;"><i class="fas fa-spinner fa-spin fa-2x"></i><p>Analyzing your report... This may take a few seconds.</p></div>';
            resultSection.style.display = 'block';
            resultSection.scrollIntoView({ behavior: 'smooth' });
            
            try {
                const response = await fetch('/upload', {
                    method: 'POST',
                    body: formData
                });
                const data = await response.json();
                
                if (data.success) {
                    currentSummary = data.summary;
                    currentLanguage = data.language;
                    currentReportId = data.id;

                    // Parse Structured Summary
                    const summaryLines = currentSummary.split('\n');
                    let summaryHTML = '<div class="report-results">';
                    
                    summaryLines.forEach(line => {
                        if (line.includes(':')) {
                            const [key, ...valParts] = line.split(':');
                            const val = valParts.join(':').trim();
                            const iconMap = {
                                'Patient Name': 'fa-user',
                                'Report Type': 'fa-file-medical-alt',
                                'Summary': 'fa-info-circle',
                                'Condition': 'fa-heartbeat',
                                'Recommended Food': 'fa-apple-alt',
                                'Avoid Food': 'fa-exclamation-triangle'
                            };
                            
                            // Color Coding for Condition
                            let extraStyle = '';
                            if (line.toLowerCase().includes('condition')) {
                                if (line.includes('✅') || line.toLowerCase().includes('good')) extraStyle = 'status-green';
                                else if (line.includes('⚠️') || line.toLowerCase().includes('moderate')) extraStyle = 'status-yellow';
                                else if (line.includes('❌') || line.toLowerCase().includes('attention')) extraStyle = 'status-red';
                            }
                            
                            // Style for Avoid Food
                            if (line.toLowerCase().includes('avoid food')) {
                                summaryHTML += `<div class="food-section-avoid"><strong><i class="fas fa-ban"></i> ${key}:</strong> <p>${val}</p></div>`;
                            } else if (line.toLowerCase().includes('recommended food')) {
                                summaryHTML += `<div class="food-section"><strong><i class="fas fa-apple-alt"></i> ${key}:</strong> <p>${val}</p></div>`;
                            } else {
                                summaryHTML += `<p><strong><i class="fas ${iconMap[key.trim()] || 'fa-check-circle'}"></i> ${key}:</strong> <span class="${extraStyle}">${val}</span></p>`;
                            }
                        } else if (line.trim()) {
                            summaryHTML += `<p>${line}</p>`;
                        }
                    });
                    
                    summaryHTML += '</div>';
                    summaryText.innerHTML = summaryHTML;
                    
                    downloadPdfBtn.href = `/download_pdf/${currentReportId}`;
                    downloadPdfBtn.style.display = 'inline-block';
                    playVoiceBtn.style.display = 'inline-block';
                } else {
                    summaryText.innerHTML = `<p style="color:red;">Error: ${data.message || 'Analysis failed'}</p>`;
                }
            } catch (err) {
                summaryText.innerHTML = '<p style="color:red;">An error occurred during analysis. Please try again.</p>';
                console.error(err);
            }
        });
    }

    if (playVoiceBtn) {
        playVoiceBtn.addEventListener('click', async () => {
            const originalText = playVoiceBtn.innerHTML;
            playVoiceBtn.disabled = true;
            playVoiceBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating...';
            
            try {
                const response = await fetch('/get_voice', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: currentSummary, language: currentLanguage })
                });
                const data = await response.json();
                
                if (data.success) {
                    const audio = new Audio(data.file_url);
                    audio.play();
                }
            } catch (err) {
                console.error('Voice playback error:', err);
            } finally {
                playVoiceBtn.disabled = false;
                playVoiceBtn.innerHTML = originalText;
            }
        });
    }
});
