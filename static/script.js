// Enhanced Synapse Agent Frontend - Modern Interactive UI
document.addEventListener('DOMContentLoaded', function () {
  // Element references
  const prioritySelect = document.getElementById('priority');
  const verboseCheckbox = document.getElementById('verbose');
  const demoCheckbox = document.getElementById('demo_mode');
  const runBtn = document.getElementById('runBtn');
  const output = document.getElementById('output');
  const resultsSection = document.getElementById('results-section');
  const executionStatus = document.getElementById('execution-status');
  const summaryContent = document.getElementById('summary-content');
  const reasoningTimeline = document.getElementById('reasoning-timeline');
  const themeToggle = document.getElementById('theme-toggle');
  
  // State management
  let selectedScenario = null;
  let currentTheme = localStorage.getItem('theme') || 'light';
  let executionData = null;
  
  // Initialize theme
  document.documentElement.setAttribute('data-theme', currentTheme);
  updateThemeIcon();
  
  // Theme toggle functionality
  themeToggle.addEventListener('click', () => {
    currentTheme = currentTheme === 'light' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', currentTheme);
    localStorage.setItem('theme', currentTheme);
    updateThemeIcon();
  });
  
  function updateThemeIcon() {
    const icon = themeToggle.querySelector('i');
    icon.className = currentTheme === 'light' ? 'fas fa-moon' : 'fas fa-sun';
  }
  
  // Scenario card selection
  const scenarioCards = document.querySelectorAll('.scenario-card');
  scenarioCards.forEach(card => {
    card.addEventListener('click', () => {
      // Remove selection from all cards
      scenarioCards.forEach(c => c.classList.remove('selected'));
      // Select clicked card
      card.classList.add('selected');
      selectedScenario = card.dataset.scenario;
      
      // Enable run button
      runBtn.disabled = false;
      
      // Add selection animation
      card.style.transform = 'scale(0.98)';
      setTimeout(() => {
        card.style.transform = '';
      }, 150);
    });
  });
  
  // Run scenario functionality
  runBtn.addEventListener('click', async () => {
    if (!selectedScenario) {
      showNotification('Please select a scenario first', 'warning');
      return;
    }
    
    const priority = prioritySelect.value || "";
    const verbose = verboseCheckbox.checked;
    const demo_mode = demoCheckbox.checked;
    
    // Update UI for execution start
    startExecution();
    
    try {
      const response = await fetch('/run', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          scenario: selectedScenario,
          priority,
          verbose,
          demo_mode
        })
      });
      
      const contentType = response.headers.get("content-type") || "";
      const text = await response.text();
      
      if (response.ok) {
        try {
          const data = JSON.parse(text);
          executionData = data;
          displayResults(data);
          completeExecution(true);
        } catch (err) {
          output.textContent = "Server returned non-JSON response:\n\n" + text;
          completeExecution(false, "Invalid response format");
        }
      } else {
        try {
          const errObj = JSON.parse(text);
          const errorMsg = errObj.error || JSON.stringify(errObj, null, 2);
          displayError(errorMsg, errObj.traceback);
          completeExecution(false, errorMsg);
        } catch (err) {
          displayError("Server error (non-JSON):\n\n" + text);
          completeExecution(false, "Server error");
        }
      }
    } catch (err) {
      const errorMsg = "Request failed: " + String(err);
      displayError(errorMsg);
      completeExecution(false, errorMsg);
    }
  });
  
  function startExecution() {
    // Show results section
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });
    
    // Update button state
    runBtn.classList.add('loading');
    runBtn.disabled = true;
    
    // Update status
    updateExecutionStatus('running', 'Processing');
    
    // Clear previous results
    summaryContent.innerHTML = '<div class="loading-placeholder">Generating summary...</div>';
    reasoningTimeline.innerHTML = '<p class="empty-state">Processing reasoning chain...</p>';
    output.textContent = 'Executing scenario. Please wait...\n';
  }
  
  function completeExecution(success, errorMsg = null) {
    // Update button state
    runBtn.classList.remove('loading');
    runBtn.disabled = false;
    
    // Update status
    if (success) {
      updateExecutionStatus('success', 'Completed Successfully');
    } else {
      updateExecutionStatus('error', errorMsg || 'Execution Failed');
    }
  }
  
  function updateExecutionStatus(type, message) {
    const statusBadge = executionStatus.querySelector('.status-badge');
    statusBadge.className = `status-badge status-${type}`;
    
    let icon = '';
    switch (type) {
      case 'running':
        icon = '<i class="fas fa-spinner fa-spin"></i>';
        break;
      case 'success':
        icon = '<i class="fas fa-check"></i>';
        break;
      case 'error':
        icon = '<i class="fas fa-exclamation-triangle"></i>';
        break;
    }
    
    statusBadge.innerHTML = `${icon}<span>${message}</span>`;
  }
  
  function displayResults(data) {
    // Update raw output
    output.textContent = data.clean_output + "\n\nExecution Summary:\n";
    output.textContent += `- Scenario: ${data.scenario}\n- Iterations: ${data.iterations}\n- Duration: ${data.execution_duration}\n- Start: ${data.start_time}\n- Completion: ${data.completion_time}\n`;
    
    // Generate summary
    generateSummary(data);
    
    // Generate reasoning timeline
    generateReasoningTimeline(data.reasoning_chain || [], data);
  }
  
  function generateSummary(data) {
    const resolutionSummary = data.resolution_summary || {};
    
    const summaryHTML = `
      <div class="summary-card">
        <h4><i class="fas fa-chart-pie"></i> Execution Overview</h4>
        <div class="metrics-grid">
          <div class="metric">
            <span class="metric-value">${data.scenario || 'N/A'}</span>
            <span class="metric-label">Scenario</span>
          </div>
          <div class="metric">
            <span class="metric-value">${resolutionSummary.total_actions || data.iterations || 0}</span>
            <span class="metric-label">Total Actions</span>
          </div>
          <div class="metric">
            <span class="metric-value">${data.execution_duration || 'N/A'}</span>
            <span class="metric-label">Duration</span>
          </div>
          <div class="metric">
            <span class="metric-value">${resolutionSummary.final_status || 'Completed'}</span>
            <span class="metric-label">Status</span>
          </div>
        </div>
        ${generateOutcomesSection(resolutionSummary)}
      </div>
      
      <div class="summary-card">
        <h4><i class="fas fa-clock"></i> Timeline</h4>
        <div class="metrics-grid">
          <div class="metric">
            <span class="metric-value">${data.start_time || 'N/A'}</span>
            <span class="metric-label">Start Time</span>
          </div>
          <div class="metric">
            <span class="metric-value">${data.completion_time || 'N/A'}</span>
            <span class="metric-label">Completion</span>
          </div>
        </div>
      </div>
    `;
    
    summaryContent.innerHTML = summaryHTML;
  }
  
  function generateOutcomesSection(resolutionSummary) {
    if (!resolutionSummary.key_outcomes || resolutionSummary.key_outcomes.length === 0) {
      return '';
    }
    
    const outcomes = resolutionSummary.key_outcomes
      .map(outcome => `<li class="outcome-${outcome.type}">${escapeHtml(outcome.action)}</li>`)
      .join('');
    
    return `
      <div class="outcomes-section">
        <h5><i class="fas fa-list-check"></i> Key Outcomes</h5>
        <ul class="outcomes-list">${outcomes}</ul>
      </div>
    `;
  }
  
  function generateReasoningTimeline(reasoningChain, executionData) {
    if (!reasoningChain || reasoningChain.length === 0) {
      reasoningTimeline.innerHTML = '<p class="empty-state">No reasoning chain available.</p>';
      return;
    }
    
    let timelineHTML = '';
    
    for (let i = 0; i < reasoningChain.length; i++) {
      const step = reasoningChain[i];
      const type = step.type;
      const data = step.data;
      
      if (type === 'HEADER') continue;
      
      timelineHTML += createTimelineItem(type, data, i + 1);
    }
    
    reasoningTimeline.innerHTML = timelineHTML;
  }
  
  function createTimelineItem(type, data, index) {
    let iconClass = '';
    let typeLabel = '';
    let content = '';
    
    switch (type) {
      case 'THOUGHT':
        iconClass = 'thought';
        typeLabel = '💭 Thought Process';
        content = `<div class="timeline-text">${escapeHtml(data)}</div>`;
        break;
      case 'ACTION':
        iconClass = 'action';
        typeLabel = '⚡ Action Taken';
        const action = data.action || 'Unknown Action';
        const input = data.input || {};
        content = `
          <div class="timeline-text"><strong>${escapeHtml(action)}</strong></div>
          ${Object.keys(input).length > 0 ? 
            `<div class="timeline-data">${escapeHtml(JSON.stringify(input, null, 2))}</div>` : 
            ''
          }
        `;
        break;
      case 'OBSERVATION':
        iconClass = 'observation';
        typeLabel = '👀 Observation';
        if (typeof data === 'object' && data !== null) {
          const cleanData = {};
          Object.keys(data).forEach(key => {
            if (!key.startsWith('_') && data[key] !== null && data[key] !== undefined) {
              cleanData[key] = data[key];
            }
          });
          content = `<div class="timeline-data">${escapeHtml(JSON.stringify(cleanData, null, 2))}</div>`;
        } else {
          content = `<div class="timeline-data">${escapeHtml(JSON.stringify(data, null, 2))}</div>`;
        }
        break;
      case 'FINAL_ANSWER':
        iconClass = 'final';
        typeLabel = '🎯 Final Resolution';
        content = `<div class="timeline-text">${escapeHtml(data)}</div>`;
        break;
      default:
        iconClass = 'observation';
        typeLabel = '📋 ' + type.replace('_', ' ');
        content = `<div class="timeline-text">${escapeHtml(String(data))}</div>`;
    }
    
    return `
      <div class="timeline-item">
        <div class="timeline-icon ${iconClass}">
          <span>${index}</span>
        </div>
        <div class="timeline-content">
          <div class="timeline-type">${typeLabel}</div>
          ${content}
        </div>
      </div>
    `;
  }
  
  function displayError(errorMsg, traceback = null) {
    output.textContent = "Error: " + errorMsg;
    if (traceback) {
      output.textContent += "\n\nTraceback:\n" + traceback;
    }
    
    summaryContent.innerHTML = `
      <div class="summary-card" style="border-color: var(--error); background: rgba(239, 68, 68, 0.05);">
        <h4><i class="fas fa-exclamation-triangle"></i> Execution Error</h4>
        <p style="color: var(--error); margin: 0;">${escapeHtml(errorMsg)}</p>
      </div>
    `;
    
    reasoningTimeline.innerHTML = '<p class="empty-state">No reasoning data due to error.</p>';
  }
  
  function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
      <i class="fas fa-${type === 'warning' ? 'exclamation-triangle' : 'info-circle'}"></i>
      <span>${message}</span>
    `;
    
    // Style the notification
    Object.assign(notification.style, {
      position: 'fixed',
      top: '2rem',
      right: '2rem',
      background: type === 'warning' ? 'var(--warning)' : 'var(--info)',
      color: 'white',
      padding: '1rem 1.5rem',
      borderRadius: 'var(--radius-md)',
      boxShadow: 'var(--shadow-lg)',
      zIndex: '1001',
      display: 'flex',
      alignItems: 'center',
      gap: '0.5rem',
      transform: 'translateX(100%)',
      transition: 'transform 0.3s ease'
    });
    
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => {
      notification.style.transform = 'translateX(0)';
    }, 100);
    
    // Remove after 3 seconds
    setTimeout(() => {
      notification.style.transform = 'translateX(100%)';
      setTimeout(() => {
        document.body.removeChild(notification);
      }, 300);
    }, 3000);
  }
  
  // Utility function to escape HTML
  function escapeHtml(text) {
    const map = {
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#039;'
    };
    return String(text).replace(/[&<>"']/g, function(m) { return map[m]; });
  }
});

// Tab switching function (global scope for onclick handlers)
function openTab(evt, tabName) {
  // Hide all tab content
  const tabContent = document.getElementsByClassName('tab-content');
  for (let i = 0; i < tabContent.length; i++) {
    tabContent[i].classList.remove('active');
  }
  
  // Remove active class from all tab buttons
  const tabButtons = document.getElementsByClassName('tab-button');
  for (let i = 0; i < tabButtons.length; i++) {
    tabButtons[i].classList.remove('active');
  }
  
  // Show the selected tab and mark button as active
  document.getElementById(tabName).classList.add('active');
  evt.currentTarget.classList.add('active');
}

// Add smooth scrolling for internal links
document.addEventListener('click', function(e) {
  if (e.target.tagName === 'A' && e.target.getAttribute('href').startsWith('#')) {
    e.preventDefault();
    const target = document.querySelector(e.target.getAttribute('href'));
    if (target) {
      target.scrollIntoView({ behavior: 'smooth' });
    }
  }
});

// Add keyboard navigation
document.addEventListener('keydown', function(e) {
  // Escape key to close results
  if (e.key === 'Escape') {
    const resultsSection = document.getElementById('results-section');
    if (resultsSection.style.display !== 'none') {
      resultsSection.style.display = 'none';
    }
  }
  
  // Space or Enter to run scenario if button is focused
  if ((e.key === ' ' || e.key === 'Enter') && document.activeElement.id === 'runBtn') {
    e.preventDefault();
    document.getElementById('runBtn').click();
  }
});