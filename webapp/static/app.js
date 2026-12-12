const $ = id => document.getElementById(id);
let authenticated = false, streaming = false, timer, generation = 0;

function setStatus(text, live = false) {
  $('status').textContent = text;
  $('status').classList.toggle('live', live);
}
function stopStream() {
  streaming = false;
  $('feed').removeAttribute('src');
  $('feed').hidden = true;
  $('placeholder').hidden = false;
}
function showPlaceholder(title, description) {
  stopStream();
  $('view-title').textContent = title;
  $('view-description').textContent = description;
}
function setAuthenticated(value) {
  generation++;
  clearTimeout(timer);
  authenticated = value;
  $('connect-panel').hidden = value;
  $('disconnect').hidden = !value;
  if (!value) {
    showPlaceholder('Connect to RoboDog', 'The camera view will appear here.');
    setStatus('Disconnected');
  }
}
async function api(path, data) {
  const response = await fetch(path, {
    method: data === undefined ? 'GET' : 'POST',
    credentials: 'same-origin',
    headers: data === undefined ? {} : {'Content-Type': 'application/json'},
    body: data === undefined ? undefined : JSON.stringify(data),
    signal: AbortSignal.timeout(8000)
  });
  const result = await response.json();
  if (!response.ok) {
    const error = new Error(result.error || 'Could not connect. Please try again.');
    error.status = response.status;
    throw error;
  }
  return result;
}
async function poll() {
  if (!authenticated || document.hidden) return;
  const current = generation;
  try {
    const result = await api('/api/status');
    if (!authenticated || document.hidden || current !== generation) return;
    $('notice').textContent = '';
    if (!result.camera.online) {
      setStatus('Camera offline');
      showPlaceholder('Camera unavailable', 'Check the camera connection on your Raspberry Pi.');
    } else if (!streaming) {
      setStatus('Connecting…');
      $('view-title').textContent = 'Connecting to camera';
      $('view-description').textContent = 'Waiting for the live view…';
      streaming = true;
      $('feed').src = '/api/camera/stream?t=' + Date.now();
    }
  } catch (error) {
    if (!authenticated || current !== generation) return;
    if (error.status === 401) {
      setAuthenticated(false);
      $('notice').textContent = 'Please connect again.';
    } else {
      setStatus('Reconnecting…');
      showPlaceholder('Connection lost', 'Check that your phone and Pi are on the same Wi-Fi. Retrying…');
    }
  } finally {
    if (authenticated && !document.hidden && current === generation) timer = setTimeout(poll, 2500);
  }
}
$('feed').addEventListener('load', () => {
  if (!authenticated || !streaming || document.hidden) return;
  $('feed').hidden = false;
  $('placeholder').hidden = true;
  setStatus('Live', true);
});
$('feed').addEventListener('error', () => {
  if (!authenticated || !streaming) return;
  setStatus('Reconnecting…');
  showPlaceholder('Reconnecting to camera', 'The live view will return automatically.');
});
$('connect-form').addEventListener('submit', async event => {
  event.preventDefault();
  $('connect').disabled = true;
  $('notice').textContent = '';
  setStatus('Connecting…');
  try {
    await api('/api/login', {token: $('passphrase').value});
    $('passphrase').value = '';
    setAuthenticated(true);
    await poll();
  } catch (error) {
    setAuthenticated(false);
    $('notice').textContent = error.message;
  } finally { $('connect').disabled = false; }
});
$('disconnect').addEventListener('click', async () => {
  setAuthenticated(false);
  try { await api('/api/logout', {}); $('notice').textContent = ''; }
  catch { $('notice').textContent = 'View disconnected. Close this tab to finish.'; }
});
document.addEventListener('visibilitychange', () => {
  generation++;
  clearTimeout(timer);
  stopStream();
  if (!document.hidden && authenticated) poll();
});
api('/api/session').then(result => {
  setAuthenticated(result.authenticated);
  if (authenticated) poll();
}).catch(() => {
  setStatus('Unavailable');
  $('notice').textContent = 'Open the Pi’s address while connected to the same Wi-Fi.';
});
