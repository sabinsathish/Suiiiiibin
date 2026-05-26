function checkAuth() {
  if (!localStorage.getItem('token')) {
    window.location.href = 'index.html';
    return false;
  }
  return true;
}

function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('adminName');
  window.location.href = 'index.html';
}

function showToast(message, duration = 4000) {
  let toast = document.getElementById('toast');
  if (!toast) {
    toast = document.createElement('div');
    toast.id = 'toast';
    toast.className = 'toast';
    document.body.appendChild(toast);
  }
  toast.textContent = message;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), duration);
}

function statusColor(status) {
  const map = {
    incoming: 'bg-yellow-100 text-yellow-800',
    ringing: 'bg-yellow-100 text-yellow-800',
    connecting: 'bg-blue-100 text-blue-800',
    bridged: 'bg-green-100 text-green-800',
    'in-progress': 'bg-green-100 text-green-800',
    completed: 'bg-gray-100 text-gray-800',
    failed: 'bg-red-100 text-red-800',
  };
  return map[status] || 'bg-gray-100 text-gray-700';
}

function formatTime(iso) {
  if (!iso) return '-';
  return new Date(iso).toLocaleString('en-IN', { hour: '2-digit', minute: '2-digit', day: 'numeric', month: 'short' });
}

function renderActiveCalls(calls) {
  const el = document.getElementById('activeCallsList');
  if (!calls.length) {
    el.innerHTML = '<p class="text-gray-500 text-sm py-4 text-center">No active calls</p>';
    return;
  }
  el.innerHTML = calls.map(c => `
    <div class="call-card ${c.status === 'incoming' || c.status === 'ringing' ? 'incoming' : ''} border border-blue-200 rounded-lg p-3 mb-2 bg-blue-50">
      <div class="flex justify-between items-start">
        <div>
          <p class="font-semibold text-blue-900">${c.caller_phone}</p>
          <p class="text-xs text-gray-600">${c.is_demo ? 'DEMO' : 'LIVE'} · ${c.call_sid.slice(0, 12)}...</p>
        </div>
        <span class="status-badge ${statusColor(c.status)}">${c.status}</span>
      </div>
    </div>
  `).join('');
}

function renderAshaWorkers(workers) {
  const el = document.getElementById('ashaStatusList');
  el.innerHTML = workers.map(w => `
    <div class="flex items-center justify-between py-2 border-b border-gray-100 last:border-0">
      <div>
        <p class="font-medium text-gray-800">${w.name}</p>
        <p class="text-xs text-gray-500">${w.village} · SIP ${w.sip_extension || '—'}</p>
      </div>
      <button onclick="toggleAsha(${w.id}, ${!w.is_available})"
        class="text-xs px-3 py-1 rounded-full ${w.is_available ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}">
        ${w.is_available ? 'Available' : 'Busy'}
      </button>
    </div>
  `).join('');
}

function renderCallLogs(logs) {
  const el = document.getElementById('callLogsList');
  if (!logs.length) {
    el.innerHTML = '<p class="text-gray-500 text-sm py-4 text-center">No call logs yet</p>';
    return;
  }
  el.innerHTML = logs.slice(0, 10).map(l => `
    <div class="flex justify-between items-center py-2 border-b border-gray-100 text-sm">
      <div>
        <p class="font-medium">${l.caller_phone}</p>
        <p class="text-xs text-gray-500">${l.asha_worker_name || '—'} · ${l.village || '—'}${l.language ? ' · ' + l.language : ''}</p>
      </div>
      <div class="text-right">
        <span class="status-badge ${statusColor(l.status)}">${l.status}</span>
        ${l.recording_path ? `<a href="http://localhost:8000/recordings/${l.recording_path.split(/[/\\]/).pop()}" target="_blank" class="block text-xs text-blue-600 mt-1">Recording</a>` : ''}
      </div>
    </div>
  `).join('');
}

function updateAnalytics(a) {
  document.getElementById('statTotal').textContent = a.total_calls;
  document.getElementById('statActive').textContent = a.active_calls;
  document.getElementById('statCompleted').textContent = a.completed_calls;
  document.getElementById('statAsha').textContent = `${a.available_asha}/${a.total_asha}`;
}

async function loadDashboard() {
  try {
    const [active, workers, logs, analytics] = await Promise.all([
      api.getActiveCalls(),
      api.getAshaWorkers(),
      api.getCallLogs(),
      api.getAnalytics(),
    ]);
    renderActiveCalls(active);
    renderAshaWorkers(workers);
    renderCallLogs(logs);
    updateAnalytics(analytics);
  } catch (e) {
    console.error(e);
  }
}

async function toggleAsha(id, available) {
  try {
    await api.toggleAvailability(id, available);
    showToast(`ASHA worker ${available ? 'marked available' : 'marked busy'}`);
    loadDashboard();
  } catch (e) {
    showToast('Failed to update status');
  }
}

async function simulateCall() {
  const village = document.getElementById('simVillage').value;
  const phone = document.getElementById('simPhone').value;
  const language = document.getElementById('simLang')?.value || 'english';
  showToast(`Simulating IVR call (${language})...`);
  try {
    const result = await api.simulateCall(phone, village, language);
    showToast(`Call routed to ${result.asha_worker || 'admin'} – ${result.status}`);
    loadDashboard();
  } catch (e) {
    showToast('Simulation failed: ' + e.message);
  }
}

function handleWSMessage(msg) {
  switch (msg.type) {
    case 'incoming_call':
      showToast(`Incoming call from ${msg.data.caller_phone} (${msg.data.village})`);
      loadDashboard();
      break;
    case 'call_update':
      showToast(`Call ${msg.data.call_sid?.slice(0, 8)}: ${msg.data.status}`);
      loadDashboard();
      break;
    case 'asha_status':
    case 'analytics_refresh':
      loadDashboard();
      break;
  }
}

let wsClient;

function initDashboard() {
  if (!checkAuth()) return;
  document.getElementById('adminName').textContent = localStorage.getItem('adminName') || 'Admin';
  loadDashboard();
  api.health().then(h => {
    const el = document.getElementById('telephonyStatus');
    if (el) {
      el.textContent = h.telephony_configured
        ? `${h.integration || h.provider} · IVR dial ${h.ivr_extension || h.emergency_extension || '5000'}`
        : 'Asterisk not connected';
      el.className = h.telephony_configured ? 'text-green-600 text-xs' : 'text-amber-600 text-xs';
    }
  });
  wsClient = new HealthSevaWS(handleWSMessage);
  wsClient.connect();
  setInterval(loadDashboard, 15000);
}
