(() => {
  const $ = (id) => document.getElementById(id);
  const defaults = {neural_activity:.7,cellular_energy:.8,cardiac_activity:.6,sensory_signal:.9,environmental_em:.2,environmental_noise:.1,gravity_reference:0,entropy_proxy:.2};
  const ids = {neural:"neural_activity",cell:"cellular_energy",heart:"cardiac_activity",sensory:"sensory_signal",em:"environmental_em",noise:"environmental_noise",gravity:"gravity_reference",entropy:"entropy_proxy"};
  const clamp = (v) => Math.min(1,Math.max(0,v));
  function update() {
    const x = {};
    Object.entries(ids).forEach(([id,key]) => { x[key] = Number($(id).value); $(id+"-out").textContent=x[key].toFixed(2); });
    const body = .30*x.neural_activity+.25*x.cellular_energy+.25*x.cardiac_activity+.20*x.sensory_signal;
    const env = .40*x.environmental_em+.35*x.environmental_noise+.25*x.gravity_reference;
    const alignment = clamp(.65*body+.20*(1-x.entropy_proxy)+.15*(1-env));
    const reality = clamp(.55*alignment+.25*body+.20*(1-env));
    $("body-value").textContent=body.toFixed(3); $("environment-value").textContent=env.toFixed(3);
    $("alignment-value").textContent=alignment.toFixed(3); $("reality-value").textContent=reality.toFixed(3);
  }
  Object.keys(ids).forEach(id => $(id).addEventListener("input",update));
  $("reset").addEventListener("click",()=>{Object.entries(ids).forEach(([id,key])=>$(id).value=defaults[key]);update();});
  $("theme-toggle").addEventListener("click",()=>{document.body.classList.toggle("light");$("theme-toggle").textContent=document.body.classList.contains("light")?"Dark mode":"Light mode";});
  update();

  const mount=$("matrix-canvas"), info=$("node-info");
  if (!window.THREE) { mount.textContent="Three.js could not load. Check the network connection."; return; }
  const scene=new THREE.Scene(); scene.background=new THREE.Color(0x0b1424);
  const camera=new THREE.PerspectiveCamera(55,mount.clientWidth/mount.clientHeight,.1,100);
  camera.position.set(7,6,9);
  const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2)); renderer.setSize(mount.clientWidth,mount.clientHeight); mount.appendChild(renderer.domElement);
  scene.add(new THREE.AmbientLight(0x9bb8d8,1.4));
  const light=new THREE.PointLight(0x78e7d2,45);light.position.set(4,6,5);scene.add(light);
  const group=new THREE.Group();scene.add(group);
  const labels=["ΔH · cellular proxy","Ψ⚡ · neural proxy","♥︎~ · cardiac proxy","ꜱΠ · pattern mapping","Ω~ · interpretation (conceptual)","α~ · air measurements","ω≈ · water measurements","⊡ · material measurements","EM↻ · EM measurements","g↓⟂ · inertial reference","ΔQ · variability metric"];
  const geometry=new THREE.SphereGeometry(.12,20,20), material=new THREE.MeshStandardMaterial({color:0x82e7d0,metalness:.35,roughness:.3});
  const raycaster=new THREE.Raycaster(), pointer=new THREE.Vector2(), nodes=[];
  for(let x=-2;x<=2;x++)for(let y=-2;y<=2;y++)for(let z=-2;z<=2;z++){
    const m=new THREE.Mesh(geometry,material.clone());m.position.set(x,y,z);m.material.color.setHSL(.46+(x+y+z+6)*.008,.55,.56);m.userData.label=labels[(nodes.length)%labels.length];group.add(m);nodes.push(m);
  }
  const lines=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(4.15,4.15,4.15)),new THREE.LineBasicMaterial({color:0x37506f,transparent:true,opacity:.7}));group.add(lines);
  let dragging=false,previous={x:0,y:0};
  renderer.domElement.addEventListener("pointerdown",e=>{dragging=true;previous={x:e.clientX,y:e.clientY};});
  window.addEventListener("pointerup",()=>dragging=false);
  renderer.domElement.addEventListener("pointermove",e=>{if(dragging){group.rotation.y+=(e.clientX-previous.x)*.008;group.rotation.x+=(e.clientY-previous.y)*.008;previous={x:e.clientX,y:e.clientY};}});
  renderer.domElement.addEventListener("click",e=>{const rect=renderer.domElement.getBoundingClientRect();pointer.x=((e.clientX-rect.left)/rect.width)*2-1;pointer.y=-((e.clientY-rect.top)/rect.height)*2+1;raycaster.setFromCamera(pointer,camera);const hits=raycaster.intersectObjects(nodes);if(hits.length)info.textContent=hits[0].object.userData.label;});
  renderer.domElement.addEventListener("wheel",e=>{camera.position.multiplyScalar(e.deltaY>0?1.06:.94);camera.position.clampLength(5,18);});
  function resize(){const w=mount.clientWidth,h=mount.clientHeight;camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h);}
  new ResizeObserver(resize).observe(mount);
  function animate(){requestAnimationFrame(animate);if(!dragging)group.rotation.y+=.0015;renderer.render(scene,camera);}animate();
})();