// Deploy as a Cloudflare Worker on auth.mdrashedulislam.com. Secrets are Worker bindings only.
const ORIGIN='https://mdrashedulislam.com';
const CALLBACK='https://auth.mdrashedulislam.com/callback';
const cookie='__Host-cms_state';
export default {async fetch(req,env){
 const u=new URL(req.url); const headers={'Cache-Control':'no-store','Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff'};
 const fail=(msg,status=400)=>new Response(msg,{status,headers});
 if(req.method!=='GET')return fail('Method not allowed',405);
 if(!env.GITHUB_CLIENT_ID||!env.GITHUB_CLIENT_SECRET)return fail('Authentication not configured',503);
 if(u.pathname==='/auth'){
  const state=crypto.randomUUID()+crypto.randomUUID();
  const target=new URL('https://github.com/login/oauth/authorize');
  for(const [k,v] of Object.entries({client_id:env.GITHUB_CLIENT_ID,redirect_uri:CALLBACK,state,scope:'public_repo'}))target.searchParams.set(k,v);
  return new Response(null,{status:302,headers:{...headers,Location:target.href,'Set-Cookie':`${cookie}=${state}; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=600`}});
 }
 if(u.pathname!=='/callback')return fail('Not found',404);
 const state=(req.headers.get('Cookie')||'').split(';').map(x=>x.trim()).find(x=>x.startsWith(cookie+'='))?.slice(cookie.length+1);
 if(!state||state!==u.searchParams.get('state')||!u.searchParams.get('code'))return fail('Invalid OAuth state');
 const res=await fetch('https://github.com/login/oauth/access_token',{method:'POST',headers:{Accept:'application/json','Content-Type':'application/json'},body:JSON.stringify({client_id:env.GITHUB_CLIENT_ID,client_secret:env.GITHUB_CLIENT_SECRET,code:u.searchParams.get('code'),redirect_uri:CALLBACK})});
 const token=(await res.json()).access_token;if(!token)return fail('GitHub authorization failed');
 const user=await fetch('https://api.github.com/user',{headers:{Authorization:`Bearer ${token}`,'User-Agent':'Rashed-CMS',Accept:'application/vnd.github+json'}}).then(r=>r.json());
 if(user.login!=='rashedulislam-env')return fail('Account not authorized',403);
 const nonce=crypto.randomUUID();const payload=JSON.stringify('authorization:github:success:'+JSON.stringify({token,provider:'github'})).replace(/</g,'\\u003c');
 return new Response(`<!doctype html><meta charset="utf-8"><p>Completing sign-in…</p><script nonce="${nonce}">const origin=${JSON.stringify(ORIGIN)};window.addEventListener('message',e=>{if(e.origin===origin&&e.source===window.opener){window.opener.postMessage(${payload},origin);}});if(window.opener)window.opener.postMessage('authorizing:github',origin);</script>`,{headers:{...headers,'Content-Type':'text/html; charset=utf-8','Content-Security-Policy':`default-src 'none'; script-src 'nonce-${nonce}'; frame-ancestors 'none'`,'Set-Cookie':`${cookie}=; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=0`}});
}};
