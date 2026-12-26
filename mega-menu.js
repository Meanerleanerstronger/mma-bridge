document.querySelectorAll('.mm-toggle').forEach(b=>b.addEventListener('click',e=>{if(innerWidth<900){e.preventDefault();b.closest('.mm-wrap').classList.toggle('open')}}));
