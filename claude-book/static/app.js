// Claude Book - Frontend JavaScript

document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const browseBtn = document.getElementById('browseBtn');
    const previewArea = document.getElementById('previewArea');
    const previewImage = document.getElementById('previewImage');
    const changeBtn = document.getElementById('changeBtn');
    const actions = document.getElementById('actions');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const resultsSection = document.getElementById('resultsSection');
    const loading = document.getElementById('loading');
    const results = document.getElementById('results');
    const error = document.getElementById('error');
    const errorMessage = document.getElementById('errorMessage');
    const retryBtn = document.getElementById('retryBtn');
    const bookCount = document.getElementById('bookCount');
    const bookList = document.getElementById('bookList');
    const recommendations = document.getElementById('recommendations');

    let selectedFile = null;

    // Event Listeners
    browseBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        fileInput.click();
    });

    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFile(e.target.files[0]);
        }
    });

    changeBtn.addEventListener('click', () => {
        resetUpload();
    });

    analyzeBtn.addEventListener('click', () => {
        analyzeBookshelf();
    });

    retryBtn.addEventListener('click', () => {
        analyzeBookshelf();
    });

    // Functions
    function handleFile(file) {
        // Validate file type
        const validTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp'];
        if (!validTypes.includes(file.type)) {
            alert('Please upload a valid image file (JPEG, PNG, GIF, or WebP)');
            return;
        }

        selectedFile = file;

        // Show preview
        const reader = new FileReader();
        reader.onload = (e) => {
            previewImage.src = e.target.result;
            uploadArea.hidden = true;
            previewArea.hidden = false;
            actions.hidden = false;
            resultsSection.hidden = true;
        };
        reader.readAsDataURL(file);
    }

    function resetUpload() {
        selectedFile = null;
        fileInput.value = '';
        uploadArea.hidden = false;
        previewArea.hidden = true;
        actions.hidden = true;
        resultsSection.hidden = true;
    }

    async function analyzeBookshelf() {
        if (!selectedFile) return;

        // Show loading state
        resultsSection.hidden = false;
        loading.hidden = false;
        results.hidden = true;
        error.hidden = true;
        analyzeBtn.disabled = true;

        try {
            const formData = new FormData();
            formData.append('file', selectedFile);

            const response = await fetch('/api/analyze?num_recommendations=5', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                const data = await response.json();
                throw new Error(data.detail || 'Analysis failed');
            }

            const data = await response.json();
            displayResults(data);

        } catch (err) {
            showError(err.message);
        } finally {
            loading.hidden = true;
            analyzeBtn.disabled = false;
        }
    }

    function displayResults(data) {
        // Display detected books
        bookCount.textContent = data.detected_books.length;
        bookList.innerHTML = '';

        if (data.detected_books.length === 0) {
            bookList.innerHTML = '<li class="no-books">No books detected in the image. Try a clearer photo with visible book spines.</li>';
        } else {
            data.detected_books.forEach(book => {
                const li = document.createElement('li');
                const confidence = book.confidence || 0;
                const confidenceClass = confidence >= 0.8 ? 'high' : '';

                li.innerHTML = `
                    <div>
                        <span class="book-title">${escapeHtml(book.title)}</span>
                        ${book.author ? `<span class="book-author"> by ${escapeHtml(book.author)}</span>` : ''}
                    </div>
                    ${confidence ? `<span class="confidence ${confidenceClass}">${Math.round(confidence * 100)}%</span>` : ''}
                `;
                bookList.appendChild(li);
            });
        }

        // Display recommendations
        recommendations.innerHTML = '';

        if (data.recommendations.length === 0) {
            recommendations.innerHTML = '<p class="no-recommendations">Upload a photo with visible books to get personalized recommendations.</p>';
        } else {
            data.recommendations.forEach(rec => {
                const div = document.createElement('div');
                div.className = 'recommendation';
                div.innerHTML = `
                    <h4>${escapeHtml(rec.title)}</h4>
                    <p class="author">by ${escapeHtml(rec.author)}</p>
                    ${rec.genre ? `<span class="genre">${escapeHtml(rec.genre)}</span>` : ''}
                    <p class="reason">${escapeHtml(rec.reason)}</p>
                `;
                recommendations.appendChild(div);
            });
        }

        results.hidden = false;
    }

    function showError(message) {
        errorMessage.textContent = message;
        error.hidden = false;
        results.hidden = true;
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
});
