async function uploadPdf(e){
	e.preventDefault();
	const statusEl=document.getElementById('uploadStatus');
	statusEl.textContent='Uploading...';
	const fileInput=document.getElementById('fileInput');
	if(!fileInput.files.length){statusEl.textContent='Select a PDF first.';return}
	const formData=new FormData();
	formData.append('file',fileInput.files[0]);
	try{
		const res=await fetch('/upload',{method:'POST',body:formData});
		if(!res.ok) throw new Error(await res.text());
		const data=await res.json();
		statusEl.textContent=`Uploaded as #${data.id} (${data.status})`;
		fileInput.value='';
		await refreshDocs();
	}catch(err){
		statusEl.textContent='Upload failed';
		statusEl.classList.add('error');
		console.error(err);
	}
}

function formatBytes(bytes){
	if(bytes<1024) return bytes+' B';
	const units=['KB','MB','GB'];
	let i=-1;do{bytes/=1024;i++}while(bytes>=1024&&i<units.length-1);
	return bytes.toFixed(1)+' '+units[i];
}

async function refreshDocs(){
	const tbody=document.querySelector('#docsTable tbody');
	tbody.innerHTML='<tr><td colspan="6">Loading...</td></tr>';
	const res=await fetch('/documents');
	const docs=await res.json();
	tbody.innerHTML='';
	docs.forEach(d=>{
		const tr=document.createElement('tr');
		tr.innerHTML=`
			<td>${d.id}</td>
			<td>${d.original_filename}</td>
			<td>${formatBytes(d.size_bytes)}</td>
			<td>${d.page_count??''}</td>
			<td>${d.status}</td>
			<td>
				<a class="btn" href="/files/${encodeURIComponent(d.stored_filename)}" target="_blank">Open</a>
			</td>
		`;
		tbody.appendChild(tr);
	});
}

document.getElementById('uploadForm').addEventListener('submit',uploadPdf);

document.getElementById('refreshBtn').addEventListener('click',refreshDocs);

refreshDocs();