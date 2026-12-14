/* ==========================================================================
   MOZNO WEALTH AI CONTROL ROOM — FRONTEND CONTROLLER (JAVASCRIPT)
   Handles state polling, dynamic timeline updates, interactive controls,
   token usage metrics, visual previews, and live logs piping.
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    
    // Core state tracking
    let isPolling = false;
    let pollInterval = null;
    let lastLogCount = 0;
    
    // Carousel Slide State
    let carouselSlides = [];
    let currentSlideIdx = 0;
    let activeTopicSelection = null;
    let currentOutputDir = null;

    // DOM Elements
    const elements = {
        // Actions & Badges
        btnTrigger: document.getElementById('btn-trigger'),
        btnCancel: document.getElementById('btn-cancel'),
        statusBadge: document.getElementById('engine-status-badge'),
        statusText: document.getElementById('status-text'),
        
        // Quota Meters
        apifySpent: document.getElementById('apify-spent'),
        apifyProgress: document.getElementById('apify-progress'),
        apifyBadge: document.getElementById('apify-badge'),
        tavilyQueries: document.getElementById('tavily-queries'),
        tavilyProgress: document.getElementById('tavily-progress'),
        tavilyBadge: document.getElementById('tavily-badge'),
        
        // Gemini Metrics
        geminiCached: document.getElementById('gemini-cached'),
        geminiCost: document.getElementById('gemini-cost'),
        geminiSaved: document.getElementById('gemini-saved'),
        geminiCachingRatio: document.getElementById('gemini-caching-ratio'),
        
        // Interactive boxes
        topicBox: document.getElementById('interactive-topic-container'),
        trendsList: document.getElementById('trends-list'),
        customTopicInput: document.getElementById('custom-topic-input'),
        btnSubmitTopic: document.getElementById('btn-submit-topic'),
        
        feedbackBox: document.getElementById('interactive-feedback-container'),
        feedbackInput: document.getElementById('feedback-input'),
        btnSubmitFeedback: document.getElementById('btn-submit-feedback'),
        btnApproveDirect: document.getElementById('btn-approve-direct'),
        
        // Console & Terminal
        terminalBody: document.getElementById('terminal-body'),
        btnClearLogs: document.getElementById('btn-clear-logs'),
        
        // Previews & Explorer
        outputPlaceholder: document.getElementById('output-placeholder'),
        outputExplorer: document.getElementById('output-explorer'),
        linkedinCopy: document.getElementById('linkedin-copy'),
        blogCopy: document.getElementById('blog-copy'),
        scriptCopy: document.getElementById('script-copy'),
        
        // Compliance
        complianceVideo: document.getElementById('compliance-video-report'),
        complianceLinkedin: document.getElementById('compliance-linkedin-report'),
        complianceBlog: document.getElementById('compliance-blog-report'),
        
        // Asset Previews
        blogCoverImg: document.getElementById('blog-cover-img'),
        shortVideoPlayer: document.getElementById('short-video-player'),
        carouselSlideImg: document.getElementById('carousel-slide-img'),
        carouselSlideCounter: document.getElementById('carousel-slide-counter'),
        btnCarouselPrev: document.getElementById('btn-carousel-prev'),
        btnCarouselNext: document.getElementById('btn-carousel-next')
    };

    // Tab buttons
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabPanes = document.querySelectorAll('.tab-pane');

    // ==========================================================================
    // INITIALIZATION & TAB SWITCHING
    // ==========================================================================

    // Sync token usages on boot
    fetchUsageStats();
    
    // Poll on load to recover status in case page refreshed
    pollStatus();
    startPolling();

    // Tab switcher binding
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const targetTab = button.getAttribute('data-tab');
            
            // Remove active states
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabPanes.forEach(pane => pane.classList.remove('active'));
            
            // Add active state to selected
            button.classList.add('active');
            document.getElementById(`tab-${targetTab}`).classList.add('active');
        });
    });

    // Clear logs buffer click
    elements.btnClearLogs.addEventListener('click', () => {
        elements.terminalBody.innerHTML = '<div class="terminal-line system-line">[CONSOLE CLEARED]</div>';
    });

    // ==========================================================================
    // INTERACTIVE CALL ACTIONS (TRIGGER, CANCEL, INPUT SUBMIT)
    // ==========================================================================

    // Initiate engine trigger
    elements.btnTrigger.addEventListener('click', async () => {
        try {
            elements.btnTrigger.disabled = true;
            appendConsoleLog('system', '[SYSTEM] Sending initiate engine signal to backend...');
            
            const res = await fetch('/api/start', { method: 'POST' });
            const data = await res.json();
            
            if (data.status === 'success') {
                appendConsoleLog('success', '🚀 [SYSTEM] Mozno Wealth flagship AI engine started successfully!');
                elements.outputExplorer.style.display = 'none';
                elements.outputPlaceholder.style.display = 'flex';
                resetTimelineStepsUI();
                startPolling();
            } else {
                appendConsoleLog('error', `❌ [SYSTEM] Failed to start engine: ${data.message}`);
                elements.btnTrigger.disabled = false;
            }
        } catch (e) {
            appendConsoleLog('error', `❌ [SYSTEM] Connection error: ${e.message}`);
            elements.btnTrigger.disabled = false;
        }
    });

    // Cancel active engine run
    elements.btnCancel.addEventListener('click', async () => {
        if (!confirm('Are you sure you want to stop the active content creation run?')) return;
        
        try {
            appendConsoleLog('system', '[SYSTEM] Cancelling active run...');
            const res = await fetch('/api/cancel', { method: 'POST' });
            const data = await res.json();
            
            if (data.status === 'success') {
                appendConsoleLog('info', '⏹️ [SYSTEM] Engine run cancelled successfully by user.');
                pollStatus();
            }
        } catch (e) {
            appendConsoleLog('error', `❌ [SYSTEM] Cancel error: ${e.message}`);
        }
    });

    // Select topic step submit
    elements.btnSubmitTopic.addEventListener('click', () => {
        let topicValue = '';
        if (activeTopicSelection !== null) {
            topicValue = activeTopicSelection;
        } else {
            topicValue = elements.customTopicInput.value.trim();
        }
        
        if (!topicValue) {
            alert('Please select a recommended trend or enter a custom financial topic first!');
            return;
        }
        
        submitSelectedTopic(topicValue);
    });

    // Submit selected topic to backend
    async function submitSelectedTopic(topicText) {
        try {
            appendConsoleLog('system', `[SYSTEM] Submitting selected topic: "${topicText}"`);
            elements.btnSubmitTopic.disabled = true;
            
            const res = await fetch('/api/select_topic', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ topic: topicText })
            });
            const data = await res.json();
            
            if (data.status === 'success') {
                appendConsoleLog('success', `✅ [SYSTEM] Selected topic approved: "${data.selected_topic}"`);
                elements.topicBox.style.display = 'none';
                activeTopicSelection = null;
                elements.customTopicInput.value = '';
            } else {
                appendConsoleLog('error', `❌ [SYSTEM] Selection failed: ${data.message}`);
                elements.btnSubmitTopic.disabled = false;
            }
        } catch (e) {
            appendConsoleLog('error', `❌ [SYSTEM] Selection connection error: ${e.message}`);
            elements.btnSubmitTopic.disabled = false;
        }
    }

    // Submit memory feedback loop
    elements.btnSubmitFeedback.addEventListener('click', () => {
        const text = elements.feedbackInput.value.trim();
        if (!text) {
            alert('Please enter a learned rule or correction text before submitting feedback! Or press Approve directly.');
            return;
        }
        submitFeedback(text);
    });

    // Direct memory approval without rule edits
    elements.btnApproveDirect.addEventListener('click', () => {
        submitFeedback('');
    });

    // Submit feedback text payload to backend
    async function submitFeedback(feedbackText) {
        try {
            appendConsoleLog('system', feedbackText ? `[SYSTEM] Sending memory learning loop feedback: "${feedbackText}"` : '[SYSTEM] Sending direct approval code...');
            elements.btnSubmitFeedback.disabled = true;
            elements.btnApproveDirect.disabled = true;
            
            const res = await fetch('/api/submit_feedback', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ feedback: feedbackText })
            });
            const data = await res.json();
            
            if (data.status === 'success') {
                appendConsoleLog('success', '✅ [SYSTEM] Learning feedback loop processed successfully!');
                elements.feedbackBox.style.display = 'none';
                elements.feedbackInput.value = '';
            } else {
                appendConsoleLog('error', `❌ [SYSTEM] Feedback submission failed: ${data.message}`);
                elements.btnSubmitFeedback.disabled = false;
                elements.btnApproveDirect.disabled = false;
            }
        } catch (e) {
            appendConsoleLog('error', `❌ [SYSTEM] Feedback connection error: ${e.message}`);
            elements.btnSubmitFeedback.disabled = false;
            elements.btnApproveDirect.disabled = false;
        }
    }

    // ==========================================================================
    // POLLING ENGINE STATE & TIMELINE RENDERING
    // ==========================================================================

    function startPolling() {
        if (isPolling) return;
        isPolling = true;
        pollInterval = setInterval(pollStatus, 800);
    }

    function stopPolling() {
        if (!isPolling) return;
        isPolling = false;
        clearInterval(pollInterval);
    }

    // Main status polling loop
    async function pollStatus() {
        try {
            const res = await fetch('/api/status');
            const state = await res.json();
            
            // 1. Sync button actions and state badges
            updateHeaderStatusUI(state.status, state.awaiting_topic, state.awaiting_feedback);
            
            // 2. Render vertical steps metrics timeline
            renderStepTimelineUI(state.steps, state.current_step);
            
            // 3. Pipe real-time stdout logs to retro console
            pipeConsoleLogs(state.logs);
            
            // 4. Handle step-2 interactive scouter recommendations list
            handleTopicPromptUI(state.awaiting_topic, state.trends);
            
            // 5. Handle step-7 memory learning prompt
            handleFeedbackPromptUI(state.awaiting_feedback);
            
            // 6. Inspect completed output content showcase explorer
            handleContentExplorerUI(state.status, state.current_step, state.generated_content, state.compliance_reports, state.generated_assets, state.output_dir_name);
            
            // 7. Sync API spent quotas dashboards
            fetchUsageStats();
            
            // Stop polling if execution finishes or crashes
            if (state.status !== 'running' && state.status !== 'waiting') {
                stopPolling();
                elements.btnTrigger.disabled = false;
            }
        } catch (e) {
            console.error('Error polling status:', e);
        }
    }

    // Reset pipeline UI metrics
    function resetTimelineStepsUI() {
        const stepIds = ['audit', 'trends', 'topic_selection', 'research', 'generation', 'compliance', 'assets', 'feedback_loop'];
        stepIds.forEach(id => {
            const block = document.getElementById(`step-${id}`);
            block.className = 'timeline-item';
            const badge = block.querySelector('.step-badge');
            badge.className = 'step-badge pending';
            badge.innerText = 'Pending';
        });
        lastLogCount = 0;
    }

    // Update Header button visibility and status text
    function updateHeaderStatusUI(status, awaitingTopic, awaitingFeedback) {
        elements.statusBadge.className = 'status-badge';
        elements.statusText.innerText = status;
        
        if (status === 'running') {
            elements.statusBadge.classList.add('running');
            elements.statusText.innerText = 'ENGINE RUNNING';
            elements.btnTrigger.style.display = 'none';
            elements.btnCancel.style.display = 'flex';
        } else if (status === 'waiting') {
            elements.statusBadge.classList.add('waiting');
            elements.statusText.innerText = awaitingTopic ? 'AWAITING TOPIC' : 'AWAITING MEMORY APPROVAL';
            elements.btnTrigger.style.display = 'none';
            elements.btnCancel.style.display = 'flex';
        } else if (status === 'finished') {
            elements.statusBadge.classList.add('finished');
            elements.statusText.innerText = 'COMPLETED';
            elements.btnTrigger.style.display = 'flex';
            elements.btnTrigger.disabled = false;
            elements.btnCancel.style.display = 'none';
        } else {
            elements.statusBadge.classList.add('idle');
            elements.statusText.innerText = 'SYSTEM IDLE';
            elements.btnTrigger.style.display = 'flex';
            elements.btnCancel.style.display = 'none';
        }
    }

    // Render timeline badges and glowing markers
    function renderStepTimelineUI(steps, currentStep) {
        for (const [stepKey, stepVal] of Object.entries(steps)) {
            const block = document.getElementById(`step-${stepKey}`);
            if (!block) continue;
            
            // Clear prior states
            block.classList.remove('active', 'completed');
            
            const badge = block.querySelector('.step-badge');
            badge.className = 'step-badge';
            
            if (stepVal.status === 'running') {
                block.classList.add('active');
                badge.classList.add('running');
                badge.innerText = 'Running';
            } else if (stepVal.status === 'completed') {
                block.classList.add('completed');
                badge.classList.add('completed');
                badge.innerText = 'Done';
            } else if (stepVal.status === 'failed') {
                badge.classList.add('failed');
                badge.innerText = 'Failed';
            } else {
                badge.classList.add('pending');
                badge.innerText = 'Pending';
            }
        }
    }

    // Pipe stdout logs into Fira Code terminal
    function pipeConsoleLogs(logs) {
        if (!logs || logs.length === 0) return;
        
        // Only append new lines
        if (logs.length > lastLogCount) {
            const newLogs = logs.slice(lastLogCount);
            newLogs.forEach(log => {
                const line = document.createElement('div');
                line.className = 'terminal-line';
                
                // Color formatting checks
                const msg = log.message.trim();
                if (msg.startsWith('[SYSTEM]')) {
                    line.classList.add('system-line');
                } else if (msg.includes('SUCCESS') || msg.includes('Success!') || msg.startsWith('✅')) {
                    line.classList.add('success-line');
                } else if (msg.startsWith('⚠️') || msg.includes('Warning:')) {
                    line.classList.add('info-line');
                } else if (msg.startsWith('❌') || msg.includes('Error:') || msg.includes('failed')) {
                    line.classList.add('error-line');
                }
                
                line.innerHTML = `<span style="color: var(--color-text-muted)">[${log.timestamp}]</span> ${log.message}`;
                elements.terminalBody.appendChild(line);
            });
            
            // Auto scroll console to base
            elements.terminalBody.scrollTop = elements.terminalBody.scrollHeight;
            lastLogCount = logs.length;
        }
    }

    // Handle display of topic selection recommendations
    function handleTopicPromptUI(awaitingTopic, trends) {
        if (awaitingTopic && trends && trends.length > 0) {
            elements.topicBox.style.display = 'flex';
            elements.btnSubmitTopic.disabled = false;
            
            // Populate scouter recommendations if not already drawn
            if (elements.trendsList.children.length === 0) {
                elements.trendsList.innerHTML = '';
                trends.forEach((t, i) => {
                    const li = document.createElement('li');
                    li.className = 'trend-item';
                    li.innerHTML = `<span class="trend-number">${i+1}</span> <span>[${t.creator || 'Unknown'}] <strong>${t.title}</strong></span>`;
                    
                    li.addEventListener('click', () => {
                        // Toggle selected state
                        document.querySelectorAll('.trend-item').forEach(item => item.classList.remove('selected'));
                        li.classList.add('selected');
                        activeTopicSelection = String(i + 1);
                    });
                    
                    elements.trendsList.appendChild(li);
                });
            }
        } else {
            elements.topicBox.style.display = 'none';
            elements.trendsList.innerHTML = '';
        }
    }

    // Display memory feedback form
    function handleFeedbackPromptUI(awaitingFeedback) {
        if (awaitingFeedback) {
            elements.feedbackBox.style.display = 'flex';
            elements.btnSubmitFeedback.disabled = false;
            elements.btnApproveDirect.disabled = false;
        } else {
            elements.feedbackBox.style.display = 'none';
        }
    }

    // Renders the final generated assets and copy explorer
    function handleContentExplorerUI(status, currentStep, content, compliance, assets, outputDirName) {
        // We show the explorer if generated copy content exists
        if (content && (content.video_script || content.linkedin_post || content.blog_post)) {
            elements.outputPlaceholder.style.display = 'none';
            elements.outputExplorer.style.display = 'flex';
            currentOutputDir = outputDirName;
            
            // 1. Load copy packages
            elements.linkedinCopy.innerText = content.linkedin_post || 'No LinkedIn Post generated.';
            elements.blogCopy.innerText = content.blog_post || 'No Blog Post generated.';
            elements.scriptCopy.innerText = content.video_script || 'No Hinglish Script generated.';
            
            // 2. Load compliance summaries
            if (compliance) {
                elements.complianceVideo.innerText = compliance.video_script || 'No video audit report.';
                elements.complianceLinkedin.innerText = compliance.linkedin_post || 'No LinkedIn audit report.';
                elements.complianceBlog.innerText = compliance.blog_post || 'No blog audit report.';
            }
            
            // 3. Load cover art PNG
            if (assets && assets.blog_cover) {
                elements.blogCoverImg.src = `/outputs/${currentOutputDir}/blog_cover.png`;
                elements.blogCoverImg.style.display = 'block';
            }
            
            // 4. Load MP4 Short Video
            if (assets && assets.video) {
                elements.shortVideoPlayer.src = `/outputs/${currentOutputDir}/video.mp4`;
                elements.shortVideoPlayer.style.display = 'block';
            }
            
            // 5. Load LinkedIn slide deck carousel
            if (assets && assets.carousel && assets.carousel.length > 0) {
                carouselSlides = assets.carousel;
                renderCarouselSlideUI();
            }
        } else {
            elements.outputExplorer.style.display = 'none';
            elements.outputPlaceholder.style.display = 'flex';
        }
    }

    // Carousel Image Slider Showcase Logic
    function renderCarouselSlideUI() {
        if (carouselSlides.length === 0) return;
        
        const file = carouselSlides[currentSlideIdx];
        elements.carouselSlideImg.src = `/outputs/${currentOutputDir}/carousel/${file}`;
        elements.carouselSlideCounter.innerText = `Slide ${currentSlideIdx + 1} / ${carouselSlides.length}`;
    }

    elements.btnCarouselPrev.addEventListener('click', () => {
        if (carouselSlides.length === 0) return;
        currentSlideIdx = (currentSlideIdx - 1 + carouselSlides.length) % carouselSlides.length;
        renderCarouselSlideUI();
    });

    elements.btnCarouselNext.addEventListener('click', () => {
        if (carouselSlides.length === 0) return;
        currentSlideIdx = (currentSlideIdx + 1) % carouselSlides.length;
        renderCarouselSlideUI();
    });

    // ==========================================================================
    // SYNC TOKEN USAGE & DASHBOARDS
    // ==========================================================================

    async function fetchUsageStats() {
        try {
            const res = await fetch('/api/usage');
            const data = await res.json();
            
            // 1. Sync Apify spent progress
            const apifySpent = parseFloat(data.apify_spent || 0.0);
            elements.apifySpent.innerText = `$${apifySpent.toFixed(2)}`;
            const apifyPct = Math.min((apifySpent / 5.0) * 100, 100);
            elements.apifyProgress.style.width = `${apifyPct}%`;
            
            if (apifySpent > 4.5) {
                elements.apifyBadge.className = 'badge badge-danger';
                elements.apifyBadge.innerText = 'FROZEN';
            } else {
                elements.apifyBadge.className = 'badge badge-success';
                elements.apifyBadge.innerText = 'ACTIVE';
            }
            
            // 2. Sync Tavily queries progress
            const queries = parseInt(data.tavily_queries || 0);
            elements.tavilyQueries.innerText = queries.toString();
            const tavilyPct = Math.min((queries / 1000) * 100, 100);
            elements.tavilyProgress.style.width = `${tavilyPct}%`;
            
            if (queries > 900) {
                elements.tavilyBadge.className = 'badge badge-danger';
                elements.tavilyBadge.innerText = 'FROZEN';
            } else {
                elements.tavilyBadge.className = 'badge badge-success';
                elements.tavilyBadge.innerText = 'ACTIVE';
            }
            
            // 3. Sync Gemini ledger stats cards
            const cached = parseInt(data.gemini_cached_tokens || 0);
            const prompt = parseInt(data.gemini_prompt_tokens || 0);
            const cost = parseFloat(data.gemini_cost_usd || 0.0);
            const saved = parseFloat(data.gemini_saved_usd || 0.0);
            
            elements.geminiCached.innerText = cached.toLocaleString();
            elements.geminiCost.innerText = `$${cost.toFixed(4)} USD`;
            elements.geminiSaved.innerText = `$${saved.toFixed(4)} USD`;
            
            // Efficiency progress caching ratio (Cached vs total prompt tokens)
            const totalPrompt = prompt + cached;
            const ratioPct = totalPrompt > 0 ? (cached / totalPrompt) * 100 : 0;
            elements.geminiCachingRatio.style.width = `${ratioPct}%`;
            
        } catch (e) {
            console.error('Error fetching usage stats:', e);
        }
    }

    // Quick helper to format logs directly
    function appendConsoleLog(type, text) {
        const line = document.createElement('div');
        line.className = 'terminal-line';
        if (type === 'system') line.classList.add('system-line');
        if (type === 'success') line.classList.add('success-line');
        if (type === 'error') line.classList.add('error-line');
        if (type === 'info') line.classList.add('info-line');
        
        const timestamp = new Date().toLocaleTimeString();
        line.innerHTML = `<span style="color: var(--color-text-muted)">[${timestamp}]</span> ${text}`;
        elements.terminalBody.appendChild(line);
        elements.terminalBody.scrollTop = elements.terminalBody.scrollHeight;
    }

    // Switch Sourcing Sub Tabs (Competitor Trends vs Own Performance)
    window.switchSourcingSubTab = function(subId) {
        const btnComp = document.getElementById('btn-sourcing-competitors');
        const btnOwn = document.getElementById('btn-sourcing-own');
        const viewComp = document.getElementById('sourcing-competitors-view');
        const viewOwn = document.getElementById('sourcing-own-view');

        if (btnComp) btnComp.classList.toggle('active', subId === 'competitors');
        if (btnOwn) btnOwn.classList.toggle('active', subId === 'own');
        
        if (viewComp) viewComp.style.display = (subId === 'competitors') ? 'grid' : 'none';
        if (viewOwn) viewOwn.style.display = (subId === 'own') ? 'block' : 'none';
    };

    // Render Sourcing Matrix & Grok cards in HTML
    window.renderUnifiedScoutData = function(data) {
        if (!data) return;
        
        // 1. Render Creator status roster
        const rosterContainer = document.getElementById('creators-roster-container');
        const creators = data.creators_status || [];
        if (rosterContainer) {
            if (creators.length === 0) {
                rosterContainer.innerHTML = `<p style="padding:15px; color:var(--text-secondary);">No creators scanned.</p>`;
            } else {
                let rosterHtml = `
                    <table class="premium-table" style="font-size:12px;">
                        <thead>
                            <tr>
                                <th>Creator Channel</th>
                                <th>Subscribers</th>
                                <th>Marginal Growth</th>
                                <th>Last Scan</th>
                            </tr>
                        </thead>
                        <tbody>
                `;
                creators.forEach(c => {
                    const scanTime = c.last_scraped && c.last_scraped !== 'Never' ? new Date(c.last_scraped).toLocaleTimeString() : 'Never';
                    rosterHtml += `
                        <tr>
                            <td style="font-weight:bold; color:white;">${c.name}</td>
                            <td>${c.subscribers != null ? c.subscribers.toLocaleString() : 'Pending Scrape'}</td>
                            <td style="color:var(--gold-accent);">${c.marginal_growth != null ? '+' + c.marginal_growth.toLocaleString() : 'Pending Scrape'}</td>
                            <td style="color:var(--text-secondary); font-size:11px;">${scanTime}</td>
                        </tr>
                    `;
                });
                rosterHtml += `</tbody></table>`;
                rosterContainer.innerHTML = rosterHtml;
            }
        }
        
        // 2. Render Creator-Sourced Trends (Micro-Topics)
        const creatorContainer = document.getElementById('creator-trends-container');
        const creatorTrends = data.creator_trends || [];
        if (creatorContainer) {
            if (creatorTrends.length === 0) {
                creatorContainer.innerHTML = `<p style="padding:15px; color:var(--text-secondary);">No creator videos clustered for the past 48 hours.</p>`;
            } else {
                creatorContainer.innerHTML = '';
                creatorTrends.forEach((t, idx) => {
                    const cardDiv = document.createElement('div');
                    cardDiv.className = 'expander-wrapper';
                    cardDiv.style.marginBottom = '15px';
                    cardDiv.style.background = 'rgba(255,255,255,0.02)';
                    cardDiv.style.borderRadius = '8px';
                    cardDiv.style.border = '1px solid rgba(197,160,89,0.1)';
                    cardDiv.style.padding = '15px';
                    
                    let videosHtml = `
                        <table class="premium-table" style="font-size:11px; margin-top:10px;">
                            <thead>
                                <tr>
                                    <th>Creator</th>
                                    <th>Title & Description</th>
                                    <th>Views</th>
                                    <th>Link</th>
                                </tr>
                            </thead>
                            <tbody>
                    `;
                    t.videos.forEach(v => {
                        const videoLink = v.url ? `<a href="${v.url}" target="_blank" style="color:var(--gold-accent); text-decoration:underline;">Watch ↗</a>` : 'N/A';
                        videosHtml += `
                            <tr>
                                <td style="font-weight:bold; color:var(--gold-accent); min-width: 100px;">${v.creator_name}</td>
                                <td style="color:white; max-width: 250px;">
                                    <strong>${v.title}</strong>
                                    <div style="color:var(--text-secondary); font-size:10px; margin-top:4px; max-height: 40px; overflow: hidden; text-overflow: ellipsis; white-space: normal; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;">
                                        ${v.description || 'No description available.'}
                                    </div>
                                </td>
                                <td>${v.views != null ? v.views.toLocaleString() : '0'}</td>
                                <td>${videoLink}</td>
                            </tr>
                        `;
                    });
                    videosHtml += `</tbody></table>`;
                    
                    cardDiv.innerHTML = `
                        <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(255,255,255,0.05); padding-bottom:8px; margin-bottom:8px;">
                            <h4 style="font-size:14px; font-weight:bold; color:white; margin:0;">#${idx+1} ${t.topic_title}</h4>
                            <span style="font-size:11px; background:rgba(197, 160, 89, 0.15); color:var(--gold-accent); padding:3px 8px; border-radius:12px; font-weight:600;">Rank score: ${t.total_ranking}</span>
                        </div>
                        <p style="font-size:12px; color:var(--text-secondary); line-height:1.4; margin:0 0 10px 0;"><strong>Rationale:</strong> ${t.description}</p>
                        
                        <div style="background: rgba(0, 187, 127, 0.05); border-left: 3px solid var(--gold-accent); padding: 10px 12px; margin-bottom: 12px; border-radius: 4px; font-size: 12px; line-height: 1.4;">
                            <strong style="color: var(--gold-accent); display: block; margin-bottom: 4px;">What Creators Are Conveying:</strong>
                            ${t.creators_conveyed || 'No viewpoints summarized.'}
                        </div>
                        
                        <div style="display:grid; grid-template-columns: repeat(3, 1fr); gap:10px; font-size:11px; text-align:center; margin-bottom:10px;">
                            <div style="background:rgba(0,0,0,0.2); padding:6px; border-radius:4px;">
                                <div style="color:var(--text-secondary); font-size:9px; text-transform:uppercase;">View Marginal</div>
                                <strong style="color:white;">${t.sum_view_marginal != null ? Math.round(t.sum_view_marginal).toLocaleString() : '0'}</strong>
                            </div>
                            <div style="background:rgba(0,0,0,0.2); padding:6px; border-radius:4px;">
                                <div style="color:var(--text-secondary); font-size:9px; text-transform:uppercase;">Like Marginal</div>
                                <strong style="color:white;">${t.sum_like_marginal != null ? Math.round(t.sum_like_marginal).toLocaleString() : '0'}</strong>
                            </div>
                            <div style="background:rgba(0,0,0,0.2); padding:6px; border-radius:4px;">
                                <div style="color:var(--text-secondary); font-size:9px; text-transform:uppercase;">Sub Growth</div>
                                <strong style="color:white;">+${t.sum_follower_growth != null ? Math.round(t.sum_follower_growth).toLocaleString() : '0'}</strong>
                            </div>
                        </div>
                        
                        <div style="margin-top:10px;">
                            <span style="font-size:11px; font-weight:bold; color:var(--gold-accent);">Clustered Source Content:</span>
                            ${videosHtml}
                        </div>
                        
                        <button class="btn btn-secondary" style="width:100%; margin-top:12px; font-size:12px;" onclick="window.selectAndLaunchTopic ? window.selectAndLaunchTopic('${t.topic_title.replace(/'/g, "\\'")}', 'Wealth Management', '${t.description.replace(/'/g, "\\'")}') : selectAndLaunchTopic('${t.topic_title.replace(/'/g, "\\'")}', 'Wealth Management', '${t.description.replace(/'/g, "\\'")}')">
                            🚀 Select Creator Topic & Launch Campaign
                        </button>
                    `;
                    creatorContainer.appendChild(cardDiv);
                });
            }
        }
        
        // 3. Render Grok-Sourced Trends
        const grokContainer = document.getElementById('grok-trends-container');
        const grokTrends = data.grok_trends || [];
        if (grokContainer) {
            if (grokTrends.length === 0) {
                grokContainer.innerHTML = `<p style="padding:15px; color:var(--text-secondary);">No Grok trends loaded.</p>`;
            } else {
                grokContainer.innerHTML = '';
                grokTrends.forEach((t, idx) => {
                    const cardDiv = document.createElement('div');
                    cardDiv.className = 'grok-trend-card';
                    cardDiv.style.background = 'rgba(255,255,255,0.01)';
                    cardDiv.style.border = '1px solid rgba(0, 187, 127, 0.1)';
                    cardDiv.style.borderRadius = '8px';
                    cardDiv.style.padding = '12px';
                    cardDiv.style.marginBottom = '12px';
                    
                    cardDiv.innerHTML = `
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                            <span style="font-size:11px; font-weight:bold; color:#00bb7f; text-transform:uppercase; letter-spacing:0.5px;">${t.niche}</span>
                            <span style="font-size:11px; color:#ffb000; font-weight:bold;">🔥 Virality: ${t.virality}/10</span>
                        </div>
                        <h4 style="font-size:13px; font-weight:bold; color:white; margin:0 0 6px 0;">${t.title}</h4>
                        <p style="font-size:11px; color:var(--text-secondary); line-height:1.4; margin:0 0 8px 0;"><strong>Why Trending:</strong> ${t.why_trending}</p>
                        <p style="font-size:11px; color:#00b4ff; line-height:1.4; margin:0 0 10px 0; font-style:italic;"><strong>Content Hook:</strong> "${t.hook}"</p>
                        
                        <button class="btn btn-secondary" style="width:100%; font-size:11px; padding:6px 12px;" onclick="window.selectAndLaunchTopic ? window.selectAndLaunchTopic('${t.title.replace(/'/g, "\\'")}', '${t.niche.replace(/'/g, "\\'")}', '${t.hook.replace(/'/g, "\\'")}') : selectAndLaunchTopic('${t.title.replace(/'/g, "\\'")}', '${t.niche.replace(/'/g, "\\'")}', '${t.hook.replace(/'/g, "\\'")}')">
                            🚀 Select Grok Topic & Launch Campaign
                        </button>
                    `;
                    grokContainer.appendChild(cardDiv);
                });
            }
        }

        // 4. Render Harshal's Own Channel Performance
        const ownChannelsContainer = document.getElementById('own-channels-container');
        if (ownChannelsContainer) {
            const ownChannels = data.own_channels || {};
            if (Object.keys(ownChannels).length === 0) {
                ownChannelsContainer.innerHTML = `
                    <div class="empty-placeholder">
                        <div class="placeholder-icon">📈</div>
                        <div class="placeholder-title">No Channel Metrics Loaded</div>
                        <p>Run the performance auditor to populate Harshal's channel metrics.</p>
                    </div>
                `;
            } else {
                let channelsHtml = `
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-top: 10px;">
                `;
                for (const [platform, c] of Object.entries(ownChannels)) {
                    channelsHtml += `
                        <div class="metric-card" style="border: 1px solid rgba(0, 187, 127, 0.2); background: rgba(0,0,0,0.2);">
                            <h5 style="color: var(--gold-accent); font-weight: 600; font-size: 11px;">${platform} (${c.handle})</h5>
                            <p style="font-size: 24px; font-weight: 700; color: white; margin-top: 5px;">${c.followers != null ? c.followers.toLocaleString() : 'N/A'}</p>
                            <div style="font-size: 11px; color: var(--success-color); margin-top: 5px; font-weight: 600;">
                                📈 Growth: +${c.marginal_growth != null ? c.marginal_growth.toLocaleString() : '0'}
                            </div>
                        </div>
                    `;
                }
                channelsHtml += `</div>`;
                ownChannelsContainer.innerHTML = channelsHtml;
            }
        }

        // 5. Render Harshal's Own Recent Posts Performance
        const ownPostsContainer = document.getElementById('own-posts-container');
        if (ownPostsContainer) {
            const ownPosts = data.own_posts || [];
            if (ownPosts.length === 0) {
                ownPostsContainer.innerHTML = `
                    <div class="empty-placeholder">
                        <div class="placeholder-icon">🎞️</div>
                        <div class="placeholder-title">No Recent Posts Audited</div>
                        <p>Run the performance auditor to populate Harshal's post metrics.</p>
                    </div>
                `;
            } else {
                let postsHtml = `
                    <table class="premium-table" style="font-size:12px; width: 100%;">
                        <thead>
                            <tr>
                                <th>Platform</th>
                                <th>Post Title</th>
                                <th>Views (Growth)</th>
                                <th>Likes (Growth)</th>
                                <th>Comments (Growth)</th>
                            </tr>
                        </thead>
                        <tbody>
                `;
                ownPosts.forEach(p => {
                    const viewsStr = p.views != null ? p.views.toLocaleString() : '0';
                    const likesStr = p.likes != null ? p.likes.toLocaleString() : '0';
                    const commentsStr = p.comments != null ? p.comments.toLocaleString() : '0';
                    const mvStr = p.marginal_views != null ? ` (+${p.marginal_views.toLocaleString()})` : '';
                    const mlStr = p.marginal_likes != null ? ` (+${p.marginal_likes.toLocaleString()})` : '';
                    const mcStr = p.marginal_comments != null ? ` (+${p.marginal_comments.toLocaleString()})` : '';
                    
                    postsHtml += `
                        <tr>
                            <td style="font-weight:bold; color:var(--gold-accent);">${p.platform}</td>
                            <td style="color:white; font-weight:500;">${p.title}</td>
                            <td>
                                <strong>${viewsStr}</strong>
                                <span style="color:var(--success-color); font-size:10px; display:block;">${mvStr}</span>
                            </td>
                            <td>
                                <strong>${likesStr}</strong>
                                <span style="color:var(--success-color); font-size:10px; display:block;">${mlStr}</span>
                            </td>
                            <td>
                                <strong>${commentsStr}</strong>
                                <span style="color:var(--success-color); font-size:10px; display:block;">${mcStr}</span>
                            </td>
                        </tr>
                    `;
                });
                postsHtml += `</tbody></table>`;
                ownPostsContainer.innerHTML = postsHtml;
            }
        }
    };
});
