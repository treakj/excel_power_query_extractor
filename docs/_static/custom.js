// Custom JavaScript for Excel Power Query Extractor Documentation

document.addEventListener('DOMContentLoaded', function() {
    // Add copy functionality to code blocks
    addCopyButtons();
    
    // Add search functionality enhancements
    enhanceSearch();
    
    // Add interactive configuration generator
    addConfigGenerator();
    
    // Add version switcher
    addVersionSwitcher();
    
    // Add feedback widget
    addFeedbackWidget();
    
    // Add analytics tracking
    initAnalytics();
});

/**
 * Add copy buttons to code blocks
 */
function addCopyButtons() {
    const codeBlocks = document.querySelectorAll('pre');
    
    codeBlocks.forEach(function(block) {
        // Skip if already has copy button
        if (block.querySelector('.copybtn')) return;
        
        const button = document.createElement('button');
        button.className = 'copybtn';
        button.textContent = 'Copy';
        button.setAttribute('aria-label', 'Copy code to clipboard');
        
        button.addEventListener('click', function() {
            const code = block.querySelector('code') || block;
            const text = code.textContent;
            
            navigator.clipboard.writeText(text).then(function() {
                button.textContent = 'Copied!';
                button.style.backgroundColor = '#27AE60';
                
                setTimeout(function() {
                    button.textContent = 'Copy';
                    button.style.backgroundColor = '#2980B9';
                }, 2000);
            }).catch(function(err) {
                console.error('Failed to copy text: ', err);
                button.textContent = 'Failed';
                button.style.backgroundColor = '#E74C3C';
                
                setTimeout(function() {
                    button.textContent = 'Copy';
                    button.style.backgroundColor = '#2980B9';
                }, 2000);
            });
        });
        
        block.style.position = 'relative';
        button.style.position = 'absolute';
        button.style.top = '8px';
        button.style.right = '8px';
        
        block.appendChild(button);
    });
}

/**
 * Enhance search functionality
 */
function enhanceSearch() {
    const searchInput = document.querySelector('input[name="q"]');
    if (!searchInput) return;
    
    // Add search suggestions
    const suggestions = [
        'installation',
        'getting started',
        'CLI commands',
        'API reference',
        'security scanning',
        'batch processing',
        'configuration',
        'troubleshooting',
        'M language',
        'Power Query'
    ];
    
    const datalist = document.createElement('datalist');
    datalist.id = 'search-suggestions';
    
    suggestions.forEach(function(suggestion) {
        const option = document.createElement('option');
        option.value = suggestion;
        datalist.appendChild(option);
    });
    
    searchInput.setAttribute('list', 'search-suggestions');
    searchInput.parentNode.appendChild(datalist);
    
    // Add search history
    const searchHistory = JSON.parse(localStorage.getItem('epqe-search-history') || '[]');
    
    searchInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            const query = this.value.trim();
            if (query && !searchHistory.includes(query)) {
                searchHistory.unshift(query);
                if (searchHistory.length > 10) {
                    searchHistory.pop();
                }
                localStorage.setItem('epqe-search-history', JSON.stringify(searchHistory));
            }
        }
    });
}

/**
 * Add interactive configuration generator
 */
function addConfigGenerator() {
    const configSections = document.querySelectorAll('.config-generator');
    
    configSections.forEach(function(section) {
        const form = document.createElement('form');
        form.className = 'config-form';
        
        const fields = JSON.parse(section.dataset.fields || '[]');
        
        fields.forEach(function(field) {
            const div = document.createElement('div');
            div.className = 'config-field';
            
            const label = document.createElement('label');
            label.textContent = field.label;
            label.setAttribute('for', field.name);
            
            let input;
            if (field.type === 'select') {
                input = document.createElement('select');
                field.options.forEach(function(option) {
                    const opt = document.createElement('option');
                    opt.value = option.value;
                    opt.textContent = option.label;
                    input.appendChild(opt);
                });
            } else {
                input = document.createElement('input');
                input.type = field.type || 'text';
            }
            
            input.name = field.name;
            input.id = field.name;
            input.value = field.default || '';
            
            if (field.description) {
                const desc = document.createElement('small');
                desc.textContent = field.description;
                desc.className = 'field-description';
                div.appendChild(desc);
            }
            
            div.appendChild(label);
            div.appendChild(input);
            form.appendChild(div);
        });
        
        const generateBtn = document.createElement('button');
        generateBtn.type = 'button';
        generateBtn.textContent = 'Generate Configuration';
        generateBtn.className = 'btn btn-primary';
        
        generateBtn.addEventListener('click', function() {
            const config = {};
            const formData = new FormData(form);
            
            for (let [key, value] of formData.entries()) {
                config[key] = value;
            }
            
            const yamlOutput = generateYAML(config);
            showConfigOutput(yamlOutput);
        });
        
        form.appendChild(generateBtn);
        section.appendChild(form);
    });
}

