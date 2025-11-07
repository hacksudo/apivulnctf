document.addEventListener('DOMContentLoaded', function(){
  // AJAX login (if present)
  const ajaxLogin = document.getElementById('ajaxLogin');
  if(ajaxLogin){
    ajaxLogin.addEventListener('click', async function(){
      const u = document.getElementById('username').value.trim();
      const p = document.getElementById('password').value.trim();
      const msg = document.getElementById('loginMsg');
      msg.textContent = 'Logging in...';
      try{
        const res = await fetch('/login', {
          method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({username: u, password: p})
        });
        const j = await res.json();
        if(j.ok){
          window.location = j.redirect || '/dashboard';
        } else {
          msg.textContent = j.error || 'Login failed';
        }
      }catch(e){ msg.textContent = 'Network error'; }
    });
  }

  // Upload simulation handler (dashboard)
  const uploadBtn = document.getElementById('uploadBtn');
  if(uploadBtn){
    uploadBtn.addEventListener('click', async function(){
      const fileInput = document.getElementById('file');
      const resultDiv = document.getElementById('uploadResult');
      if(!fileInput || !fileInput.files || fileInput.files.length === 0){
        resultDiv.textContent = 'Please choose a file to upload';
        return;
      }
      resultDiv.textContent = 'Uploading & scanning...';
      const fd = new FormData();
      fd.append('file', fileInput.files[0]);

      try{
        const res = await fetch('/upload', {
          method: 'POST',
          body: fd
        });
        const j = await res.json();
        if(j.ok){
          resultDiv.textContent = `${j.message} — filename: ${j.filename}`;
        } else {
          resultDiv.textContent = 'Upload failed';
        }
      }catch(e){
        resultDiv.textContent = 'Network or server error';
      }
    });
  }
});
