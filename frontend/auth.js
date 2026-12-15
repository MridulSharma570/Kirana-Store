const USERS_KEY = 'sih_users_v2';
const SESSION_KEY = 'sih_session_v2';
const API = '/api';
const hasHttp = location.protocol.startsWith('http');
const defaultUsers = [
  { name:'Store Owner', username:'owner', password:'1234', role:'Owner' },
  { name:'Store Manager', username:'manager', password:'1234', role:'Manager' },
  { name:'Billing Staff', username:'employee', password:'1234', role:'Employee' }
];
function users(){ const saved = localStorage.getItem(USERS_KEY); if(!saved){localStorage.setItem(USERS_KEY, JSON.stringify(defaultUsers)); return defaultUsers;} return JSON.parse(saved); }
function saveUsers(list){ localStorage.setItem(USERS_KEY, JSON.stringify(list)); }
async function apiPost(path, data){
  const res = await fetch(API + path, { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data) });
  const json = await res.json();
  if(!res.ok || !json.ok) throw new Error(json.error || 'Request failed');
  return json;
}
document.getElementById('loginForm').addEventListener('submit', async e => {
  e.preventDefault();
  const payload = { username:loginUser.value.trim(), password:loginPass.value, role:loginRole.value };
  if(hasHttp){
    try{
      const json = await apiPost('/login', payload);
      localStorage.setItem(SESSION_KEY, JSON.stringify({ username:json.user.username, name:json.user.name, role:json.user.role, at:new Date().toISOString(), backend:'python-sqlite' }));
      location.href = 'index.html';
      return;
    }catch(err){ alert(err.message || 'Python backend login failed'); return; }
  }
  const user = users().find(u => u.username === payload.username && u.password === payload.password && u.role === payload.role);
  if(!user){ alert('Invalid login. Try owner / 1234 / Owner'); return; }
  localStorage.setItem(SESSION_KEY, JSON.stringify({ username:user.username, name:user.name, role:user.role, at:new Date().toISOString(), backend:'browser-fallback' }));
  location.href = 'index.html';
});
document.getElementById('registerForm').addEventListener('submit', async e => {
  e.preventDefault();
  const payload = { name:regName.value.trim(), username:regUser.value.trim(), password:regPass.value, role:regRole.value };
  if(hasHttp){
    try{ await apiPost('/register', payload); alert('Python backend user created. You can login now.'); e.target.reset(); return; }
    catch(err){ alert(err.message || 'Register failed'); return; }
  }
  const list = users();
  if(list.some(u => u.username === payload.username)) return alert('Username already exists');
  list.push(payload); saveUsers(list); alert('Local user created. You can login now.'); e.target.reset();
});
