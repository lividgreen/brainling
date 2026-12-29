// The report of a creature's line (REPORT-API.md). The game opens /report/<token>#v=1&n=…&r=…: the server
// sees the token alone, and the creature's words, after "#", leave the phone only when Send is pressed.
const ENDPOINT = '/api/v1/report';
const ELSEWHERE = '/report/';
const MAX_REPLY = 600;
const TIMEOUT_MS = 15000;

const $ = (id) => document.getElementById(id);

/** What the game put into the address, or null when it did not open the page. */
function fromGame() {
  const token = location.pathname.split('/').pop();
  const given = new URLSearchParams(location.hash.slice(1));
  const reply = given.get('r') ?? '';
  const n = given.get('n') ?? '';
  if (!/^[\w-]+\.[\w-]+\.[\w-]+$/.test(token) || given.get('v') !== '1') return null;
  if (!/^[\w-]{16,64}$/.test(n) || !reply.trim() || [...reply].length > MAX_REPLY) return null;
  return { token, n, reply };
}

const body = (report, answer) => JSON.stringify({ token: report.token, n: report.n, reply: report.reply, answer });

/** What to tell the player when a report was not taken. */
function problemOf(status, error) {
  if (error === 'token_old') return 'This page is too old. Go back to the game and tap Report again.';
  if (error === 'token_ahead') return 'It didn’t go out. Check the date on your phone, then tap Report again in the game.';
  if (status === 429) return 'Many reports are coming in. Wait a minute, then press Send again.';
  return 'It didn’t go out. Please try again later.';
}

const answer = () => $('form').elements.answer.value;

function ready() {
  $('send').disabled = !answer();
  $('send').textContent = answer() ? 'Send' : 'Choose an answer first';
}

function open() {
  const report = fromGame();
  if (!report) {
    location.replace(ELSEWHERE);
    return;
  }
  $('form').reset();
  $('problem').textContent = '';
  $('reply').textContent = report.reply;
  ready();
  $('thanks').hidden = true;
  $('form').hidden = false;
}

async function send(event) {
  event.preventDefault();
  const report = fromGame();
  if (!report || !answer() || $('send').disabled) return;
  $('send').disabled = true;
  $('send').textContent = 'Sending…';
  $('problem').textContent = '';
  let problem = 'It didn’t go out. Check the internet, then press Send again.';
  try {
    const response = await fetch(ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: body(report, answer()),
      credentials: 'omit',
      cache: 'no-store',
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (response.ok) {
      $('form').hidden = true;
      $('thanks').hidden = false;
      $('thanks').querySelector('h1').focus();
      return;
    }
    const said = await response.json().catch(() => ({}));
    problem = problemOf(response.status, said.error);
  } catch {
    // No connection, or no answer in time: the words above say what to do.
  }
  ready();
  $('problem').textContent = problem;
}

$('form').addEventListener('change', ready);
$('form').addEventListener('submit', send);
addEventListener('hashchange', open);
open();
