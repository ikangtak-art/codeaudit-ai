const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const fileList = document.getElementById('fileList');
const auditBtn = document.getElementById('auditBtn');
const resultsSection = document.getElementById('results');
const auditResults = document.getElementById('auditResults');

let selectedFiles = [];

['dragenter', 'dragover'].forEach(e => {
    dropZone.addEventListener(e, (ev) => { ev.preventDefault(); dropZone.classList.add('dragover'); });
});
['dragleave', 'drop'].forEach(e => {
    dropZone.addEventListener(e, (ev) => { ev.preventDefault(); dropZone.classList.remove('dragover'); });
});

dropZone.addEventListener('drop', (e) => {
    const files = Array.from(e.dataTransfer.files);
    addFiles(files);
});

fileInput.addEventListener('change', (e) => {
    addFiles(Array.from(e.target.files));
});

function addFiles(files) {
    files.forEach(f => {
        if (!selectedFiles.find(sf => sf.name === f.name)) {
            selectedFiles.push(f);
        }
    });
    renderFileList();
}

function renderFileList() {
    fileList.innerHTML = selectedFiles.map((f, i) => `
        <div class="file-item">
            <i class="fas fa-file-code"></i>
            <span>${f.name}</span>
            <span style="color:var(--text2);font-size:0.8rem">(${(f.size/1024).toFixed(1)} KB)</span>
            <button onclick="removeFile(${i})" style="margin-left:auto;background:none;border:none;color:var(--danger);cursor:pointer">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `).join('');
    auditBtn.style.display = selectedFiles.length > 0 ? 'flex' : 'none';
}

function removeFile(idx) {
    selectedFiles.splice(idx, 1);
    renderFileList();
}

auditBtn.addEventListener('click', async () => {
    if (selectedFiles.length === 0) return;
    
    auditBtn.disabled = true;
    auditBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';
    
    const formData = new FormData();
    selectedFiles.forEach(f => formData.append('files', f));
    
    try {
        const resp = await fetch('/api/audit', { method: 'POST', body: formData });
        const data = await resp.json();
        displayResults(data.audits);
        resultsSection.style.display = 'block';
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    } catch (err) {
        alert('Audit failed: ' + err.message);
    } finally {
        auditBtn.disabled = false;
        auditBtn.innerHTML = '<i class="fas fa-shield-alt"></i> Start Security Audit';
    }
});

function displayResults(audits) {
    auditResults.innerHTML = audits.map(a => `
        <div class="result-card">
            <h3><i class="fas fa-file-code"></i> ${a.filename} <span class="lang-badge">${a.language}</span></h3>
            <div style="display:flex;gap:1rem;margin-bottom:1rem">
                <div>Risk Score: <strong style="color:${a.risk_score >= 80 ? 'var(--danger)' : a.risk_score >= 60 ? 'var(--warning)' : 'var(--success)'}">${a.risk_score}/100</strong></div>
                <div>Vulnerabilities: <strong>${a.vulns_found}</strong></div>
            </div>
            ${(a.result?.vulnerabilities || []).map(v => `
                <div class="vuln-item ${v.severity?.toLowerCase() || 'medium'}">
                    <div class="vuln-header">
                        <strong>${v.type}</strong>
                        <span class="severity ${v.severity?.toLowerCase() || 'medium'}">${v.severity}</span>
                    </div>
                    <p style="color:var(--text2);font-size:0.9rem">${v.description}</p>
                    ${v.line ? `<p style="color:var(--text2);font-size:0.8rem">Line: ${v.line}</p>` : ''}
                    ${v.fix ? `<div class="vuln-fix"><i class="fas fa-wrench"></i>${v.fix}</div>` : ''}
                </div>
            `).join('')}
            ${a.result?.summary ? `<p style="margin-top:1rem;color:var(--text2)"><strong>Summary:</strong> ${a.result.summary}</p>` : ''}
        </div>
    `).join('');
}