/**
 * Generate YAML configuration from form data
 */
function generateYAML(config) {
    let yaml = '# Generated Excel Power Query Extractor Configuration\n\n';
    
    for (let [key, value] of Object.entries(config)) {
        const parts = key.split('.');
        if (parts.length === 2) {
            yaml += `${parts[0]}:\n  ${parts[1]}: ${value}\n\n`;
        } else {
            yaml += `${key}: ${value}\n`;
        }
    }
    
    return yaml;
}

/**
 * Show configuration output
 */
function showConfigOutput(yaml) {
    const modal = document.createElement('div');
    modal.className = 'config-modal';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>Generated Configuration</h3>
                <button class="modal-close">&times;</button>
            </div>
            <div class="modal-body">
                <pre><code class="language-yaml">${yaml}</code></pre>
                <button class="btn btn-primary copy-config">Copy Configuration</button>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    
    // Close modal functionality
    modal.querySelector('.modal-close').addEventListener('click', function() {
        document.body.removeChild(modal);
    });
    
    modal.addEventListener('click', function(e) {
        if (e.target === modal) {
            document.body.removeChild(modal);
        }
    });
    
    // Copy functionality
    modal.querySelector('.copy-config').addEventListener('click', function() {
        navigator.clipboard.writeText(yaml).then(function() {
            this.textContent = 'Copied!';
            setTimeout(() => {
                this.textContent = 'Copy Configuration';
            }, 2000);
        }.bind(this));
    });
}

/**
 * Add version switcher
 */
function addVersionSwitcher() {
    const versions = ['1.0.0', '0.9.0', '0.8.0'];
    const currentVersion = '1.0.0';
    
    const switcher = document.createElement('div');
    switcher.className = 'version-switcher';
    switcher.innerHTML = `
        <label for="version-select">Version:</label>
        <select id="version-select">
            ${versions.map(v => `<option value="${v}" ${v === currentVersion ? 'selected' : ''}>${v}</option>`).join('')}
        </select>
    `;
    
    const sidebar = document.querySelector('.wy-nav-side');
    if (sidebar) {
        sidebar.appendChild(switcher);
    }
    
    switcher.querySelector('select').addEventListener('change', function() {
        const selectedVersion = this.value;
        if (selectedVersion !== currentVersion) {
            window.location.href = `/${selectedVersion}/`;
        }
    });
}

/**
 * Add feedback widget
 */
function addFeedbackWidget() {
    const widget = document.createElement('div');
    widget.className = 'feedback-widget';
    widget.innerHTML = `
        <div class="feedback-tab">Feedback</div>
        <div class="feedback-content" style="display: none;">
            <h4>Was this page helpful?</h4>
            <div class="feedback-buttons">
                <button class="btn btn-success" data-feedback="yes">Yes</button>
                <button class="btn btn-danger" data-feedback="no">No</button>
            </div>
            <textarea placeholder="Additional comments (optional)" rows="3"></textarea>
            <button class="btn btn-primary submit-feedback">Submit</button>
        </div>
    `;
    
    document.body.appendChild(widget);
    
    const tab = widget.querySelector('.feedback-tab');
    const content = widget.querySelector('.feedback-content');
    
    tab.addEventListener('click', function() {
        const isVisible = content.style.display !== 'none';
        content.style.display = isVisible ? 'none' : 'block';
    });
    
    widget.querySelectorAll('[data-feedback]').forEach(function(btn) {
        btn.addEventListener('click', function() {
            const feedback = this.dataset.feedback;
            submitFeedback(feedback, widget.querySelector('textarea').value);
        });
    });
    
    widget.querySelector('.submit-feedback').addEventListener('click', function() {
        const textarea = widget.querySelector('textarea');
        submitFeedback('comment', textarea.value);
        textarea.value = '';
    });
}

/**
 * Submit feedback
 */
function submitFeedback(type, comment) {
    const feedback = {
        type: type,
        comment: comment,
        page: window.location.pathname,
        timestamp: new Date().toISOString(),
        userAgent: navigator.userAgent
    };
    
    // Store feedback locally (in a real implementation, this would be sent to a server)
    const feedbackHistory = JSON.parse(localStorage.getItem('epqe-feedback') || '[]');
    feedbackHistory.push(feedback);
    localStorage.setItem('epqe-feedback', JSON.stringify(feedbackHistory));
    
    // Show thank you message
    const widget = document.querySelector('.feedback-widget');
    const content = widget.querySelector('.feedback-content');
    content.innerHTML = '<p>Thank you for your feedback!</p>';
    
    setTimeout(function() {
        content.style.display = 'none';
    }, 3000);
}

/**
 * Initialize analytics
 */
function initAnalytics() {
    // Track page views
    if (typeof gtag !== 'undefined') {
        gtag('config', 'GA_MEASUREMENT_ID', {
            page_title: document.title,
            page_location: window.location.href
        });
    }
    
    // Track documentation usage
    trackDocumentationUsage();
}

/**
 * Track documentation usage patterns
 */
function trackDocumentationUsage() {
    // Track time spent on page
    const startTime = Date.now();
    
    window.addEventListener('beforeunload', function() {
        const timeSpent = Date.now() - startTime;
        const usage = {
            page: window.location.pathname,
            timeSpent: timeSpent,
            timestamp: new Date().toISOString()
        };
        
        const usageHistory = JSON.parse(localStorage.getItem('epqe-usage') || '[]');
        usageHistory.push(usage);
        if (usageHistory.length > 100) {
            usageHistory.shift();
        }
        localStorage.setItem('epqe-usage', JSON.stringify(usageHistory));
    });
    
    // Track scroll depth
    let maxScroll = 0;
    window.addEventListener('scroll', function() {
        const scrollPercent = Math.round((window.scrollY / (document.body.scrollHeight - window.innerHeight)) * 100);
        maxScroll = Math.max(maxScroll, scrollPercent);
    });
    
    // Track link clicks
    document.addEventListener('click', function(e) {
        if (e.target.tagName === 'A') {
            const link = {
                href: e.target.href,
                text: e.target.textContent,
                page: window.location.pathname,
                timestamp: new Date().toISOString()
            };
            
            const linkHistory = JSON.parse(localStorage.getItem('epqe-links') || '[]');
            linkHistory.push(link);
            if (linkHistory.length > 50) {
                linkHistory.shift();
            }
            localStorage.setItem('epqe-links', JSON.stringify(linkHistory));
        }
    });
}

// CSS for modal and widgets
const style = document.createElement('style');
style.textContent = `
.config-modal {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0,0,0,0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
}

.modal-content {
    background: white;
    border-radius: 8px;
    max-width: 600px;
    width: 90%;
    max-height: 80%;
    overflow-y: auto;
}

.modal-header {
    padding: 1rem;
    border-bottom: 1px solid #ddd;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.modal-close {
    background: none;
    border: none;
    font-size: 24px;
    cursor: pointer;
}

.modal-body {
    padding: 1rem;
}

.config-form {
    margin: 1rem 0;
}

.config-field {
    margin-bottom: 1rem;
}

.config-field label {
    display: block;
    margin-bottom: 0.5rem;
    font-weight: bold;
}

.config-field input,
.config-field select {
    width: 100%;
    padding: 0.5rem;
    border: 1px solid #ddd;
    border-radius: 4px;
}

.field-description {
    display: block;
    color: #666;
    font-size: 0.9em;
    margin-top: 0.25rem;
}

.btn {
    padding: 0.5rem 1rem;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    font-size: 14px;
}

.btn-primary {
    background-color: #2980B9;
    color: white;
}

.btn-success {
    background-color: #27AE60;
    color: white;
}

.btn-danger {
    background-color: #E74C3C;
    color: white;
}

.feedback-widget {
    position: fixed;
    right: 20px;
    bottom: 20px;
    z-index: 999;
}

.feedback-tab {
    background: #2980B9;
    color: white;
    padding: 10px 15px;
    border-radius: 4px 4px 0 0;
    cursor: pointer;
    font-size: 14px;
}

.feedback-content {
    background: white;
    border: 1px solid #ddd;
    border-radius: 4px 0 4px 4px;
    padding: 15px;
    width: 300px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.feedback-buttons {
    margin: 10px 0;
}

.feedback-buttons .btn {
    margin-right: 10px;
}

.version-switcher {
    padding: 10px;
    border-top: 1px solid #444;
    margin-top: 20px;
}

.version-switcher label {
    color: #ccc;
    font-size: 12px;
    display: block;
    margin-bottom: 5px;
}

.version-switcher select {
    width: 100%;
    padding: 5px;
    background: #444;
    color: #ccc;
    border: 1px solid #666;
    border-radius: 3px;
}
`;

document.head.appendChild(style);